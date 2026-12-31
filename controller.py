"""The controller: it connects the buttons and mouse clicks in the Visualiser
to the Grid and the algorithms, and keeps track of which screen is showing."""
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

# The cell type each painting mode adds. Set Start and Set End don't paint.
PAINT_TYPES = {"wall": "wall", "weight": "weighted"}

# Screen 1 prompts: each one says what is still needed before Run can be pressed.
PLACE_BOTH_PROMPT = "Use Set Start and Set End to place the start and end, then press Run"
PLACE_START_PROMPT = "Now use Set Start to place the start, then press Run"
PLACE_END_PROMPT = "Now use Set End to place the end, then press Run"
READY_PROMPT = "Ready: choose an algorithm and press Run"
MAZE_READY_MESSAGE = "Random maze ready: choose an algorithm and press Run"

# Screen 1 errors.
SIZE_NOT_A_NUMBER_MESSAGE = "Width and height must be whole numbers"

# Screen 2 prompts.
READY_TO_PLAY = "Press Play to watch the search, or step through it"
RUNNING = "Running…"
PAUSED = "Paused"
FINISHED = "Finished – path found. Press View Results to compare"
FINISHED_NO_PATH = "Finished – no path found. Press View Results to compare"
EDIT_BLOCKED_MESSAGE = "Stop the visualisation to edit the grid"

# Screen 3 prompts. Screen 3 has no Stop button, so rule 1 points to Back to Editor there.
RESULTS_PROMPT = "Export Metrics saves this table. Back to Editor keeps the grid to try another algorithm"
RESULTS_EDIT_BLOCKED_MESSAGE = "Press Back to Editor to edit the grid"
EXPORT_FAILED_MESSAGE = "Could not save the file. Close it if it is open in another program, such as Excel, and try again."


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
    """Handles every button press and click. currentScreen says which of the
    three screens is showing: 1 editing, 2 visualisation, 3 results."""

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
        self.afterId = None  # the ID of the timer for the next step while playing
        self.showPrompt()  # also greys out Run, as there is no start or end yet

    # --- Screen 2: playing the replay ---

    def isPlaying(self):
        """True while the replay timer is running."""
        return self.afterId is not None

    def togglePlay(self):
        """The Play/Pause button."""
        if self.isPlaying():
            self.pause()
            self.updateStatus()
        else:
            self.play()

    def play(self):
        """Start stepping forward on a timer, from the start again if on the last step."""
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
        """Called by the timer: show the next step, then set the timer again."""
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
        """Cancel the timer, if there is one."""
        if self.afterId is not None:
            self.visualiser.root.after_cancel(self.afterId)
            self.afterId = None
        self.visualiser.setPlaying(False)

    def stepForward(self):
        """The Step Forward button: pause, then move on one step."""
        self.pause()
        self.visualiser.stepForward()
        self.updateStatus()

    def stepBack(self):
        """The Step Back button: pause, then go back one step."""
        self.pause()
        self.visualiser.stepBack()
        self.updateStatus()

    # --- Moving between screens ---

    def runAlgorithm(self):
        """Screen 1 to screen 2: run the chosen algorithm and load its steps."""
        try:
            # Whichever algorithm is selected in the dropdown.
            algorithm = ALGORITHMS[self.visualiser.getAlgorithmName()]()
            steps, finalPath, metrics = Metrics.measure(algorithm, self.grid)
        except ValueError as error:
            # No start or end yet, so stay on the editing screen. Run is greyed
            # out until both are placed, so this is only a safety net.
            self.showMessage(str(error))
            return

        # Running the same algorithm again replaces its entry.
        self.comparisonResults[algorithm.name] = metrics
        self.visualiser.loadRun(steps, finalPath, algorithm.name)
        self.currentScreen = VISUALISATION_SCREEN
        self.visualiser.showPlaybackControls()
        if self.visualiser.isLastStep():
            self.updateStatus()  # only one step (a walled-in start): already finished
        else:
            self.showMessage(READY_TO_PLAY)  # nothing has played yet

    def viewResults(self):
        """Screen 2 to screen 3. The button only shows on the last step."""
        visualiser = self.visualiser
        if self.currentScreen != VISUALISATION_SCREEN or not visualiser.isLastStep():
            return
        self.pause()
        self.currentScreen = RESULTS_SCREEN
        visualiser.showResults(visualiser.algorithmName, self.comparisonResults, list(ALGORITHMS))
        self.updateStatus()

    def backToEditor(self):
        """Screen 3 to screen 1. Like Stop, this keeps the grid and
        comparisonResults, so another algorithm can be run and compared."""
        self.stop()

    def tryAnotherGrid(self):
        """Screen 3 to screen 1 with a blank grid of the same size. Clearing the
        grid also empties comparisonResults, as the results were for the old grid."""
        self.stop()
        self.clearGrid()

    def stop(self):
        """Screen 2 or 3 back to screen 1, keeping the grid."""
        self.pause()
        self.visualiser.clearRun()
        self.currentScreen = EDITING_SCREEN
        self.visualiser.showEditingControls()
        self.showPrompt()

    def exportResults(self):
        """Screen 3: save the comparison table to a CSV file."""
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
        """The status on screens 2 and 3, from where the replay is up to."""
        visualiser = self.visualiser
        if self.currentScreen == RESULTS_SCREEN:
            self.showMessage(RESULTS_PROMPT)
        elif visualiser.isLastStep():
            self.showMessage(FINISHED if visualiser.finalPath else FINISHED_NO_PATH)
        elif self.isPlaying():
            self.showMessage(RUNNING)
        else:
            self.showMessage(PAUSED)

    # --- Screen 1: editing the grid ---

    def setMode(self, mode):
        """Change what a click on the grid does: wall, weight, start or end."""
        if mode not in MODES:
            raise ValueError(f"Invalid mode {mode!r}: must be one of {MODES}")
        self.mode = mode
        if self.visualiser.modeVar.get() != mode:
            self.visualiser.modeVar.set(mode)

    def handleModeChange(self, *args):
        """Called when one of the mode buttons is pressed."""
        self.setMode(self.visualiser.modeVar.get())

    def clearGrid(self):
        """Make every cell empty and remove the start and end."""
        self.grid.clear()
        self.clearComparison()
        self.visualiser.redrawAll()
        self.showPrompt()

    def randomMaze(self):
        """Screen 1: replace the whole grid with a new random maze, with the start
        and end already placed in opposite corners."""
        if self.currentScreen != EDITING_SCREEN:
            return
        self.mazeGenerator.generate(self.grid)
        self.clearComparison()  # A5: the grid has changed, so old results no longer apply
        self.visualiser.redrawAll()
        self.updateRunButton()
        self.showMessage(MAZE_READY_MESSAGE)

    def resizeGrid(self):
        """Replace the grid with a new, empty one of the size in the two boxes."""
        try:
            width = int(self.visualiser.widthEntry.get())
            height = int(self.visualiser.heightEntry.get())
        except ValueError:
            self.showMessage(SIZE_NOT_A_NUMBER_MESSAGE)
            return

        try:
            newGrid = Grid(width, height)
        except ValueError as error:
            # Outside 5 to 100: the old grid is kept.
            self.showMessage(str(error))
            return

        self.grid = newGrid
        self.visualiser.setGrid(newGrid)
        self.clearComparison()
        self.showPrompt()

    def handleGridClick(self, event):
        """A click on the grid, worked through decision table 9.1."""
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
            # The start or end may have just been placed, so the prompt and the
            # Run button are updated.
            self.showPrompt()
            # A5: the stored results no longer match the grid.
            self.clearComparison()

    def handleGridDrag(self, event):
        """<B1-Motion> fires for every pixel the mouse moves with the button held."""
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
        """Paint one cell the drag passes over, if a click there would go the same way."""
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
        """The mouse button was let go: paint up to where it was let go, then
        end the drag."""
        if event is not None:
            # After a fast drag, Windows can report the release without a motion
            # event for the last few cells, so the line is finished here.
            self.handleGridDrag(event)
        self.dragAdding = None
        self.lastDragCell = None

    def clearComparison(self):
        """Called whenever the grid is edited: a click that changes a cell (A5),
        a drag, Clear Grid, Random Maze or Resize."""
        self.comparisonResults = {}

    def isStartOrEnd(self, node):
        """True if the node is the start or the end (rule 3)."""
        return node is self.grid.startNode or node is self.grid.endNode

    def applyMode(self, node):
        """Change the clicked node for the current mode, then redraw every cell
        that changed (moving the start or end changes the old one as well)."""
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

    # --- Status bar and Run button ---

    def showMessage(self, text):
        """Show text in the status bar."""
        self.visualiser.setStatus(text)

    def showPrompt(self):
        """Screen 1: say what is still needed, and grey out Run until it is ready."""
        hasStart = self.grid.startNode is not None
        hasEnd = self.grid.endNode is not None
        if hasStart and hasEnd:
            self.showMessage(READY_PROMPT)
        elif hasStart:
            self.showMessage(PLACE_END_PROMPT)
        elif hasEnd:
            self.showMessage(PLACE_START_PROMPT)
        else:
            self.showMessage(PLACE_BOTH_PROMPT)
        self.updateRunButton()

    def updateRunButton(self):
        """Run can only be pressed once both the start and the end are placed.
        This isn't in the design: it was added in iteration 5 so the user can't
        press Run too early (SC1)."""
        ready = self.grid.startNode is not None and self.grid.endNode is not None
        self.visualiser.setRunEnabled(ready)
