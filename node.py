"""One cell of the grid."""

EMPTY_COST = 1
WEIGHTED_COST = 5

# Each valid cell type and the cost of moving onto it.
# A wall is never entered, so its weight is never used; it keeps the empty cost.
CELL_COSTS = {
    "empty": EMPTY_COST,
    "wall": EMPTY_COST,
    "weighted": WEIGHTED_COST,
}


class Node:
    """A cell: its position, its type and the cost of moving onto it."""

    def __init__(self, x, y):
        self.x = x                  # column, 0 at the left
        self.y = y                  # row, 0 at the top
        self.cellType = "empty"     # "empty", "wall" or "weighted"
        self.weight = EMPTY_COST    # the cost of moving onto this cell

    def setCellType(self, cellType):
        """Change the type and set the matching weight, so the two can never
        get out of step. Anything but empty, wall or weighted is rejected."""
        if cellType not in CELL_COSTS:
            raise ValueError(
                f"Invalid cell type {cellType!r}: must be 'empty', 'wall' or 'weighted'"
            )
        self.cellType = cellType
        self.weight = CELL_COSTS[cellType]
