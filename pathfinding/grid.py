import math

WALL = -1
STRAIGHT = [(-1, 0), (1, 0), (0, -1), (0, 1)]              # up, down, left, right
DIAGONAL = [(-1, -1), (-1, 1), (1, -1), (1, 1)]


class Grid:
    def __init__(self, cells, diagonal=False):
        self.cells = [list(row) for row in cells]
        self.rows = len(self.cells)
        self.cols = len(self.cells[0]) if self.rows else 0
        self.diagonal = diagonal

    def in_bounds(self, cell):
        r, c = cell
        return 0 <= r < self.rows and 0 <= c < self.cols

    def is_free(self, cell):
        return self.cells[cell[0]][cell[1]] != WALL

    def terrain_cost(self, cell):
        v = self.cells[cell[0]][cell[1]]
        return 1.0 if v == 0 else float(v)

    def neighbours(self, cell):
        # gives back (neighbour square, cost to step there) for every legal move
        r, c = cell
        moves = STRAIGHT + DIAGONAL if self.diagonal else STRAIGHT
        for dr, dc in moves:
            nxt = (r + dr, c + dc)
            if not self.in_bounds(nxt) or not self.is_free(nxt):
                continue
            if dr != 0 and dc != 0:
                # can't squeeze diagonally between two walls
                if not self.is_free((r + dr, c)) or not self.is_free((r, c + dc)):
                    continue
                yield nxt, math.sqrt(2) * self.terrain_cost(nxt)
            else:
                yield nxt, self.terrain_cost(nxt)

    @classmethod
    def from_strings(cls, rows, diagonal=False):
        # '#' = wall, '.' = free, '1'-'9' = harder terrain
        def parse(ch):
            if ch == "#":
                return WALL
            if ch == ".":
                return 0
            return int(ch)
        return cls([[parse(ch) for ch in row] for row in rows], diagonal)
