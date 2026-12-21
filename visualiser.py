import tkinter as tk

CANVAS_SIZE = 600

COLOURS = {
    "empty": "#FFFFFF",
    "wall": "#404040",
    "weighted": "#B8956A",
    "start": "#2EAD4B",
    "end": "#E53935",
    "frontier": "#FFE0B2",
    "visited": "#64A8E8",
    "path": "#FFE135",
}


class Visualiser:
    def __init__(self, root, grid):
        self.root = root
        self.grid = grid
        self.canvas = tk.Canvas(root, width=CANVAS_SIZE, height=CANVAS_SIZE, bg="white")
        self.canvas.pack()
        self.rectangles = {}
        self.drawGrid()

    def drawGrid(self):
        cellWidth = CANVAS_SIZE / self.grid.width
        cellHeight = CANVAS_SIZE / self.grid.height
        for x in range(self.grid.width):
            for y in range(self.grid.height):
                node = self.grid.nodes[x][y]
                x1 = x * cellWidth
                y1 = y * cellHeight
                rectangleId = self.canvas.create_rectangle(
                    x1, y1, x1 + cellWidth, y1 + cellHeight,
                    fill=self.getColour(node),
                    outline="grey",
                )
                self.rectangles[(x, y)] = rectangleId

    def getColour(self, node):
        if node is self.grid.startNode:
            return COLOURS["start"]
        if node is self.grid.endNode:
            return COLOURS["end"]
        return COLOURS[node.cellType]
