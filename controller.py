from algorithms import BFS
from grid import Grid

MODES = ["wall", "weight", "start", "end"]

EDITING_SCREEN = 1
VISUALISATION_SCREEN = 2
VISUALISATION_SCREENS = (2, 3)

START_PROMPT = "Place start & end, then press Run"
EDIT_BLOCKED_MESSAGE = "Stop the visualisation to edit the grid"
SIZE_NOT_A_NUMBER_MESSAGE = "Width and height must be whole numbers"


class Controller:
    def __init__(self, grid, visualiser):
        self.grid = grid
        self.visualiser = visualiser
        self.mode = "wall"
        self.currentScreen = EDITING_SCREEN

        self.visualiser.canvas.bind("<Button-1>", self.handleGridClick)
        self.visualiser.modeVar.trace_add("write", self.handleModeChange)
        self.visualiser.clearButton.config(command=self.clearGrid)
        self.visualiser.resizeButton.config(command=self.resizeGrid)
        self.visualiser.runButton.config(command=self.runAlgorithm)
        self.visualiser.stepBackButton.config(command=self.visualiser.stepBack)
        self.visualiser.stepForwardButton.config(command=self.visualiser.stepForward)
        self.showPrompt()

    def runAlgorithm(self):
        try:
            steps, path = BFS().run(self.grid)
        except ValueError as error:
            # No start or end yet, so stay on the editing screen.
            self.showMessage(str(error))
            return

        self.visualiser.loadRun(steps, path)
        self.currentScreen = VISUALISATION_SCREEN
        self.visualiser.showPlaybackControls()
        self.showMessage("")

    def setMode(self, mode):
        if mode not in MODES:
            raise ValueError(f"Invalid mode {mode!r}: must be one of {MODES}")
        self.mode = mode
        if self.visualiser.modeVar.get() != mode:
            self.visualiser.modeVar.set(mode)

    def handleModeChange(self, *args):
        self.setMode(self.visualiser.modeVar.get())

    def clearGrid(self):
        self.grid.clear()
        self.visualiser.redrawAll()
        self.showPrompt()

    def resizeGrid(self):
        try:
            width = int(self.visualiser.widthEntry.get())
            height = int(self.visualiser.heightEntry.get())
        except ValueError:
            self.showMessage(SIZE_NOT_A_NUMBER_MESSAGE)
            return

        try:
            newGrid = Grid(width, height)
        except ValueError as error:
            self.showMessage(str(error))
            return

        self.grid = newGrid
        self.visualiser.setGrid(newGrid)
        self.showPrompt()

    def handleGridClick(self, event):
        x = int(event.x // self.visualiser.cellWidth)
        y = int(event.y // self.visualiser.cellHeight)

        # Decision table 9.1: conditions are checked in order, C1 then C2 then C3.
        if self.currentScreen in VISUALISATION_SCREENS:
            # Rule 1 (A1)
            self.showMessage(EDIT_BLOCKED_MESSAGE)
        elif not self.grid.isValidPosition(x, y):
            # Rule 2 (A2): outside the grid, so ignore the click
            return
        elif self.isStartOrEnd(self.grid.nodes[x][y]):
            # Rule 3 (A3): walls, weights and markers can't cover the start or end
            return
        else:
            # Rule 4 (A4)
            self.applyMode(self.grid.nodes[x][y])
            self.showPrompt()
            # A5: once Metrics exists in Iteration 5, clear self.comparisonResults
            # here, because the stored results no longer match the grid.

    def isStartOrEnd(self, node):
        return node is self.grid.startNode or node is self.grid.endNode

    def applyMode(self, node):
        changed = [node]

        if self.mode == "wall":
            if node.cellType == "wall":
                node.setCellType("empty")
            else:
                self.grid.setObstacle(node.x, node.y)

        elif self.mode == "weight":
            if node.cellType == "weighted":
                node.setCellType("empty")
            else:
                self.grid.setWeight(node.x, node.y)

        elif self.mode == "start":
            if self.grid.startNode is not None:
                changed.append(self.grid.startNode)
            self.grid.setStart(node.x, node.y)

        elif self.mode == "end":
            if self.grid.endNode is not None:
                changed.append(self.grid.endNode)
            self.grid.setEnd(node.x, node.y)

        for changedNode in changed:
            self.visualiser.updateCell(changedNode)

    def showMessage(self, text):
        self.visualiser.setStatus(text)

    def showPrompt(self):
        self.visualiser.setStatus(START_PROMPT)
