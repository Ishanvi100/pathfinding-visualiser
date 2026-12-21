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
    "weightLabel": "#404040",
}


class Visualiser:
    def __init__(self, root, grid):
        self.root = root
        self.grid = grid
        self.canvas = tk.Canvas(root, width=CANVAS_SIZE, height=CANVAS_SIZE, bg="white")
        self.canvas.pack()
        self.rectangles = {}
        self.labels = {}
        self.drawGrid()

    def drawGrid(self):
        self.cellWidth = CANVAS_SIZE / self.grid.width
        self.cellHeight = CANVAS_SIZE / self.grid.height
        for x in range(self.grid.width):
            for y in range(self.grid.height):
                x1 = x * self.cellWidth
                y1 = y * self.cellHeight
                rectangleId = self.canvas.create_rectangle(
                    x1, y1, x1 + self.cellWidth, y1 + self.cellHeight,
                    outline="grey",
                )
                self.rectangles[(x, y)] = rectangleId
                self.updateCell(self.grid.nodes[x][y])

    def updateCell(self, node):
        position = (node.x, node.y)
        self.canvas.itemconfig(self.rectangles[position], fill=self.getColour(node))

        if node.cellType == "weighted":
            if position not in self.labels:
                self.labels[position] = self.canvas.create_text(
                    (node.x + 0.5) * self.cellWidth,
                    (node.y + 0.5) * self.cellHeight,
                    text=str(node.weight),
                    fill=COLOURS["weightLabel"],
                    font=("Arial", int(self.cellHeight / 3)),
                )
        elif position in self.labels:
            self.canvas.delete(self.labels.pop(position))

    def getColour(self, node):
        if node is self.grid.startNode:
            return COLOURS["start"]
        if node is self.grid.endNode:
            return COLOURS["end"]
        return COLOURS[node.cellType]
