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
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.cellType = "empty"
        self.weight = EMPTY_COST

    def setCellType(self, cellType):
        if cellType not in CELL_COSTS:
            raise ValueError(
                f"Invalid cell type {cellType!r}: must be 'empty', 'wall' or 'weighted'"
            )
        self.cellType = cellType
        self.weight = CELL_COSTS[cellType]
