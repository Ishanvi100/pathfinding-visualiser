"""The grid of nodes, and the start and end."""
from node import Node

MIN_SIZE = 5
MAX_SIZE = 100


class Grid:
    """nodes[x][y] is the node in column x, row y."""

    def __init__(self, width, height):
        if width < MIN_SIZE or width > MAX_SIZE:
            raise ValueError(f"Width must be between {MIN_SIZE} and {MAX_SIZE}")
        if height < MIN_SIZE or height > MAX_SIZE:
            raise ValueError(f"Height must be between {MIN_SIZE} and {MAX_SIZE}")

        self.width = width
        self.height = height

        self.nodes = []
        for x in range(width):
            column = []
            for y in range(height):
                column.append(Node(x, y))
            self.nodes.append(column)

        self.startNode = None
        self.endNode = None

    def isValidPosition(self, x, y):
        """True if (x, y) is inside the grid."""
        return 0 <= x < self.width and 0 <= y < self.height

    def getNeighbours(self, node):
        """The nodes above, right of, below and left of this one, in that order,
        leaving out walls and anything outside the grid."""
        neighbours = []
        for dx, dy in [(0, -1), (1, 0), (0, 1), (-1, 0)]:
            x = node.x + dx
            y = node.y + dy
            if not self.isValidPosition(x, y):
                continue
            neighbour = self.nodes[x][y]
            if neighbour.cellType != "wall":
                neighbours.append(neighbour)
        return neighbours

    def getNode(self, x, y):
        """The node at (x, y). Raises ValueError if it is outside the grid."""
        if not self.isValidPosition(x, y):
            raise ValueError(f"({x}, {y}) is outside the grid")
        return self.nodes[x][y]

    def setObstacle(self, x, y):
        """Make (x, y) a wall. The start and end can't be walls."""
        node = self.getNode(x, y)
        if node is self.startNode or node is self.endNode:
            raise ValueError("The start or end node can't be a wall")
        node.setCellType("wall")

    def setWeight(self, x, y):
        """Make (x, y) a weighted cell. The start and end can't be weighted."""
        node = self.getNode(x, y)
        if node is self.startNode or node is self.endNode:
            raise ValueError("The start or end node can't be weighted")
        node.setCellType("weighted")

    def setStart(self, x, y):
        """Move the start to (x, y), clearing any wall or weight there."""
        node = self.getNode(x, y)
        if node is self.endNode:
            raise ValueError("The start node can't be the same as the end node")
        node.setCellType("empty")
        self.startNode = node

    def setEnd(self, x, y):
        """Move the end to (x, y), clearing any wall or weight there."""
        node = self.getNode(x, y)
        if node is self.startNode:
            raise ValueError("The end node can't be the same as the start node")
        node.setCellType("empty")
        self.endNode = node

    def clear(self):
        """Make every cell empty and remove the start and end."""
        for column in self.nodes:
            for node in column:
                node.setCellType("empty")
        self.startNode = None
        self.endNode = None
