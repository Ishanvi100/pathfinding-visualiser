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


MODE_BUTTONS = [
    ("Wall", "wall"),
    ("Weight", "weight"),
    ("Set Start", "start"),
    ("Set End", "end"),
]


class Visualiser:
    def __init__(self, root, grid):
        self.root = root
        self.grid = grid
        self.buildControls()
        self.canvas = tk.Canvas(root, width=CANVAS_SIZE, height=CANVAS_SIZE, bg="white")
        self.canvas.pack(padx=5)
        self.statusLabel = tk.Label(root, text="", anchor="w")
        self.statusLabel.pack(fill="x", padx=5, pady=5)
        self.rectangles = {}
        self.labels = {}
        self.drawGrid()

    def buildControls(self):
        controls = tk.Frame(self.root)
        controls.pack(fill="x", padx=5, pady=5)

        self.modeVar = tk.StringVar(self.root, value="wall")
        self.modeButtons = {}
        for text, mode in MODE_BUTTONS:
            button = tk.Radiobutton(
                controls, text=text, value=mode, variable=self.modeVar,
                indicatoron=False, width=9,
            )
            button.pack(side="left")
            self.modeButtons[mode] = button

        self.clearButton = tk.Button(controls, text="Clear Grid")
        self.clearButton.pack(side="left", padx=(10, 0))

        tk.Label(controls, text="Width").pack(side="left", padx=(10, 2))
        self.widthEntry = tk.Entry(controls, width=4)
        self.widthEntry.insert(0, str(self.grid.width))
        self.widthEntry.pack(side="left")

        tk.Label(controls, text="Height").pack(side="left", padx=(5, 2))
        self.heightEntry = tk.Entry(controls, width=4)
        self.heightEntry.insert(0, str(self.grid.height))
        self.heightEntry.pack(side="left")

        self.resizeButton = tk.Button(controls, text="Resize")
        self.resizeButton.pack(side="left", padx=(5, 0))

    def setGrid(self, grid):
        self.grid = grid
        self.canvas.delete("all")
        self.rectangles = {}
        self.labels = {}
        self.drawGrid()

    def redrawAll(self):
        for column in self.grid.nodes:
            for node in column:
                self.updateCell(node)

    def setStatus(self, text):
        self.statusLabel.config(text=text)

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
