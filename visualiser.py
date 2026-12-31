"""The view: draws the grid and every screen's controls, and replays a run.
It never changes the grid itself; the controller does that."""
import tkinter as tk
from tkinter import filedialog
from tkinter import font as tkfont
from tkinter import ttk

CANVAS_SIZE = 600  # the grid is always drawn 600 x 600 pixels, whatever its size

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

# Legend entries: (text, key in COLOURS). Colours come from COLOURS, so the
# legend can never show a different colour from the grid.
LEGEND = [
    ("Start", "start"),
    ("End", "end"),
    ("Wall", "wall"),
    ("Weighted (5)", "weighted"),
    ("Frontier", "frontier"),
    ("Visited", "visited"),
    ("Path", "path"),
]
SWATCH_SIZE = 14

MIN_SPEED = 50  # milliseconds between steps while playing
MAX_SPEED = 2000
DEFAULT_SPEED = 200

# Internal state panel: one row per queue entry in the Step's snapshot.
# (key, heading, widest text it must fit). Widths are measured in the real font,
# so they scale with the screen: the largest grid is 100x100, and the dearest
# cost is under 100,000 (10,000 cells at most 5 each).
STATE_COLUMNS = [("node", "Node", "(100, 100)"), ("g", "g", "00000"), ("h", "h", "00000"), ("f", "f", "00000")]
STATE_STYLE = "State.Treeview"
STATE_ROWS = 20  # the snapshot holds at most 20 entries
NO_VALUE = "–"   # shown wherever a value is None (BFS has no g, h or f)
# What the column headings mean, so the table can be read without instructions.
# One line each, so the key is no wider than the table.
STATE_KEY = ["g = cost so far", "h = estimate to end", "f = g + h"]

# Screen 3's comparison table: one row per algorithm. (key, heading, widest text
# it must fit), measured in the real font like the state panel.
COMPARISON_COLUMNS = [
    ("algorithm", "Algorithm", "Dijkstra's"),
    ("visited", "Nodes visited", "10000"),
    ("length", "Path length", "10000"),
    ("cost", "Path cost", "100000"),
    ("time", "Time (ms)", "00000.000"),
]
NOT_RUN_NOTE = f"{NO_VALUE} = not run on this grid yet"

# What the replay has done to each node so far (see displayStateAt).
UNTOUCHED = "untouched"
FRONTIER = "frontier"
VISITED = "visited"
PATH = "path"


def formatValue(value):
    """A value for a table cell: a dash for None."""
    return NO_VALUE if value is None else str(value)


def stateRow(entry):
    """A snapshot entry (node, g, h, f) as the text shown in each column."""
    node, g, h, f = entry
    return (f"({node.x}, {node.y})", formatValue(g), formatValue(h), formatValue(f))


def moreText(step):
    """The line under the state table. The snapshot stops at 20 entries;
    queueSize counts all of them."""
    hidden = step.queueSize - len(step.queueSnapshot)
    return f"and {hidden} more" if hidden > 0 else ""


def summaryText(name, metrics):
    """Screen 3's summary line for the run just watched."""
    steps = f"{name}: {metrics.nodesVisited} steps taken"
    if metrics.pathLength == 0:
        return f"{steps} · No path found"
    return f"{steps} · Path length {metrics.pathLength} · Path cost {metrics.pathCost}"


def comparisonRow(name, metrics):
    """One row of the comparison table; dashes if the algorithm hasn't been run."""
    if metrics is None:
        return (name, NO_VALUE, NO_VALUE, NO_VALUE, NO_VALUE)
    return (name, str(metrics.nodesVisited), str(metrics.pathLength), str(metrics.pathCost),
            f"{metrics.timeElapsed:.3f}")


def displayStateAt(grid, steps, i, finalPath):
    """The state of every node after step i, worked out from the start. The path
    is only shown on the last step."""
    if i < 0 or i >= len(steps):
        raise ValueError("Step index out of range")
    state = {}
    for column in grid.nodes:
        for node in column:
            state[node] = UNTOUCHED
    for k in range(i + 1):
        applyStep(state, steps[k])
    if i == len(steps) - 1 and finalPath:
        for node in finalPath:
            state[node] = PATH
    return state


def applyStep(state, step):
    """Mark the new frontier nodes, then the expanded node, as one step does."""
    for node in step.newFrontier:
        state[node] = FRONTIER
    state[step.currentNode] = VISITED


class Visualiser:
    """The window: the grid canvas, the controls for each screen, the legend
    and the status bar."""

    def __init__(self, root, grid):
        self.root = root
        self.grid = grid
        self.buildControls()
        self.buildPlaybackControls()
        self.buildResultsScreen()
        self.canvas = tk.Canvas(root, width=CANVAS_SIZE, height=CANVAS_SIZE, bg="white")
        self.canvas.pack(padx=5)
        self.buildLegend()
        # width=1 stops a long message from making the window wider. Instead the
        # text wraps onto more lines, at whatever width the window already is.
        self.statusLabel = tk.Label(root, text="", anchor="w", justify="left",
                                    width=1, wraplength=CANVAS_SIZE)
        self.statusLabel.pack(fill="x", padx=5, pady=5)
        self.statusLabel.bind("<Configure>", self.wrapStatus)
        self.rectangles = {}
        self.labels = {}
        self.steps = []          # List of Step: the run being replayed
        self.finalPath = []      # List of Node: that run's path, shown on the last step
        self.algorithmName = ""
        self.currentStep = None  # index into steps, or None on screen 1
        self.state = None        # each node's replay state, or None on screen 1
        self.drawGrid()

    def buildControls(self):
        """Screen 1's controls along the top."""
        controls = tk.Frame(self.root)
        controls.pack(fill="x", padx=5, pady=5)
        self.editingControls = controls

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
        self.mazeButton = tk.Button(controls, text="Random Maze")
        self.mazeButton.pack(side="left", padx=(5, 0))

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

        tk.Label(controls, text="Algorithm").pack(side="left", padx=(10, 2))
        self.algorithmVar = tk.StringVar(self.root)
        # Read-only, so only the names in the list can be chosen. The controller
        # fills in the list, so the view doesn't need to know the algorithms.
        self.algorithmMenu = ttk.Combobox(
            controls, textvariable=self.algorithmVar, state="readonly", width=10,
        )
        self.algorithmMenu.pack(side="left")

        self.runButton = tk.Button(controls, text="Run", width=6)
        self.runButton.pack(side="left", padx=(10, 0))

    def buildLegend(self):
        """A coloured square and a label for each cell colour, under the grid."""
        legend = tk.Frame(self.root)
        legend.pack(fill="x", padx=5, pady=(5, 0))
        self.legend = legend
        self.legendSwatches = {}

        for text, key in LEGEND:
            swatch = tk.Canvas(
                legend, width=SWATCH_SIZE, height=SWATCH_SIZE, highlightthickness=0,
            )
            swatch.create_rectangle(
                0, 0, SWATCH_SIZE - 1, SWATCH_SIZE - 1,
                fill=COLOURS[key], outline="grey",
            )
            swatch.pack(side="left", padx=(8, 3))
            tk.Label(legend, text=text).pack(side="left")
            self.legendSwatches[text] = swatch

    def legendColour(self, text):
        """The colour of one legend square (used by the tests)."""
        swatch = self.legendSwatches[text]
        return swatch.itemcget(swatch.find_all()[0], "fill")

    def buildPlaybackControls(self):
        """Screen 2's controls. Built now but not packed: they only appear on screen 2."""
        controls = tk.Frame(self.root)
        self.playbackControls = controls

        self.playButton = tk.Button(controls, text="Play", width=8)
        self.playButton.pack(side="left")

        self.stepBackButton = tk.Button(controls, text="Step Back", width=10)
        self.stepBackButton.pack(side="left", padx=(5, 0))

        self.stepForwardButton = tk.Button(controls, text="Step Forward", width=10)
        self.stepForwardButton.pack(side="left", padx=(5, 0))

        self.stopButton = tk.Button(controls, text="Stop", width=6)
        self.stopButton.pack(side="left", padx=(10, 0))

        # Only packed on the last step (updatePlayback), so the user can still
        # step back before moving on to screen 3.
        self.viewResultsButton = tk.Button(controls, text="View Results")

        self.speedScale = tk.Scale(
            controls, from_=MIN_SPEED, to=MAX_SPEED, orient="horizontal",
            label="Speed (ms per step)", length=200, resolution=10,
        )
        self.speedScale.set(DEFAULT_SPEED)
        self.speedScale.pack(side="right")

        self.buildMetricsPanel()
        self.buildStatePanel()

    def buildMetricsPanel(self):
        """The live metrics, only shown on screen 2."""
        # Fixed widths stop the labels shifting as the numbers grow (a 100x100
        # grid can reach "Step 10000 of 10000").
        panel = tk.LabelFrame(self.root, text="Live metrics")
        self.metricsPanel = panel

        self.algorithmLabel = tk.Label(panel, text="", width=22, anchor="w")
        self.algorithmLabel.pack(side="left", padx=(5, 0))

        self.visitedLabel = tk.Label(panel, text="", width=20, anchor="w")
        self.visitedLabel.pack(side="left")

        self.frontierLabel = tk.Label(panel, text="", width=20, anchor="w")
        self.frontierLabel.pack(side="left")

        self.stepLabel = tk.Label(panel, text="", width=19, anchor="w")
        self.stepLabel.pack(side="left")

    def buildStatePanel(self):
        """The internal state panel: the queue, only shown on screen 2, to the
        right of the grid."""
        panel = tk.LabelFrame(self.root, text="Internal state")
        self.statePanel = panel

        tk.Label(panel, text="Queue (next out at the top)", anchor="w").pack(fill="x", padx=5)
        self.stateKeyLabel = tk.Label(panel, text="\n".join(STATE_KEY), anchor="w", justify="left")
        self.stateKeyLabel.pack(fill="x", padx=5, pady=(2, 2))
        # The default row height is fixed in pixels, which clips the text on a
        # high-DPI screen, so it is set from the height of the font instead.
        font = tkfont.nametofont("TkDefaultFont")
        ttk.Style(self.root).configure(STATE_STYLE, rowheight=font.metrics("linespace") + 4)
        self.stateTable = ttk.Treeview(
            panel, columns=[key for key, _, _ in STATE_COLUMNS], show="headings",
            height=STATE_ROWS, selectmode="none", style=STATE_STYLE,
        )
        for key, heading, widest in STATE_COLUMNS:
            self.stateTable.heading(key, text=heading)
            self.stateTable.column(key, width=font.measure(widest) + 16, anchor="center", stretch=False)
        self.stateTable.pack(padx=5)

        self.moreLabel = tk.Label(panel, text="", anchor="w")
        self.moreLabel.pack(fill="x", padx=5, pady=(2, 5))

    def buildResultsScreen(self):
        """Screen 3, laid out as in Figure 3: the summary line across the top, the
        grid on the left, and a right-hand column with the comparison table and,
        under it, the button panel. Built now but not packed until View Results."""
        controls = tk.Frame(self.root)
        self.resultsControls = controls
        self.summaryLabel = tk.Label(controls, text="", anchor="w")
        self.summaryLabel.pack(side="left")

        side = tk.Frame(self.root)
        self.resultsSide = side
        panel = tk.LabelFrame(side, text="Comparison")
        self.comparisonPanel = panel
        panel.pack(fill="x")
        font = tkfont.nametofont("TkDefaultFont")
        self.comparisonTable = ttk.Treeview(
            panel, columns=[key for key, _, _ in COMPARISON_COLUMNS], show="headings",
            height=1, selectmode="none", style=STATE_STYLE,
        )
        for key, heading, widest in COMPARISON_COLUMNS:
            self.comparisonTable.heading(key, text=heading)
            width = max(font.measure(heading), font.measure(widest)) + 16
            anchor = "w" if key == "algorithm" else "center"
            self.comparisonTable.column(key, width=width, anchor=anchor, stretch=False)
        self.comparisonTable.pack(padx=5, pady=(5, 0))
        self.notRunLabel = tk.Label(panel, text=NOT_RUN_NOTE, anchor="w")
        self.notRunLabel.pack(fill="x", padx=5, pady=(2, 5))

        # The button panel, stacked in Figure 3's order. Export Metrics is at the
        # top, straight under the table it exports.
        buttons = tk.LabelFrame(side)
        self.resultsButtons = buttons
        buttons.pack(fill="x", pady=(10, 0))
        self.exportButton = tk.Button(buttons, text="Export Metrics")
        self.tryAnotherGridButton = tk.Button(buttons, text="Try Another Grid")
        self.backToEditorButton = tk.Button(buttons, text="Back to Editor")
        for button in (self.exportButton, self.tryAnotherGridButton, self.backToEditorButton):
            button.pack(fill="x", padx=5, pady=(5, 0))
        self.backToEditorButton.pack_configure(pady=5)

    def showResults(self, name, results, names):
        """Switch to screen 3. results maps algorithm names to Metrics; names
        gives the row order."""
        self.summaryLabel.config(text=summaryText(name, results[name]))
        self.comparisonTable.delete(*self.comparisonTable.get_children())
        for rowName in names:
            self.comparisonTable.insert("", "end", values=comparisonRow(rowName, results.get(rowName)))
        self.comparisonTable.config(height=len(names))

        self.playbackControls.pack_forget()
        self.metricsPanel.pack_forget()
        self.statePanel.pack_forget()
        self.resultsControls.pack(fill="x", padx=5, pady=5, before=self.canvas)
        self.resultsSide.pack(side="right", anchor="n", padx=(0, 5), before=self.canvas)

    def comparisonRows(self):
        """The text in each row of the comparison table, top to bottom."""
        return [tuple(self.comparisonTable.item(row, "values"))
                for row in self.comparisonTable.get_children()]

    def updateStatePanel(self):
        """Fill the state table from the current step's queue snapshot."""
        self.stateTable.delete(*self.stateTable.get_children())
        if self.currentStep is None:
            self.moreLabel.config(text="")
            return
        step = self.steps[self.currentStep]
        for entry in step.queueSnapshot:
            self.stateTable.insert("", "end", values=stateRow(entry))
        self.moreLabel.config(text=moreText(step))

    def stateRows(self):
        """The text in each row of the state table, top to bottom."""
        return [tuple(self.stateTable.item(row, "values")) for row in self.stateTable.get_children()]

    def getSpeed(self):
        """The speed slider, in milliseconds per step."""
        return int(self.speedScale.get())

    def showPlaybackControls(self):
        """Switch to screen 2."""
        self.editingControls.pack_forget()
        self.playbackControls.pack(fill="x", padx=5, pady=(5, 0), before=self.canvas)
        self.metricsPanel.pack(fill="x", padx=5, pady=5, before=self.canvas)
        self.statePanel.pack(side="right", fill="y", padx=(0, 5), before=self.canvas)

    def showEditingControls(self):
        """Switch back to screen 1 from screen 2 or 3."""
        self.playbackControls.pack_forget()
        self.metricsPanel.pack_forget()
        self.statePanel.pack_forget()
        self.resultsControls.pack_forget()
        self.resultsSide.pack_forget()
        self.editingControls.pack(fill="x", padx=5, pady=5, before=self.canvas)

    def setAlgorithmChoices(self, names):
        """Fill the dropdown, choosing the first if nothing valid is chosen."""
        self.algorithmMenu.config(values=list(names))
        if self.algorithmVar.get() not in names:
            self.algorithmVar.set(names[0])

    def getAlgorithmName(self):
        """The name chosen in the dropdown."""
        return self.algorithmVar.get()

    def updateMetrics(self):
        """The live metrics for the current step."""
        i = self.currentStep
        self.algorithmLabel.config(text=f"Algorithm: {self.algorithmName}")
        self.visitedLabel.config(text=f"Nodes visited: {i + 1}")
        self.frontierLabel.config(text=f"Frontier size: {self.steps[i].queueSize}")
        self.stepLabel.config(text=self.stepText())

    def isLastStep(self):
        """True on the run's last step (always False on screen 1)."""
        return self.currentStep == len(self.steps) - 1

    def setPlaying(self, playing):
        """The Play button reads Pause while the replay is playing."""
        self.playButton.config(text="Pause" if playing else "Play")

    def updatePlayback(self):
        """Update the panels and grey out the step buttons that can't be used.
        View Results only appears on the last step."""
        lastStep = len(self.steps) - 1
        self.updateMetrics()
        self.updateStatePanel()
        self.stepBackButton.config(state="normal" if self.currentStep > 0 else "disabled")
        self.stepForwardButton.config(
            state="normal" if self.currentStep < lastStep else "disabled"
        )
        if self.currentStep == lastStep:
            self.viewResultsButton.pack(side="left", padx=(10, 0), after=self.stopButton)
        else:
            self.viewResultsButton.pack_forget()

    def setGrid(self, grid):
        """Show a new grid (after Resize), redrawing the canvas from scratch."""
        self.grid = grid
        self.canvas.delete("all")
        self.rectangles = {}
        self.labels = {}
        self.steps = []
        self.finalPath = []
        self.currentStep = None
        self.state = None
        self.updateStatePanel()
        self.drawGrid()

    def loadRun(self, steps, finalPath, algorithmName=""):
        """Get ready to replay a run, showing its first step."""
        if not steps:
            raise ValueError("A run needs at least one step")
        self.steps = steps
        self.finalPath = finalPath
        self.algorithmName = algorithmName
        self.showStep(0)

    def showStep(self, i):
        """Jump to step i, redrawing every cell."""
        self.state = displayStateAt(self.grid, self.steps, i, self.finalPath)
        self.currentStep = i
        self.redrawAll()
        self.updatePlayback()

    def stepForward(self):
        """Move on one step, redrawing only the cells it changes. False if
        already on the last step."""
        if self.currentStep is None or self.currentStep == len(self.steps) - 1:
            return False
        self.currentStep += 1
        step = self.steps[self.currentStep]
        applyStep(self.state, step)
        changed = step.newFrontier + [step.currentNode]
        if self.currentStep == len(self.steps) - 1 and self.finalPath:
            for node in self.finalPath:
                self.state[node] = PATH
            changed += self.finalPath
        for node in changed:
            self.updateCell(node)
        self.updatePlayback()
        return True

    def stepBack(self):
        """Go back one step. The state is worked out again from the start, as a
        step can't be undone. False if already on the first step."""
        if self.currentStep is None or self.currentStep == 0:
            return False
        self.showStep(self.currentStep - 1)
        return True

    def clearRun(self):
        """Forget the run, so the grid shows only its cells again."""
        self.steps = []
        self.finalPath = []
        self.currentStep = None
        self.state = None
        self.updateStatePanel()
        self.redrawAll()

    def stepText(self):
        """For example "Step 3 of 40"."""
        return f"Step {self.currentStep + 1} of {len(self.steps)}"

    def redrawAll(self):
        """Recolour every cell."""
        for column in self.grid.nodes:
            for node in column:
                self.updateCell(node)

    def askSaveFilename(self):
        """Ask where to save the CSV. Returns the chosen file name, or an empty
        string if the user cancels."""
        return filedialog.asksaveasfilename(
            parent=self.root, title="Export metrics", defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
        )

    def wrapStatus(self, event=None):
        """Called whenever the status bar changes size: wrap the text at its
        width, less the label's border and padding on each side."""
        label = self.statusLabel
        edges = 2 * sum(int(label.cget(option)) for option in ("borderwidth", "highlightthickness", "padx"))
        width = max(label.winfo_width() - edges, 1)
        if int(label.cget("wraplength")) != width:
            label.config(wraplength=width)

    def setStatus(self, text):
        """Show text in the status bar under the grid."""
        self.statusLabel.config(text=text)

    def setRunEnabled(self, enabled):
        """Grey out Run (disabled) until the controller says it can be pressed."""
        self.runButton.config(state="normal" if enabled else "disabled")

    def drawGrid(self):
        """Draw one rectangle per cell, sized so the grid fills the canvas."""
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
        """Recolour one cell, and add or remove its weight label."""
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
        """Start and end come first, then walls, then the replay state, then the cell type."""
        if node is self.grid.startNode:
            return COLOURS["start"]
        if node is self.grid.endNode:
            return COLOURS["end"]
        if node.cellType == "wall":
            return COLOURS["wall"]
        state = UNTOUCHED if self.state is None else self.state[node]
        if state == PATH:
            return COLOURS["path"]
        if state == VISITED:
            return COLOURS["visited"]
        if state == FRONTIER:
            return COLOURS["frontier"]
        return COLOURS[node.cellType]
