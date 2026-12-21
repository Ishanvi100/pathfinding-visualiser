from node import Node

MIN_SIZE = 5
MAX_SIZE = 100


class Grid:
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
