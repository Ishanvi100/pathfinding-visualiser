import os

from algorithms import BFS, AStar, Dijkstra
from grid import Grid
from maze import MazeGenerator
from metrics import Metrics

MODES = ["wall", "weight", "start", "end"]

# The algorithms offered in the dropdown, by the name shown, in menu order.
ALGORITHMS = {BFS.name: BFS, Dijkstra.name: Dijkstra, AStar.name: AStar}

EDITING_SCREEN = 1
VISUALISATION_SCREEN = 2
RESULTS_SCREEN = 3
VISUALISATION_SCREENS = (2, 3)

START_PROMPT = "Place start & end, then press Run"
EDIT_BLOCKED_MESSAGE = "Stop the visualisation to edit the grid"
# Screen 3 has no Stop button, so rule 1 points to Back to Editor there.
RESULTS_EDIT_BLOCKED_MESSAGE = "Press Back to Editor to edit the grid"
SIZE_NOT_A_NUMBER_MESSAGE = "Width and height must be whole numbers"

# The cell type each painting mode adds. Set Start and Set End don't paint.
PAINT_TYPES = {"wall": "wall", "weight": "weighted"}
MAZE_READY_MESSAGE = "Random maze ready: choose an algorithm and press Run"
EXPORT_FAILED_MESSAGE = "Could not save the file. Close it if it is open in another program, such as Excel, and try again."

RUNNING = "Running…"
PAUSED = "Paused"
FINISHED = "Finished"
FINISHED_NO_PATH = "Finished – no path found"


def lineCells(x0, y0, x1, y1):
    """The cells on a straight line from (x0, y0) to (x1, y1), both included,
    in order (Bresenham's line algorithm)."""
    cells = []
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    stepX = 1 if x0 < x1 else -1
    stepY = 1 if y0 < y1 else -1
    error = dx + dy
    while True:
        cells.append((x0, y0))
        if x0 == x1 and y0 == y1:
            return cells
        doubled = 2 * error
        if doubled >= dy:
            error += dy
            x0 += stepX
        if doubled <= dx:
            error += dx
            y0 += stepY


class Controller:
    def __init__(self, grid, visualiser):
        self.grid = grid
        self.visualiser = visualiser
        self.mode = "wall"
        self.currentScreen = EDITING_SCREEN
        # The Metrics of the last run of each algorithm on this grid, keyed by
        # the algorithm's name. Emptied whenever the grid is edited.
        self.comparisonResults = {}

        self.visualiser.canvas.bind("<Button-1>", self.handleGridClick)
        self.visualiser.canvas.bind("<B1-Motion>", self.handleGridDrag)
        self.visualiser.canvas.bind("<ButtonRelease-1>", self.endDrag)
        # While dragging: True if the first click added a wall or weight, False if
        # it removed one, None if the drag shouldn't paint at all.
        self.dragAdding = None
        self.lastDragCell = None
        self.visualiser.modeVar.trace_add("write", self.handleModeChange)
        self.visualiser.clearButton.config(command=self.clearGrid)
        self.visualiser.mazeButton.config(command=self.randomMaze)
        self.mazeGenerator = MazeGenerator()
        self.visualiser.resizeButton.config(command=self.resizeGrid)
        self.visualiser.runButton.config(command=self.runAlgorithm)
        self.visualiser.setAlgorithmChoices(list(ALGORITHMS))
        self.visualiser.playButton.config(command=self.togglePlay)
        self.visualiser.stepBackButton.config(command=self.stepBack)
        self.visualiser.stepForwardButton.config(command=self.stepForward)
        self.visualiser.stopButton.config(command=self.stop)
        self.visualiser.viewResultsButton.config(command=self.viewResults)
        self.visualiser.backToEditorButton.config(command=self.backToEditor)
        self.visualiser.tryAnotherGridButton.config(command=self.tryAnotherGrid)
        self.visualiser.exportButton.config(command=self.exportResults)
        self.afterId = None
        self.showPrompt()

    def isPlaying(self):
        return self.afterId is not None

    def togglePlay(self):
        if self.isPlaying():
            self.pause()
            self.updateStatus()
        else:
            self.play()

    def play(self):
        # Already playing: a second timer would make the replay run at double speed.
        if self.isPlaying():
            return
        visualiser = self.visualiser
        if visualiser.isLastStep():
            visualiser.showStep(0)
        if visualiser.isLastStep():
            # Only one step (e.g. a walled-in start): nothing to play.
            self.updateStatus()
            return
        visualiser.setPlaying(True)
        self.afterId = visualiser.root.after(visualiser.getSpeed(), self.playTick)
        self.updateStatus()

    def playTick(self):
        # This timer has fired, so its ID is no longer valid.
        self.afterId = None
        visualiser = self.visualiser
        visualiser.stepForward()
        if visualiser.currentStep < len(visualiser.steps) - 1:
            # The slider is read again here, so a change takes effect on the next step.
            self.afterId = visualiser.root.after(visualiser.getSpeed(), self.playTick)
        else:
            # Last step: stop by itself, or the timer would keep firing.
            visualiser.setPlaying(False)
            self.updateStatus()
        # No status update on the other ticks: Play already said "Running…",
        # and rewriting it every tick would wipe a Rule 1 message straight away.

    def pause(self):
        if self.afterId is not None:
            self.visualiser.root.after_cancel(self.afterId)
            self.afterId = None
        self.visualiser.setPlaying(False)

    def stepForward(self):
        self.pause()
        self.visualiser.stepForward()
        self.updateStatus()

    def stepBack(self):
        self.pause()
        self.visualiser.stepBack()
        self.updateStatus()

    def runAlgorithm(self):
        try:
            # Whichever algorithm is selected in the dropdown.
            algorithm = ALGORITHMS[self.visualiser.getAlgorithmName()]()
            steps, path, metrics = Metrics.measure(algorithm, self.grid)
        except ValueError as error:
            # No start or end yet, so stay on the editing screen.
            self.showMessage(str(error))
            return

        # Running the same algorithm again replaces its entry.
        self.comparisonResults[algorithm.name] = metrics
        self.visualiser.loadRun(steps, path, algorithm.name)
        self.currentScreen = VISUALISATION_SCREEN
        self.visualiser.showPlaybackControls()
        self.updateStatus()

    def viewResults(self):
        # Screen 2 to screen 3. The button only shows on the last step.
        visualiser = self.visualiser
        if self.currentScreen != VISUALISATION_SCREEN or not visualiser.isLastStep():
            return
        self.pause()
        self.currentScreen = RESULTS_SCREEN
        visualiser.showResults(visualiser.algorithmName, self.comparisonResults, list(ALGORITHMS))
        self.updateStatus()

    def backToEditor(self):
        # Screen 3 to screen 1. Like Stop, this keeps the grid and
        # comparisonResults, so another algorithm can be run and compared.
        self.stop()

    def tryAnotherGrid(self):
        # Screen 3 to screen 1 with a blank grid of the same size. Clearing the
        # grid also empties comparisonResults, as the results were for the old grid.
        self.stop()
        self.clearGrid()

    def exportResults(self):
        # Screen 3: save the comparison table to a CSV file.
        filename = self.visualiser.askSaveFilename()
        if not filename:
            # Cancelled: asksaveasfilename returns an empty string.
            return
        try:
            Metrics.exportCSV(filename, self.comparisonResults, list(ALGORITHMS))
        except (PermissionError, OSError):
            # For example, the file is open in Excel, or the folder can't be written to.
            self.showMessage(EXPORT_FAILED_MESSAGE)
            return
        self.showMessage(f"Results saved to {os.path.basename(filename)}")

    def updateStatus(self):
        visualiser = self.visualiser
        if visualiser.isLastStep():
            self.showMessage(FINISHED if visualiser.path else FINISHED_NO_PATH)
        elif self.isPlaying():
            self.showMessage(RUNNING)
        else:
            self.showMessage(PAUSED)

    def stop(self):
        self.pause()
        self.visualiser.clearRun()
        self.currentScreen = EDITING_SCREEN
        self.visualiser.showEditingControls()
        self.showPrompt()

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
        self.clearComparison()
        self.visualiser.redrawAll()
        self.showPrompt()

    def randomMaze(self):
        # Screen 1: replace the whole grid with a new random maze, with the start
        # and end already placed in opposite corners.
        if self.currentScreen != EDITING_SCREEN:
            return
        self.mazeGenerator.generate(self.grid)
        self.clearComparison()  # A5: the grid has changed, so old results no longer apply
        self.visualiser.redrawAll()
        self.showMessage(MAZE_READY_MESSAGE)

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
        self.clearComparison()
        self.showPrompt()

    def handleGridClick(self, event):
        x = int(event.x // self.visualiser.cellWidth)
        y = int(event.y // self.visualiser.cellHeight)
        # A drag only paints if this click changed a wall or weight (rule 4).
        self.dragAdding = None

        # Decision table 9.1: conditions are checked in order, C1 then C2 then C3.
        if self.currentScreen in VISUALISATION_SCREENS:
            # Rule 1 (A1)
            if self.currentScreen == RESULTS_SCREEN:
                self.showMessage(RESULTS_EDIT_BLOCKED_MESSAGE)
            else:
                self.showMessage(EDIT_BLOCKED_MESSAGE)
        elif not self.grid.isValidPosition(x, y):
            # Rule 2 (A2): outside the grid, so ignore the click
            return
        elif self.isStartOrEnd(self.grid.nodes[x][y]):
            # Rule 3 (A3): walls, weights and markers can't cover the start or end
            return
        else:
            # Rule 4 (A4)
            node = self.grid.nodes[x][y]
            if self.mode in PAINT_TYPES:
                # Remember which way this click went, so a drag paints the same way.
                self.dragAdding = node.cellType != PAINT_TYPES[self.mode]
                self.lastDragCell = (x, y)
            self.applyMode(node)
            self.showPrompt()
            # A5: the stored results no longer match the grid.
            self.clearComparison()

    def handleGridDrag(self, event):
        # <B1-Motion> fires for every pixel the mouse moves with the button held.
        if self.dragAdding is None or self.currentScreen != EDITING_SCREEN:
            return
        x = int(event.x // self.visualiser.cellWidth)
        y = int(event.y // self.visualiser.cellHeight)
        if (x, y) == self.lastDragCell:
            # Still in the same cell: it was already painted on the way in.
            return
        lastX, lastY = self.lastDragCell
        self.lastDragCell = (x, y)
        # When the mouse moves fast, Windows doesn't report every pixel, so the
        # mouse can jump over cells. Paint every cell on the straight line from
        # the last cell to this one, so a quick drag leaves no gaps.
        for cellX, cellY in lineCells(lastX, lastY, x, y)[1:]:
            self.paintCell(cellX, cellY)

    def paintCell(self, x, y):
        if not self.grid.isValidPosition(x, y):
            return                                  # rule 2: outside the grid
        node = self.grid.nodes[x][y]
        if self.isStartOrEnd(node):
            return                                  # rule 3: never paint over them
        adds = node.cellType != PAINT_TYPES[self.mode]
        if adds != self.dragAdding:
            # Paint, don't toggle: a click here would go the other way
            # (for example, remove a wall during a drag that adds walls).
            return
        self.applyMode(node)
        self.clearComparison()                      # A5

    def endDrag(self, event=None):
        self.dragAdding = None
        self.lastDragCell = None

    def clearComparison(self):
        # Called whenever the grid is edited: a click that changes a cell (A5),
        # Clear Grid, or Resize.
        self.comparisonResults = {}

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
