"""Random maze generation by recursive backtracking, using a stack.

The cells where x and y are both even are "rooms". Every other cell starts as
a wall. Starting from the top-left room, the generator keeps moving to a random
neighbouring room it hasn't visited yet (two cells away), knocking down the wall
in between. When it reaches a room with no unvisited neighbours, it backs up
along the stack until it finds one that has. It stops when the stack is empty,
by which time every room has been visited.

Every room is joined to the others by exactly one route, so there is always a
path from the start to the end.
"""
import random

DIRECTIONS = [(0, -2), (2, 0), (0, 2), (-2, 0)]  # up, right, down, left: one room away


def lastRoom(size):
    """The highest even coordinate in a grid of this size. On an even size the
    last row or column can't be a room, so it stays a wall."""
    return size - 1 if size % 2 == 1 else size - 2


class MazeGenerator:
    """Makes a random maze on a grid by recursive backtracking."""

    def __init__(self, rng=None):
        # A random.Random can be passed in so that tests get the same maze each time.
        self.rng = rng if rng is not None else random.Random()
        self.stack = []        # List of Node: the rooms from the first one to the current one
        self.visited = set()   # Set of Node: rooms already joined to the maze

    def generate(self, grid):
        """Replace everything on the grid with a new maze, with the start in the
        top-left room and the end in the room in the far corner."""
        # 1. Every cell becomes a wall, and the start and end are removed.
        for column in grid.nodes:
            for node in column:
                node.setCellType("wall")
        grid.startNode = None
        grid.endNode = None

        # 2. Carve the maze, starting from the top-left room.
        first = grid.getNode(0, 0)
        first.setCellType("empty")
        self.stack = [first]
        self.visited = {first}
        while self.stack:
            current = self.stack[-1]  # peek: the room on top of the stack
            choices = self.unvisitedRooms(grid, current)
            if not choices:
                self.stack.pop()      # dead end: back up one room
                continue
            nextRoom = self.rng.choice(choices)
            between = grid.getNode((current.x + nextRoom.x) // 2, (current.y + nextRoom.y) // 2)
            between.setCellType("empty")
            nextRoom.setCellType("empty")
            self.visited.add(nextRoom)
            self.stack.append(nextRoom)

        # 3. The start in the top-left room and the end in the room in the far corner.
        grid.setStart(0, 0)
        grid.setEnd(lastRoom(grid.width), lastRoom(grid.height))

    def unvisitedRooms(self, grid, room):
        """The rooms two cells up, right, down and left of this one that are
        inside the grid and haven't been visited yet."""
        rooms = []
        for dx, dy in DIRECTIONS:
            x = room.x + dx
            y = room.y + dy
            if grid.isValidPosition(x, y):
                neighbour = grid.getNode(x, y)
                if neighbour not in self.visited:
                    rooms.append(neighbour)
        return rooms
