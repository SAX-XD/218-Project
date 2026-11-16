"""Interactive Matplotlib grid for the CSCI218 pathfinding project.

The search callback receives (grid, start, goal). The grid is a list of
rows with 0 for open cells and 1 for walls. Coordinates are (row, column).
Return (visited_order, path), where visited_order is the order in which
cells were expanded and path runs from start to goal. Return an empty
path or None if the goal is unreachable.

View controls: the mouse wheel zooms around the cursor; middle-button drag,
Shift + left drag or the arrow keys pan; + and - zoom; 0, Home or the
"Reset view" button show the whole grid again. Matplotlib's own toolbar is
switched off because its zoom and pan modes clash with wall drawing.

GridUI also accepts a dictionary {name: search callback}. It then shows a
selector so the user can switch between algorithms and heuristics.
"""

from collections import deque
from typing import Callable, Iterable, Optional

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import ListedColormap
from matplotlib.widgets import Button, RadioButtons

Cell = tuple[int, int]
Grid = list[list[int]]
Search = Callable[
    [Grid, Cell, Cell], tuple[Iterable[Cell], Optional[Iterable[Cell]]]
]

OPEN, WALL, VISITED, PATH, START, GOAL = range(6)
ZOOM_STEP = 0.8      # view shrinks to 80% per wheel notch when zooming in
MIN_VIEW_CELLS = 3   # closest zoom: about three cells across the short side
PAN_KEYS = {"left": (-1, 0), "right": (1, 0), "up": (0, -1), "down": (0, 1)}
COLORS = ListedColormap(
    ["#f7f8fa", "#273447", "#f5cb58", "#44b982", "#2563eb", "#9333b8"]
)


class GridUI:
    """Handle editable grid state and animate results from a search callback."""

    def __init__(self, search, rows: int = 12, cols: int = 18):
        if rows < 1 or cols < 1 or rows * cols < 2:
            raise ValueError("The grid must have at least two cells.")

        # One callback, or {name: callback} to offer a choice of algorithms.
        self.searches = dict(search) if isinstance(search, dict) else {"Search": search}
        if not self.searches:
            raise ValueError("At least one search callback is required.")
        self.algorithm = next(iter(self.searches))
        self.search = self.searches[self.algorithm]
        self.expanded_count = 0
        self.rows, self.cols = rows, cols
        self.grid = np.zeros((rows, cols), dtype=np.uint8)
        self.overlay = np.zeros_like(self.grid)
        self.default_start = (0, 0)
        self.default_goal = (rows - 1, cols - 1)
        self.start, self.goal = self.default_start, self.default_goal
        self.drag_mode = None
        self.last_cell = None
        self.visited = iter(())
        self.path = []

        # View state: the visible rectangle in cell units (x = column, y = row).
        self.full_view = (-0.5, cols - 0.5, -0.5, rows - 0.5)
        self.view = self.full_view
        self.pan_anchor = None

        # No Matplotlib toolbar: its zoom/pan modes would fight with drawing.
        with plt.rc_context({"toolbar": "None"}):
            self.figure, self.axes = plt.subplots(figsize=(9, 6.5))
        self.figure.subplots_adjust(left=0.06, right=0.94, bottom=0.22, top=0.80)
        self.figure.suptitle("Intelligent Pathfinding", y=0.96, fontsize=19)
        self.figure.text(
            0.5, 0.895, "Left drag draws walls  •  Right drag erases  •  Drag S or G to move",
            ha="center",
        )
        self.figure.text(
            0.5, 0.862, "Scroll zooms  •  Middle drag, Shift + drag or arrow keys pan  •  0 resets the view",
            ha="center", fontsize=9,
        )
        self.figure.text(
            0.5, 0.829, "S = Start     G = Goal     Yellow = Visited     Green = Final path",
            ha="center", color="#475569", fontsize=9,
        )

        self.image = self.axes.imshow(
            self.grid, cmap=COLORS, vmin=OPEN, vmax=GOAL,
            origin="upper", interpolation="nearest",
        )
        # Grid lines sit between cells. Search coordinates still use row/column.
        self.axes.set_xticks(np.arange(cols + 1) - 0.5, minor=True)
        self.axes.set_yticks(np.arange(rows + 1) - 0.5, minor=True)
        self.axes.grid(which="minor", color="#d0d7e2", linewidth=0.6)
        self.axes.tick_params(
            which="both", bottom=False, left=False,
            labelbottom=False, labelleft=False,
        )
        self.start_label = self._make_marker("S")
        self.goal_label = self._make_marker("G")
        self.status = self.figure.text(0.5, 0.158, "", ha="center", fontsize=10)

        # With several algorithms the selector takes the left of the button
        # row and the two buttons move right to make room.
        choosing = len(self.searches) > 1
        first_left = 0.40 if choosing else 0.215
        self.run_button = Button(
            self.figure.add_axes([first_left, 0.055, 0.17, 0.06]), "Run search"
        )
        self.reset_button = Button(
            self.figure.add_axes([first_left + 0.185, 0.055, 0.17, 0.06]), "Reset grid"
        )
        self.view_button = Button(
            self.figure.add_axes([first_left + 0.37, 0.055, 0.17, 0.06]), "Reset view"
        )
        self.view_button.on_clicked(self._reset_view)
        self.selector = None
        if choosing:
            selector_axes = self.figure.add_axes([0.06, 0.02, 0.3, 0.125])
            selector_axes.set_frame_on(False)
            self.selector = RadioButtons(
                selector_axes, list(self.searches), activecolor="#2563eb"
            )
            self.selector.on_clicked(self._select_algorithm)
        self.run_button.on_clicked(self._run_search)
        self.reset_button.on_clicked(self._reset_grid)

        canvas = self.figure.canvas
        canvas.mpl_connect("button_press_event", self._on_press)
        canvas.mpl_connect("motion_notify_event", self._on_motion)
        canvas.mpl_connect("button_release_event", self._on_release)
        canvas.mpl_connect("scroll_event", self._on_scroll)
        canvas.mpl_connect("key_press_event", self._on_key)
        canvas.mpl_connect("close_event", self._on_close)
        self.timer = canvas.new_timer(interval=25)
        self.timer.add_callback(self._advance_animation)
        self._clear_search()
        self._draw()

    def show(self):
        """Open the interactive window."""
        plt.show()

    def _make_marker(self, label):
        return self.axes.text(
            0, 0, label, ha="center", va="center",
            color="white", fontweight="bold",
            clip_on=True,  # hide the label when its cell is scrolled out of view
        )

    def _draw(self):
        cells = self.grid.copy()
        highlighted = self.overlay != OPEN
        cells[highlighted] = self.overlay[highlighted]
        cells[self.start] = START
        cells[self.goal] = GOAL
        self.image.set_data(cells)
        for marker, (row, col) in (
            (self.start_label, self.start), (self.goal_label, self.goal)
        ):
            marker.set_position((col, row))
        self.figure.canvas.draw_idle()

    def _cell_at(self, event):
        if event.inaxes is not self.axes or event.xdata is None or event.ydata is None:
            return None
        row = int(np.floor(event.ydata + 0.5))
        col = int(np.floor(event.xdata + 0.5))
        if 0 <= row < self.rows and 0 <= col < self.cols:
            return row, col
        return None

    # ---- zooming and panning -------------------------------------------

    def _set_view(self, x0, y0, width, height):
        """Show a width x height window, kept inside the grid."""
        left, right, top, bottom = self.full_view
        x0 = min(max(x0, left), right - width)
        y0 = min(max(y0, top), bottom - height)
        self.view = (x0, x0 + width, y0, y0 + height)
        self.axes.set_xlim(x0, x0 + width)
        self.axes.set_ylim(y0 + height, y0)  # row 0 stays at the top
        self.figure.canvas.draw_idle()

    def _zoom(self, factor, x=None, y=None):
        """Scale the view by factor (< 1 zooms in), keeping (x, y) in place."""
        x0, x1, y0, y1 = self.view
        full_width = self.full_view[1] - self.full_view[0]
        full_height = self.full_view[3] - self.full_view[2]
        if x is None or y is None:
            x, y = (x0 + x1) / 2, (y0 + y1) / 2
        # Scale both directions together so the cells stay square.
        smallest = min(1.0, MIN_VIEW_CELLS / min(full_width, full_height))
        scale = min(max((x1 - x0) / full_width * factor, smallest), 1.0)
        width, height = full_width * scale, full_height * scale
        ratio = width / (x1 - x0)
        self._set_view(x - (x - x0) * ratio, y - (y - y0) * ratio, width, height)

    def _reset_view(self, _event=None):
        left, _right, top, _bottom = self.full_view
        self._set_view(left, top, self.cols, self.rows)

    def _on_scroll(self, event):
        if event.inaxes is not self.axes or event.xdata is None:
            return
        self._zoom(ZOOM_STEP ** event.step, event.xdata, event.ydata)

    def _on_key(self, event):
        key = event.key or ""
        x0, x1, y0, y1 = self.view
        if key in PAN_KEYS:
            dx, dy = PAN_KEYS[key]
            step = max(1.0, 0.15 * min(x1 - x0, y1 - y0))
            self._set_view(x0 + dx * step, y0 + dy * step, x1 - x0, y1 - y0)
        elif key in ("+", "="):
            self._zoom(ZOOM_STEP)
        elif key in ("-", "_"):
            self._zoom(1 / ZOOM_STEP)
        elif key in ("0", "home"):
            self._reset_view()

    def _pan_to(self, event):
        """Drag the grid with the mouse; works even outside the axes."""
        px, py, (x0, x1, y0, y1) = self.pan_anchor
        box = self.axes.bbox
        width, height = x1 - x0, y1 - y0
        self._set_view(
            x0 - (event.x - px) * width / box.width,
            y0 + (event.y - py) * height / box.height,  # pixel y points up
            width, height,
        )

    # ---- editing ---------------------------------------------------------

    def _on_press(self, event):
        cell = self._cell_at(event)
        if cell is None or self.drag_mode is not None or self.pan_anchor is not None:
            return
        if event.button == 2 or (event.button == 1 and event.key == "shift"):
            self.pan_anchor = (event.x, event.y, self.view)
            return
        if event.button not in (1, 3):
            return
        if event.button == 3:
            self.drag_mode = "erase"
        elif cell == self.start:
            self.drag_mode = "start"
        elif cell == self.goal:
            self.drag_mode = "goal"
        else:
            self.drag_mode = "draw"
        self.last_cell = None
        self._edit_cell(cell)

    def _on_motion(self, event):
        if self.pan_anchor is not None:
            self._pan_to(event)
            return
        if self.drag_mode is None:
            return
        cell = self._cell_at(event)
        if cell is None:
            self.last_cell = None
            return
        self._edit_cell(cell)

    def _on_release(self, _event):
        self.pan_anchor = None
        self.drag_mode = None
        self.last_cell = None

    def _edit_cell(self, cell):
        if self.drag_mode in ("start", "goal"):
            other = self.goal if self.drag_mode == "start" else self.start
            if cell == other or self.grid[cell] == WALL:
                return
            if cell == getattr(self, self.drag_mode):
                return
            setattr(self, self.drag_mode, cell)
        else:
            value = WALL if self.drag_mode == "draw" else OPEN
            changed = self._paint_cells(self.last_cell or cell, cell, value)
            self.last_cell = cell
            if not changed:
                return

        # A changed grid makes the previous search results obsolete.
        self._clear_search()
        self._draw()

    def _paint_cells(self, first, last, value):
        """Fill the cells between mouse events so fast drags are continuous."""
        row, col = first
        row_delta, col_delta = last[0] - row, last[1] - col
        steps = max(abs(row_delta), abs(col_delta), 1)
        changed = False
        for step in range(steps + 1):
            cell = (
                row + round(row_delta * step / steps),
                col + round(col_delta * step / steps),
            )
            if cell in (self.start, self.goal) or self.grid[cell] == value:
                continue
            self.grid[cell] = value
            changed = True
        return changed

    def _clear_search(self):
        self.timer.stop()
        self.overlay.fill(OPEN)
        self.visited = iter(())
        self.path = []
        self.status.set_text("Edit the grid, then click Run search.")

    def _select_algorithm(self, label):
        self.algorithm = label
        self.search = self.searches[label]
        # Results on screen belong to the previously selected algorithm.
        self._clear_search()
        self._draw()

    def _run_search(self, _event):
        self._clear_search()
        # The search receives a snapshot so it cannot mutate the displayed grid.
        visited, path = self.search(self.grid.tolist(), self.start, self.goal)
        visited = list(visited)
        self.expanded_count = len(visited)
        self.visited = iter(visited)
        self.path = [] if path is None else list(path)
        self.status.set_text(
            f"{self.algorithm}: showing the search in expansion order…"
        )
        self._draw()
        self.timer.start()

    def _advance_animation(self):
        cell = next(self.visited, None)
        if cell is not None:
            self.overlay[cell] = VISITED
        else:
            self.timer.stop()
            for cell in self.path:
                self.overlay[cell] = PATH
            summary = f"{self.algorithm}: " if len(self.searches) > 1 else ""
            if self.path:
                summary += f"path found. Moves: {len(self.path) - 1}."
            else:
                summary += "no path found."
            self.status.set_text(
                f"{summary} Nodes expanded: {self.expanded_count}."
            )
        self._draw()

    def _reset_grid(self, _event):
        self.grid.fill(OPEN)
        self.start, self.goal = self.default_start, self.default_goal
        self._clear_search()
        self._draw()

    def _on_close(self, _event):
        self.timer.stop()


def show_grid(search, rows: int = 12, cols: int = 18):
    """Run the UI with the search callback(s) supplied by main.py."""
    ui = GridUI(search, rows, cols)
    ui.show()


def demo_search(grid: Grid, start: Cell, goal: Cell):
    """Use breadth-first search to preview the UI before integration."""
    frontier = deque([start])
    predecessors = {start: None}
    visited = []
    while frontier:
        row, col = cell = frontier.popleft()
        visited.append(cell)
        if cell == goal:
            path = []
            while cell is not None:
                path.append(cell)
                cell = predecessors[cell]
            return visited, path[::-1]

        for next_row, next_col in (
            (row - 1, col), (row + 1, col), (row, col - 1), (row, col + 1)
        ):
            if not (0 <= next_row < len(grid) and 0 <= next_col < len(grid[0])):
                continue
            neighbor = (next_row, next_col)
            if grid[next_row][next_col] == OPEN and neighbor not in predecessors:
                predecessors[neighbor] = cell
                frontier.append(neighbor)
    return visited, None


if __name__ == "__main__":
    show_grid(demo_search)
