# Development Log

## Contents

- [Iteration 1: the grid, drawing it and editing it](#iteration-1-the-grid-drawing-it-and-editing-it) (Monday 21 December 2026)
  - [1.1 What was built](#11-what-was-built)
  - [1.2 How the main parts work](#12-how-the-main-parts-work)
  - [1.3 Design decisions](#13-design-decisions)
  - [1.4 Mistakes found and fixed](#14-mistakes-found-and-fixed)
  - [1.5 Other problems](#15-other-problems)
  - [1.6 Testing](#16-testing)
  - [1.7 Evidence](#17-evidence)
  - [1.8 Carried forward](#18-carried-forward)
- [Iteration 2: BFS and the replay screen](#iteration-2-bfs-and-the-replay-screen) (Tuesday 22 December 2026)
  - [2.1 What was built](#21-what-was-built)
  - [2.2 How the main parts work](#22-how-the-main-parts-work)
  - [2.3 Design decisions](#23-design-decisions)
  - [2.4 Problems found and fixed](#24-problems-found-and-fixed)
  - [2.5 Testing](#25-testing)
  - [2.6 Evidence](#26-evidence)
  - [2.7 Carried forward](#27-carried-forward)
- [Iteration 3: Dijkstra's algorithm (in progress)](#iteration-3-dijkstras-algorithm-in-progress) (from Wednesday 23 December 2026)
  - [3.1 What was built](#31-what-was-built)
  - [3.2 How the main parts work](#32-how-the-main-parts-work)
  - [3.3 Problems found and fixed](#33-problems-found-and-fixed)
  - [3.4 Testing](#34-testing)
  - [3.5 Wrap-up tests](#35-wrap-up-tests)
  - [3.6 Evidence](#36-evidence)
  - [3.7 Still to do](#37-still-to-do)
- [Iteration 4: A* (in progress)](#iteration-4-a-in-progress) (from Thursday 24 December 2026)
  - [4.1 What was built](#41-what-was-built)
  - [4.2 How the main parts work](#42-how-the-main-parts-work)
  - [4.3 Design change: AStar inherits from Dijkstra's](#43-design-change-astar-inherits-from-dijkstras)
  - [4.4 Problems found and fixed](#44-problems-found-and-fixed)
  - [4.5 Testing](#45-testing)
  - [4.6 Wrap-up tests](#46-wrap-up-tests)
  - [4.7 Evidence](#47-evidence)
  - [4.8 Still to do](#48-still-to-do)
- [Iteration 5: metrics (in progress)](#iteration-5-metrics-in-progress) (from Sunday 27 December 2026)
  - [5.1 What was built](#51-what-was-built)
  - [5.2 How the main parts work](#52-how-the-main-parts-work)
  - [5.3 Problems found and fixed](#53-problems-found-and-fixed)
  - [5.4 Testing](#54-testing)
  - [5.5 Evidence](#55-evidence)
  - [5.6 Still to do](#56-still-to-do)

---

## Iteration 1: the grid, drawing it and editing it

**Date:** Monday 21 December 2026
**Aim:** Build the data model (`Node` and `Grid`), draw the grid in a Tkinter window, and let the user edit it by clicking: walls, weights, start and end, Clear and Resize. No algorithms yet.
**Success criteria covered:** SC1 and SC11 (placing start and end), SC2 (editing the grid with validation).

### 1.1 What was built

| # | Part | Files | Commit |
|---|---|---|---|
| 0 | Project structure (empty files) | all | 86faf87 |
| 1 | `Node` class and tests | `node.py`, `tests/test_node.py` | b4e6ef2 |
| 1 | `Grid` constructor and tests | `grid.py`, `tests/test_grid.py` | bbd5d4f |
| 1 | `Grid` methods: `isValidPosition`, `getNeighbours`, `setObstacle`, `setWeight`, `setStart`, `setEnd`, `clear` | `grid.py`, `tests/test_grid.py` | a5901d3, f3803b5 |
| 2 | Window and drawing the grid on a canvas, colours from table 9.2 | `main.py`, `visualiser.py` | 2150c88 |
| 2 | `updateCell`: recolour one cell without redrawing the rest | `visualiser.py`, `tests/test_visualiser.py` | 9a246c1 |
| 3 | Click handling using decision table 9.1 | `controller.py`, `tests/test_controller.py`, `tests/conftest.py` | 061e7a7 |
| 4 | Mode buttons, Clear Grid, width/height Resize, status line | `controller.py`, `visualiser.py`, `tests/test_controls.py` | 73afe68 |
| 5 | Test plan screenshots (T1, T2, T3, T19) | `screenshots/iteration 1/` | e1f753e, f43b638 |

### 1.2 How the main parts work

- **Node (data dictionary 8.1).**
  - Each node stores `x`, `y`, `cellType` and `weight`.
  - `setCellType()` is the only way to change the type. It checks the value first and raises a `ValueError` for anything other than "empty", "wall" or "weighted". It then sets the weight from a `CELL_COSTS` table, so type and weight can never get out of step.
  - `WEIGHTED_COST = 5` is a named constant, so the number 5 is typed only once.
- **Grid.**
  - The constructor rejects a width or height outside 5–100.
  - It builds `nodes[x][y]` with a nested loop, outer loop over `x`, so every node is a separate object.
  - `isValidPosition` checks `0 <= x < width` and `0 <= y < height`.
  - `getNeighbours` returns the cells up, right, down and left: no diagonals, nothing off the grid, and no walls. Weighted cells are still neighbours.
  - The setters reject positions off the grid.
- **Visualiser.**
  - Draws one rectangle per cell on a 600 × 600 canvas, and keeps a dictionary from `(x, y)` to the rectangle so a single cell can be recoloured with `updateCell`.
  - `getColour` checks the start and end first, because they are not cell types, then uses `cellType`.
  - Weighted cells get a centred "5" label, which is removed when the cell stops being weighted.
- **Controller (decision table 9.1).** `handleGridClick` turns the click's pixel position into a cell, then checks the rules in order as `if` / `elif` / `elif` / `else`:
  1. **Rule 1:** on a visualisation screen, the click is rejected with a message. This can't happen until Iteration 2.
  2. **Rule 2:** outside the grid, the click is ignored.
  3. **Rule 3:** on the start or end, the click is rejected in every mode.
  4. **Rule 4:** otherwise, the current mode is applied, and every changed cell is recoloured, including the cell a moved start or end left behind.
  - **A5** (clear stored comparison results) is left as a comment for Iteration 5.
- **Controls.**
  - **Mode buttons:** four (Wall, Weight, Set Start, Set End), sharing one variable so exactly one is selected.
  - **Clear Grid:** empties every cell and removes the start and end.
  - **Resize:** reads the width and height boxes. Non-numbers and sizes outside 5–100 are rejected with a message, and the grid is left as it was.
  - **Status line:** messages appear here under the grid. It normally reads "Place start & end, then press Run".

### 1.3 Design decisions

| Decision | Reason |
|---|---|
| Walls have weight 1, not a huge number | Walls are skipped by `getNeighbours`, never "expensive", so a fully blocked grid can never give a path through a wall |
| Start and end can't be walls, weighted or the same cell; placing the start or end on a wall or weight clears it | Keeps the grid valid for the algorithms |
| `clear()` removes the start and end as well as walls and weights | "Clear Grid" should give a completely empty grid |
| Off-grid positions raise a `ValueError` in the `Grid` setters; the controller checks `isValidPosition` first (Rule 2) | Bad positions are caught in one place, the same way `Node` rejects bad types |
| `getNode(x, y)` helper added | All four setters check positions the same way |
| Wall mode turns a weighted cell into a wall; Weight mode turns a wall into a weighted cell | Table 9.1 says "toggle" but not what happens to the other type; replacing it felt more natural than ignoring the click |
| Messages go in a status line under the grid, not pop-up boxes | A pop-up has to be closed every time; the status line can also show the prompt |
| Resize starts a new, empty grid | The old walls and start/end may not fit in the new size |
| The canvas stays 600 × 600 whatever the grid size | Keeps the window a fixed size; on non-square grids the cells are rectangles |

### 1.4 Mistakes found and fixed

These mistakes were in the code at some point while each part was being written. Each one was found by a failing test or by checking the code against the design, and fixed before that part was committed.

| # | Part | Mistake | Found by |
|---|---|---|---|
| 1 | Node | `x` and `y` taken as `row, col` | Code review |
| 2 | Node | Attribute named `cell_type` | Code review against data dictionary 8.1 |
| 3 | Node | Type stored before it was checked | New test: node unchanged after an invalid type |
| 4 | Node | Weights typed in; walls 9999; no "empty" branch | New tests: weighted → empty; walls |
| 5 | Node tests | Only values that work were tested | Comparing the tests with the spec |
| 6 | Grid | Columns built with list multiplication | "One wall changes one cell" test |
| 7 | Grid | Width check used `and` | Tests for 4 and 101 |
| 8 | Grid | Height check used `<=` / `>=` | Tests for 5 and 100 |
| 9 | `isValidPosition` | Off-by-one at the upper limit | 3 position tests |
| 10 | `getNeighbours` | No bounds check | 5 neighbour tests |
| 11 | Visualiser | Wrong second corner for rectangles | Whole window showed white |
| 12 | Visualiser | Start and end drawn white | Start and end cells showed white |
| 13 | Visualiser | Rectangles stored under `(y, x)` | Code review |
| 14 | Controller | `x` and `y` swapped for clicks | 8 controller tests |
| 15 | Controller | Weight mode didn't toggle | Weight toggle test (T2) |
| 16 | Controller | Old start cell not recoloured | Move-start test (T3) |

**1. Node coordinates (`node.py`).** A row is really the y position, so every node was mirrored diagonally.
```python
# Before
def __init__(self, row, col):
    self.x = row
    self.y = col

# After
def __init__(self, x, y):
    self.x = x
    self.y = y
```

**2–4. Node attribute name, checking and weights (`node.py`).** The type was stored before it was checked, so `"lava"` stayed in the node even though a `ValueError` was raised. The `if`/`elif` chain typed 5 directly, gave walls 9999 (making them "expensive" instead of impassable), and had no branch for "empty", so switching weighted back to empty kept weight 5. The attribute name also didn't match the data dictionary.
```python
# Before
self.cell_type = "empty"
...
def setCellType(self, cellType):
    self.cell_type = cellType
    if cellType not in VALID_TYPES:
        raise ValueError(f"Invalid cell type {cellType!r}")
    if cellType == "weighted":
        self.weight = 5
    elif cellType == "wall":
        self.weight = 9999

# After
CELL_COSTS = {
    "empty": EMPTY_COST,
    "wall": EMPTY_COST,
    "weighted": WEIGHTED_COST,
}
...
self.cellType = "empty"
...
def setCellType(self, cellType):
    if cellType not in CELL_COSTS:
        raise ValueError(...)
    self.cellType = cellType
    self.weight = CELL_COSTS[cellType]
```
Every type now gets its weight from one table, and the same table is used for the validity check, so the valid types and their weights can't disagree. Walls keep weight 1 because `getNeighbours` skips them.

**5. Node tests (`tests/test_node.py`).** Three tests were added: weighted → empty resets the weight to 1; a cell can be set to "wall"; and `"lava"`, `""`, `"Wall"`, `None` and `5` each raise a `ValueError` and leave the node unchanged.

**6. Grid columns (`grid.py`).** `[[None] * height] * width` puts the *same* column list into the outer list `width` times, so setting a wall at (2, 3) turned the whole of row 3 into walls.
```python
# Before
self.nodes = [[None] * height] * width
for x in range(width):
    for y in range(height):
        self.nodes[x][y] = Node(x, y)

# After
self.nodes = []
for x in range(width):
    column = []
    for y in range(height):
        column.append(Node(x, y))
    self.nodes.append(column)
```

**7–8. Grid size checks (`grid.py`).** With `and`, a width can never be below 5 *and* above 100, so 4 and 101 were accepted. With `<=` / `>=`, the limits 5 and 100 themselves were rejected.
```python
# Before
if width < MIN_SIZE and width > MAX_SIZE:
if height <= MIN_SIZE or height >= MAX_SIZE:

# After
if width < MIN_SIZE or width > MAX_SIZE:
if height < MIN_SIZE or height > MAX_SIZE:
```

**9. `isValidPosition` (`grid.py`).** A grid 10 wide has columns 0 to 9, so `x == width` is already off the edge. On a 10 × 8 grid, (10, 0), (0, 8) and (10, 8) were counted as valid.
```python
# Before
return 0 <= x <= self.width and 0 <= y <= self.height

# After
return 0 <= x < self.width and 0 <= y < self.height
```

**10. `getNeighbours` (`grid.py`).** With no bounds check, the right and bottom edges crashed with `IndexError`, and the left and top edges silently wrapped round (`nodes[-1]` is the last column), so (0, 0) had (9, 0) as a neighbour.
```python
# Before
neighbour = self.nodes[x][y]

# After
if not self.isValidPosition(x, y):
    continue
neighbour = self.nodes[x][y]
```

**11–13. Drawing (`visualiser.py`).** `create_rectangle` takes two corners, not a corner and a size, so every rectangle stretched back to (30, 30) and the last white cell covered almost everything. Start and end are stored as `grid.startNode` / `grid.endNode`, not as cell types, so they were drawn white. The dictionary key was in the opposite order to `nodes[x][y]`.
```python
# Before
rectangleId = self.canvas.create_rectangle(
    x1, y1, cellWidth, cellHeight,
    fill=COLOURS[node.cellType],
    outline="grey",
)
self.rectangles[(y, x)] = rectangleId

# After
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
```

**14. Clicked cell (`controller.py`).** `event.x` is how far across the mouse is, so it gives the column `x`. Swapped, every click landed on the mirrored cell, and on a 10 × 8 grid some clicks did nothing.
```python
# Before
x = int(event.y // self.visualiser.cellHeight)
y = int(event.x // self.visualiser.cellWidth)

# After
x = int(event.x // self.visualiser.cellWidth)
y = int(event.y // self.visualiser.cellHeight)
```

**15–16. Weight toggle and moving the start (`controller.py`).** Weight mode always made the cell weighted, so a second click didn't remove it (T2). When the start moved, only the new cell was recoloured, so two green cells were left on screen (T3). The old start has to be saved *before* `setStart`, because afterwards `startNode` already points at the new cell. The End branch does the same.
```python
# Before
elif self.mode == "weight":
    self.grid.setWeight(node.x, node.y)

elif self.mode == "start":
    self.grid.setStart(node.x, node.y)

# After
elif self.mode == "weight":
    if node.cellType == "weighted":
        node.setCellType("empty")
    else:
        self.grid.setWeight(node.x, node.y)

elif self.mode == "start":
    if self.grid.startNode is not None:
        changed.append(self.grid.startNode)
    self.grid.setStart(node.x, node.y)
```

**Note:** the swapped x and y (14) hid mistakes 15 and 16, because most clicks went to the wrong cell anyway. Clicking cells where `x == y`, where swapping makes no difference, showed them up.

### 1.5 Other problems

| Problem | Change |
|---|---|
| Git line-ending warnings (LF/CRLF) | Added `.gitattributes` (`* text=auto`); all files kept with Windows (CRLF) line endings |
| pytest deprecation warning from the `anyio` plugin | Upgraded `anyio` (no code change) |
| GUI tests sometimes skipped: a new Tk window per test occasionally failed with `TclError` | One hidden window shared by all tests, cleared after each one (below) |
| Mode button test always failed: `button.cget("variable")` returns a Tk object, not a string | Test compares both as names: `str(button.cget("variable")) == str(visualiser.modeVar)` |
| Rule 3 test checked colours without redrawing the cells | Test calls `visualiser.updateCell(...)` on the start and end before checking |

The shared test window (`tests/conftest.py`). `window` is created once for the whole run; `root` gives each test that same window and destroys its widgets afterwards:
```python
@pytest.fixture(scope="session")
def window():
    window = tk.Tk()
    window.withdraw()
    yield window
    window.destroy()

@pytest.fixture
def root(window):
    yield window
    for child in window.winfo_children():
        child.destroy()
```

### 1.6 Testing

**Automated tests: 142, all passing** by the end of the day (`py -m pytest`).

| File | Tests | Covers |
|---|---|---|
| `test_node.py` | 9 | Default values, weights for each type, invalid types rejected and node unchanged |
| `test_grid.py` | 59 | Size limits (0, 4, 5, 100, 101, 500), one wall changes one cell, valid positions, neighbours (middle, corners, edges, walls, weights), setters, start/end rules, `clear()` |
| `test_visualiser.py` | 7 | `updateCell` changes only one rectangle, start/end colours, weight label placed, kept once, removed |
| `test_controller.py` | 37 | Pixel → cell on both sides of a cell boundary, decision table 9.1 rules 1–4 in every mode, moving start/end recolours the old cell |
| `test_controls.py` | 30 | Mode buttons, Clear Grid, Resize at 5 and 100, rejected at 0, 4, 101, 500 and non-numbers, status messages |

**Test plan results.** All run in the real window using real mouse clicks and button presses.

| No. | Test description / purpose | Test data (input) | Expected outcome | SC | Actual outcome | Pass / Fail |
|---|---|---|---|---|---|---|
| T1 | Place a wall on an empty cell | Wall mode, click empty cell (5, 5) | Cell turns into a wall and can't be walked through | SC2 | Cell turned dark grey (`#404040`), `cellType` changed from "empty" to "wall", and no other cell changed. The cell next to it no longer lists (5, 5) as a neighbour. "Can't be walked through" needed BFS, so it was rechecked in Iteration 2 (passed). | Pass (rechecked in Iteration 2) |
| T2 | Place and remove a weighted cell | Weight mode, click (8, 8), then click it again | Tan with a "5" label, then back to empty | SC2 | First click: tan (`#B8956A`) with "5", `cellType` "weighted", weight 5. Second click: white, no label, `cellType` "empty", weight 1. | Pass |
| T3 | Place start and end nodes | Set Start, click (3, 3); Set End, click (16, 16) | Start green, end red | SC1, SC11 | (3, 3) green (`#2EAD4B`), (16, 16) red (`#E53935`) | Pass |
| T3 (extra) | Move the start | Set Start, click (6, 12) | New cell green, old cell back to white | SC1 | (6, 12) green, (3, 3) back to white; only one green cell on screen | Pass |
| T19 | Invalid grid size | Width 0, Resize | Rejected (valid range 5–100) | SC2 | Rejected: "Width must be between 5 and 100"; 20 × 20 grid unchanged; no crash | Pass |
| T19 | Invalid grid size | Width 500, Resize | Rejected | SC2 | Rejected with the same message; grid unchanged | Pass |
| T19a | Boundary: just below | Width 4 | Rejected | SC2 | Rejected with the same message; grid unchanged | Pass |
| T19b | Boundary: lowest valid | Width 5 | Accepted | SC2 | Grid redrawn as 5 × 20 (100 cells) | Pass |
| T19c | Boundary: highest valid | Width 100 | Accepted | SC2 | Grid redrawn as 100 × 20 (2,000 cells) | Pass |
| T19d | Boundary: just above | Width 101 | Rejected | SC2 | Rejected: "Width must be between 5 and 100"; grid unchanged | Pass |

**Notes:**
- **T19 tested width only, as the plan says.** The same limits for height, and non-number input like "abc", are covered by the automated tests in `tests/test_controls.py`.
- **At 100 columns each cell is only 6 pixels wide** (T19c), because the canvas stays 600 × 600. It works, but it is hard to click: a point for the evaluation.

### 1.7 Evidence

All screenshots are in `screenshots/iteration 1/`.

**T1: place a wall.** Before and after clicking (5, 5) in Wall mode.

| Before | After |
|---|---|
| <img src="screenshots/iteration%201/T1_before.png" width="300"> | <img src="screenshots/iteration%201/T1_after.png" width="300"> |

**T2: place and remove a weight.** Before, after the first click and after the second click on (8, 8).

| Before | First click | Second click |
|---|---|---|
| <img src="screenshots/iteration%201/T2_before.png" width="220"> | <img src="screenshots/iteration%201/T2_after_first_click.png" width="220"> | <img src="screenshots/iteration%201/T2_after_second_click.png" width="220"> |

**T3: start and end, then moving the start.**

| Start and end placed | Start moved to (6, 12) |
|---|---|
| <img src="screenshots/iteration%201/T3_start_and_end.png" width="300"> | <img src="screenshots/iteration%201/T3_start_moved.png" width="300"> |

**T19: grid size.** Width 0 rejected, and width 100 accepted (the largest grid).

| Width 0 (rejected) | Width 100 (accepted) |
|---|---|
| <img src="screenshots/iteration%201/T19_width_0.png" width="300"> | <img src="screenshots/iteration%201/T19c_width_100.png" width="300"> |

The other T19 screenshots: [width 500](screenshots/iteration%201/T19_width_500.png), [width 4](screenshots/iteration%201/T19a_width_4.png), [width 5](screenshots/iteration%201/T19b_width_5.png), [width 101](screenshots/iteration%201/T19d_width_101.png).

### 1.8 Carried forward

- Recheck T1 ("can't be walked through") once BFS exists. **Done in Iteration 2: passed.**
- Rule 1 of decision table 9.1 can't happen yet, because there is only one screen. **Done in Iteration 2: T16 passed.**

---

## Iteration 2: BFS and the replay screen

**Date:** Tuesday 22 December 2026
**Aim:** Add the first pathfinding algorithm (Breadth-First Search) and a second screen that replays its search one step at a time, with Play/Pause, Step Forward/Back, a speed slider, Stop, a live metrics panel, a status line and a colour legend.
**Success criteria covered:** SC2 (editing is blocked during a visualisation), SC6 (playback controls), SC9 (live metrics).

### 2.1 What was built

| # | Part | Files | Commit |
|---|---|---|---|
| 2 | `Step` record and `Algorithm` base class | `algorithms.py` | 29c256e |
| 3 | BFS, following the pseudocode, using `deque` for the queue | `algorithms.py` | df73fa3 |
| 4 | BFS tested before touching the GUI: 5×5 paper trace, T4, T9, path validity | `tests/test_bfs.py`, `tests/test_algorithms.py` | 773f69a |
| 5 | Replay logic: `displayStateAt`, Step Forward, Step Back | `visualiser.py`, `tests/test_replay.py` | dba9e75 |
| 6 | Run button: runs BFS, switches to screen 2 | `controller.py`, `visualiser.py` | 25ff7c7 |
| 6 | Play / Pause using `root.after` and `after_cancel` | `controller.py` | 00f9436 |
| 6 | Step Forward / Step Back buttons | `controller.py` | 4c04deb |
| 6 | Speed slider (50–2000 ms) and Stop | `controller.py`, `visualiser.py` | 6d2c6cc |
| 6 | Live metrics panel and status line | `controller.py`, `visualiser.py` | e7e9947 |
| 6 | Colour legend | `visualiser.py`, `tests/test_legend.py` | ed9e6d8 |
| 7 | Rule 1 message fix (found during T16) | `controller.py`, `tests/test_screen2.py` | 7487d63 |
| 7 | Wrap-up test screenshots and this log | `screenshots/iteration 2/`, `development_log.md` | 11c5e77 |

### 2.2 How the main parts work

- **Step record (8.6).** Each `Step` stores only what changed: the step number, the node expanded, the nodes added to the frontier, a snapshot of up to 20 queue entries, and the queue size. A 100×100 grid can produce 10,000 steps, so storing a full copy of the grid at every step would waste memory.
- **BFS.** A `deque` queue, a `visited` set and a `parent` dictionary. It records one `Step` per node expanded, stops when the end node is expanded, and rebuilds the path by following `parent` back from the end. BFS ignores weights and counts cells only.
- **Replay (4.2).** `displayStateAt(grid, steps, i, path)` works out each node's state at step `i` ("untouched", "frontier", "visited" or "path"). Colours then come from decision table 9.2, which checks start/end first so the start stays green even though it is "visited".
  - **Step Forward** applies one more step and recolours only the cells that changed.
  - **Step Back** rebuilds from step 0 and redraws once.
- **Play / Pause.** Play schedules the next step with `root.after(speed, playTick)` and saves the ID. Pause cancels it with `after_cancel`. If a timer is already running, Play does nothing, which stops a second press from starting a second timer and doubling the speed.
- **Speed slider.** It is read every time the timer fires, so moving it takes effect from the next step without restarting.
- **Stop.** Cancels the timer, throws away the steps, and goes back to the editor. Rule 1 of decision table 9.1 now switches on and off with the screen.
- **Live metrics panel (SC9).** Algorithm name; nodes visited so far (`i + 1`); frontier size (`steps[i].queueSize`); "Step (i + 1) of len(steps)".
- **Status line (SC6).** "Running…" while playing. "Paused" after Run, Pause, Step Forward or Step Back. "Finished" on the last step, or "Finished – no path found" when there is no path (T9).
- **Legend.** Seven swatches (Start, End, Wall, Weighted (5), Frontier, Visited, Path), taken from the same colour table as the grid so they cannot disagree.

### 2.3 Design decisions

| Decision | Reason |
|---|---|
| BFS pseudocode gained the line `parent ← empty dictionary` before `parent[start] ← null` | Found while doing the 5×5 paper trace; the code already did this |
| `displayStateAt` takes `grid` as an extra parameter | "Every node set to untouched" needs a list of every node, and only the grid has one; the steps only mention nodes the search reached |
| `currentScreen` stays a number (`VISUALISATION_SCREEN = 2`) | Decision table 9.1 refers to screens 2 and 3 by number |
| Editing controls are hidden on screen 2 and replaced by the playback controls | Clear, Resize and the mode buttons should not work during a visualisation, so the same row is swapped rather than disabled |
| Run with no start or end stays on screen 1 and shows a message | Nothing to search |
| Step Forward and Step Back pause playback first | Otherwise the timer and the button would both move the step at the same time |
| Play on the last step starts again from step 1 | More useful than doing nothing |
| On a one-step run (walled-in start), Play does nothing | There is nothing to play, so no timer is started |
| The status after Run is "Paused" | The replay is waiting on step 1; this is the closest of the three states |
| Step label and metrics labels have fixed widths | Otherwise the buttons and labels shift sideways as the numbers grow |
| The legend shows on both screens and has no "empty" entry | Start, End, Wall and Weighted already appear while editing, and the window then does not change size when Run is pressed |

### 2.4 Problems found and fixed

| # | Problem | What happened | Change | Result |
|---|---|---|---|---|
| 1 | Pressing Play twice | With the timer check taken out: two timer IDs, and 18 steps in 200 ms at 20 ms per step, where one timer can manage at most 10 | `play()` returns straight away if a timer is already waiting | One timer only; the double-timer tests pass |
| 2 | Rule 1 message wiped while playing (T16) | The T16 screenshot showed "Running…": the message was overwritten within 200 ms | `self.updateStatus()` only runs on the last tick | Message still showing 1 s (5 steps) after the click; T16 passes; 2 tests added |
| 3 | Stop button moved sideways | "Step 1 of 9" was 61 px wide and "Step 10000 of 10000" 85 px, pushing Stop along | Step label given a fixed width | Same width for every step number |
| 3 | The test for problem 3 | Passed even without the fix: the hidden test window never gives widgets real positions | Test compares the label's own width instead | Fails without the fix, passes with it |
| 4 | Text encoding | `controller.py` saved as cp1252, so the "…" and "–" broke and Python couldn't load the file | Same code, saved as UTF-8 | All tests pass |
| 5 | Misleading screenshot | Screenshot script jumped to the last step in code, skipping the status update, so it showed "Paused" | Retaken by pressing Step Forward to the end (no app code changed) | Screenshot shows "Finished" |

**1. Pressing Play twice (`controller.py`).** The ID returned by `root.after` is kept in `self.afterId`, which is `None` when nothing is scheduled. The test was run against a copy without the first two lines of `play()`, and failed as described above.
```python
# Without the check (the copy the test was run against)
def play(self):
    ...
    self.afterId = visualiser.root.after(visualiser.getSpeed(), self.playTick)

# With the check
def isPlaying(self):
    return self.afterId is not None

def play(self):
    if self.isPlaying():
        return
    ...
    self.afterId = visualiser.root.after(visualiser.getSpeed(), self.playTick)
```
`playTick` sets `self.afterId = None` as soon as it runs (that timer has fired) and then saves the next ID; `pause()` calls `after_cancel(self.afterId)` and sets it back to `None`.

**2. Rule 1 message wiped while playing (`controller.py`).** `updateStatus()` ran at the end of every tick and rewrote "Running…". It now only runs on the last step, when the status really changes to "Finished". "Running…" is still shown because `play()` sets it once.
```python
# Before: the last line ran on every tick
if visualiser.currentStep < len(visualiser.steps) - 1:
    self.afterId = visualiser.root.after(visualiser.getSpeed(), self.playTick)
else:
    visualiser.setPlaying(False)
self.updateStatus()

# After: only on the last step
if visualiser.currentStep < len(visualiser.steps) - 1:
    self.afterId = visualiser.root.after(visualiser.getSpeed(), self.playTick)
else:
    visualiser.setPlaying(False)
    self.updateStatus()
```

**3. Stop button moving (`visualiser.py`, `tests/test_screen2.py`).** 19 characters fits "Step 10000 of 10000", the most a 100×100 grid can produce. The label later moved into the metrics panel, and the other metrics labels were given fixed widths the same way.
```python
# Before
self.stepLabel = tk.Label(controls, text="")

# After
self.stepLabel = tk.Label(controls, text="", width=19, anchor="w")
```
The test was changed from the button's position to the label's requested width:
```python
# Before: passed even without the fix
before = visualiser.stopButton.winfo_x()
...
assert visualiser.stopButton.winfo_x() == before

# After: fails without the fix (61 px against 85 px)
for text in ["Step 1 of 9", "Step 150 of 375", "Step 10000 of 10000"]:
    label.config(text=text)
    widths.append(label.winfo_reqwidth())
assert widths[0] == widths[1] == widths[2]
```

### 2.5 Testing

**Automated tests: 349, all passing** (`py -m pytest`).

| File | Tests | Covers |
|---|---|---|
| `test_algorithms.py` | 95 | Step and Algorithm classes; the 5×5 paper trace step by step; T4; T9; path validity on 6 hand-made and 50 random grids |
| `test_bfs.py` | 21 | Shortest paths, walls, weights ignored, no path, step order, snapshot limit, 100×100 grid under 2 s |
| `test_replay.py` | 19 | `displayStateAt`, table 9.2 colours, Step Forward equal to a full rebuild at every step, Step Back |
| `test_screen2.py` | 61 | Run, Play / Pause, the double-timer bug, Step buttons, speed slider, Stop, metrics, status line, Rule 1 |
| `test_legend.py` | 11 | Legend entries, colours, position, matches what is drawn |
| Iteration 1 files | 142 | Node, Grid, Visualiser, Controller, Controls (still passing) |

**5×5 paper trace.** BFS produced exactly the same 10 steps as the hand trace: the same node expanded, the same nodes joining the queue in the same order, the same queue afterwards and the same queue size. It also gave the same path, (0,0) → (0,1) → (0,2) → (1,2) → (2,2). The end joined the queue at step 7 but was not expanded until step 10, as noted on the trace.

**Test plan results.** All run in the real window, using real mouse clicks on the canvas and the actual buttons.

| No. | Test description / purpose | Test data (input) | Expected outcome | SC | Actual outcome | Pass / Fail |
|---|---|---|---|---|---|---|
| T1 (recheck) | Wall can't be walked through | 20×20; start (2,10), end (17,10); wall clicked in column 9 from row 3 to 17; Run, step to the end | BFS path goes around the wall | SC2 | Path of 32 cells goes over the top of the wall (crosses column 9 at row 2) and never enters a wall cell. A straight line would be 16 cells. | Pass |
| T4 | Shortest path on an open grid | Open 10×10, start (0,0), end (9,9) | Path of 19 nodes | – | Path of 19 nodes; status "Finished" | Pass |
| T9 | Walled-in start | Start (5,10) with walls on all four sides; end (15,10) | Empty path, a "no path found" message, no crash or hang | – | Status "Finished – no path found", "Step 1 of 1", empty path; Play does nothing; no crash or hang | Pass |
| T12 | Pause and resume mid-run | Run, Play at 100 ms, Pause after about 10 steps, wait, Play | Freezes exactly where paused, then continues from the same step | SC6 | Paused on Step 11. After 1.5 s it was still Step 11, with all 400 cell colours and the metrics unchanged, status "Paused". Play went on to Steps 12 then 13, status "Running…". | Pass |
| T13 | Step forward | Step Forward clicked 15 times instead of Play | One node expanded and coloured per click; panel and metrics update each time | SC6 | Every click moved exactly one step and turned exactly one new node blue (the node recorded for that step). Nodes visited, frontier size and step number updated every click; ended at "Nodes visited: 16, Step 16 of 257". | Pass |
| T14 | Step back | Step Forward 10 times, then Step Back 3 times | Grid, panel and metrics exactly match step 7 from the way forward | SC6 | Ended on step index 7 ("Step 8 of 257"). All 400 cell colours, the metrics and the status were identical to step 7 on the way forward, and the two screenshots match pixel for pixel. | Pass |
| T15 | Change speed mid-run | Play at 500 ms, then move the slider to 50 ms while it plays | Speed changes immediately without restarting | SC6 | 2.0 steps/s at 500 ms, then 20.0 steps/s after the change. The step number kept rising (Step 1 → 5 → 53), so the run did not restart. | Pass |
| T16 | Edit grid while a visualisation is open | Click cell (14,4) while playing, then while paused | Click rejected; message says to stop the visualisation first (table 9.1, Rule 1) | SC2 | Both times the cell stayed empty and the status showed "Stop the visualisation to edit the grid". While playing, the message was still showing 1 s (5 steps) later and playback carried on. The first run of this test found the message being wiped by the next tick (problem 2); it passed after the fix. | Pass |

**Notes:**
- **T14 numbering.** "Step 7" in the test is step index 7. The app labels steps from 1, so the label reads "Step 8 of 257". Ten presses forward from Step 1 reach Step 11, and three back reach Step 8. The screenshot on the way forward was taken at the same point (after 7 presses).
- **T13 and T14 "internal state panel".** That panel (the queue snapshot) is not built yet, so these tests checked the grid colours, the metrics panel and the status line. They should be rerun once the panel exists.
- **T15 slider.** The slider was moved by setting its value, which is what dragging does. The step rate was measured over 2 seconds before and after the change.

### 2.6 Evidence

All screenshots are in `screenshots/iteration 2/`.

**T1 recheck: BFS goes around the wall.**

| Wall placed | Path at the last step |
|---|---|
| <img src="screenshots/iteration%202/T1_recheck_wall_placed.png" width="300"> | <img src="screenshots/iteration%202/T1_recheck_path_around_wall.png" width="300"> |

**T4 and T9: open grid, and walled-in start.**

| T4: open 10×10, 19-node path | T9: "Finished – no path found" |
|---|---|
| <img src="screenshots/iteration%202/T4_open_10x10_path.png" width="300"> | <img src="screenshots/iteration%202/T9_walled_in_start.png" width="300"> |

**T12: pause and resume.**

| Paused on Step 11 | After Play again |
|---|---|
| <img src="screenshots/iteration%202/T12_paused.png" width="300"> | <img src="screenshots/iteration%202/T12_resumed.png" width="300"> |

**T13: Step Forward.**

| After 5 clicks | After 15 clicks |
|---|---|
| <img src="screenshots/iteration%202/T13_after_5_clicks.png" width="300"> | <img src="screenshots/iteration%202/T13_after_15_clicks.png" width="300"> |

**T14: Step Back.** The two step 7 screenshots match pixel for pixel.

| Step 7 on the way forward | After 10 forward | Step 7 after 3 Step Backs |
|---|---|---|
| <img src="screenshots/iteration%202/T14_step7_on_the_way_forward.png" width="220"> | <img src="screenshots/iteration%202/T14_after_10_forward.png" width="220"> | <img src="screenshots/iteration%202/T14_step7_after_3_step_backs.png" width="220"> |

**T15: speed changed mid-run.**

| At 500 ms per step | After moving the slider to 50 ms |
|---|---|
| <img src="screenshots/iteration%202/T15_slow_500ms.png" width="300"> | <img src="screenshots/iteration%202/T15_fast_50ms.png" width="300"> |

**T16: clicking the grid during a visualisation.**

| While playing (1 s after the click) | While paused |
|---|---|
| <img src="screenshots/iteration%202/T16_click_while_playing.png" width="300"> | <img src="screenshots/iteration%202/T16_click_while_paused.png" width="300"> |

**How screen 2 developed.** The same view (step 41 of a run) saved at each stage:

| 1. Run button | 2. Play, slider, Stop | 3. Metrics and status | 4. Legend |
|---|---|---|---|
| <img src="screenshots/iteration%202/run_after_40_steps_stage1_run_button.png" width="170"> | <img src="screenshots/iteration%202/run_after_40_steps_stage2_play_slider_stop.png" width="170"> | <img src="screenshots/iteration%202/run_after_40_steps_stage3_metrics_status.png" width="170"> | <img src="screenshots/iteration%202/run_after_40_steps_stage4_legend.png" width="170"> |

The other stage screenshots (last step, after Stop, T9 and the editing screen) are in the same folder, with the same `_stage…` endings. The editing screen did not change until the legend, so its first three stages share one screenshot (`_stages1to3`).

### 2.7 Carried forward

- **Internal state panel** (queue snapshot). It is needed to fully check T13 and T14.
- **T14 wording.** Consider changing "step 7" to "Step 8" (as shown on screen), or to "forward 9 times, back 3 times", so the label matches the test.
- **A blocked click's message** stays until the next button press or the end of the run. If it should clear after a few seconds instead, that would be a small change.

---

## Iteration 3: Dijkstra's algorithm (in progress)

**Started:** Wednesday 23 December 2026
**Aim:** Add Dijkstra's algorithm, which takes cell weights into account, starting with the priority queue it needs.

### 3.1 What was built

| # | Part | Files | Commit |
|---|---|---|---|
| 2 | `PriorityQueue` class | `algorithms.py`, `tests/test_priority_queue.py` | decc866 |
| 3 | Dijkstra's algorithm, plus `size()` and `firstEntries()` on `PriorityQueue` for the `Step` record | `algorithms.py`, `tests/test_dijkstra.py` | 597cdc2 |
| 4 | Queue snapshot for Dijkstra's: out-of-date entries removed, then sorted, then the first 20; `queueSize` counts only valid entries. `firstEntries()` removed, as nothing uses it now | `algorithms.py`, `tests/test_dijkstra.py` | db5e7e6 |
| 5 | Dijkstra's tested before the GUI: the paper grid against the hand trace, T5 and T6 in the terminal, no weights, no duplicates, no path, out-of-date entries | `tests/test_dijkstra.py`, `tests/terminal_t5_t6.py` | 8674214 |
| 6 | Algorithm dropdown on screen 1 (BFS and Dijkstra's); Run uses whichever is selected | `visualiser.py`, `controller.py`, `algorithms.py`, `tests/test_algorithm_menu.py` | bdc1799 |
| 7 | Internal state panel on screen 2: a `ttk.Treeview` with columns Node, g, h, f, a dash for `None`, and "and N more" when the queue has more than 20 entries | `visualiser.py`, `tests/test_state_panel.py` | ed0c704 |
| 8 | State panel checked on every step change, including Step Back, and for BFS's queue order. No code change was needed, only new tests | `tests/test_state_panel.py` | c9687d2 |
| 9 | Wrap-up: T5, T6 and T9 (with Dijkstra's) run in the real window; T13 and T14 rechecked with the panel | `screenshots/iteration 3/`, `development_log.md` | 334392d |

### 3.2 How the main parts work

- **PriorityQueue.** Three methods: `push(node, priority)`, `pop()`, which returns the node, and `isEmpty()`.
  - **Inside:** a plain list kept in heap order by Python's `heapq` module, plus an insertion counter. Each entry is stored as `(priority, counter, node)`, as in the design.
  - **Why the counter is needed.** When two entries have the same priority, Python compares the next item in the tuple. Without the counter that would be the node itself, and `Node` objects can't be compared, so the program would crash with a `TypeError`. With the counter, the entry pushed first always wins a tie, and two nodes are never compared.
  - **Same node more than once.** The queue allows the same node to be pushed more than once with different priorities; the cheaper copy comes out first.
  - **`size()`:** the raw number of entries in the heap, out-of-date copies included. (Part 3 also added `firstEntries(limit)`, which read the first entries in pop order with `heapq.nsmallest`. Part 4 replaced it, because it could show out-of-date entries.)
- **Dijkstra's.** A subclass of `Algorithm` that follows the pseudocode line by line.
  - **Setup:** every node starts with cost `float('inf')`, and the start has cost 0. Python can compare a whole number with infinity directly.
  - **Main loop:** the cheapest node is popped. If it is already in the `expanded` set, it is an out-of-date entry and is skipped, with no step recorded. Otherwise it is added to `expanded`, and for each neighbour that is not a wall and not yet expanded, `newCost = cost[current] + neighbour.weight`. If this is cheaper than the neighbour's cost, the cost and parent are updated, the neighbour is pushed, and it is added to `newFrontier`.
  - **Stopping:** it stops when the end node is expanded. If the queue runs out first, there is no path.
  - **Snapshot (part 4).** The heap's list isn't in pop order, and it can still hold out-of-date copies of a node, so `validEntries` builds the snapshot in three steps:
    1. **Remove out-of-date entries:** ones whose node is already in `expanded`, or whose priority is higher than that node's current `cost`.
    2. **Sort what's left.** Each entry is `(priority, counter, node)`, so sorting puts ties in the order they were pushed, the same as `pop()`.
    3. **Take the first 20.**
    - Each entry is recorded as `(node, g, 0, g)`. Dijkstra's has no heuristic, so `h` is 0 and `f = g`.
    - `queueSize` is the number of valid entries, not the raw length of the heap.
  - **Weights:** the cost of a move is the weight of the cell stepped onto: 1 for empty, 5 for weighted.
- **Algorithm dropdown (part 6).** A read-only `ttk.Combobox` in the screen 1 controls, between Resize and Run, labelled "Algorithm".
  - **Read-only** means only the names in the list can be chosen; nothing can be typed in.
  - **Where the list comes from:** `controller.py` has `ALGORITHMS = {BFS.name: BFS, Dijkstra.name: Dijkstra}`, and passes the names to `visualiser.setAlgorithmChoices()`. The view never imports the algorithms, which keeps the model, view and controller separate. Adding A* later only needs one more entry in `ALGORITHMS`.
  - **Run:** `runAlgorithm` looks up the selected name and makes that algorithm: `ALGORITHMS[self.visualiser.getAlgorithmName()]()`. Before this it always made `BFS()`.
  - BFS is selected at the start. The choice stays through Stop, Clear Grid and Resize.
  - The dropdown is part of the editing controls, so it is hidden on screen 2 and can't be changed during a run.
  - `Dijkstra.name` was changed from "Dijkstra" to "Dijkstra's", so the dropdown and the metrics panel use the same name. The algorithm label in the metrics panel was widened from 16 to 22 characters so "Algorithm: Dijkstra's" fits.
- **Internal state panel (part 7).** An "Internal state" frame to the right of the grid on screen 2, holding a `ttk.Treeview` titled "Queue (next out at the top)".
  - **Columns:** Node, g, h, f. Headings only (`show="headings"`), so there is no empty tree column down the left. Rows can't be selected, as the table is only for reading.
  - **Each row** is one entry of the current `Step`'s `queueSnapshot`, in pop order. `stateRow` turns `(node, g, h, f)` into text: the node as `(x, y)`, for example `(3, 4)`, and `formatValue` shows `None` as a dash (–). BFS has no g, h or f, so its rows are all dashes after the node. Dijkstra's shows h as 0.
  - **"and N more"** is shown under the table when the queue has more than 20 entries, where N is `queueSize` minus the 20 shown (`moreText`).
  - **When it updates:** `updatePlayback` calls `updateStatePanel`, so the table changes on Run, Play, Step Forward and Step Back, the same as the metrics. It is emptied by Stop (`clearRun`) and by Resize (`setGrid`).
  - **Every change of step index is covered (part 8).** The index only changes in two methods, and both end by calling `updatePlayback`:
    - `showStep(i)`: used by Run (step 1), Step Back, and Play when it restarts from step 1.
    - `stepForward()`: used by Step Forward and each Play tick.
  - **Nothing is rebuilt for the panel.** `updateStatePanel` reads `steps[i].queueSnapshot` straight from the stored `Step`, so Step Back shows exactly what was recorded for that step.
  - **Showing and hiding:** it is packed with `side="right"` before the canvas in `showPlaybackControls`, and removed in `showEditingControls`, like the other screen 2 parts.
  - **Positions:** the table shows `(x, y)`, the same as the code. The hand trace is written as (row, column), so (4,1) in the trace is `(1, 4)` in the table.
  - **Sizes:** the row height and column widths are worked out from the font, not fixed in pixels (problem 7).

### 3.3 Problems found and fixed

| # | Test | What happened | Why | Change | Result |
|---|---|---|---|---|---|
| 1 | PriorityQueue: ties mixed with other priorities | **Passed** even with the counter taken out | Tied items "a5", "c5", "e5" were pushed in alphabetical order, so comparing names gave the same order as the counter | Tied items renamed "z5", "x5", "v5" | Fails without the counter, passes with it |
| 1 | PriorityQueue: 1,000 random items | **Passed** even with the counter taken out | Values 0, 1, 2… were pushed in increasing order, so comparing numbers gave the same order as the counter | Values pushed as `-i` (counting down) | Fails without the counter, passes with it |
| 2 | Dijkstra's: start next to end | **Failed**: `3 == 2` | (2, 1), above the start, also costs 1 and is found first, so it is expanded before the end. The algorithm was right; the test was wrong. | Test checks the exact nodes expanded | Passes |
| 2 | Dijkstra's: out-of-date entries really happen | **Failed**: `36 > 36` (no node pushed twice) | With cell weights, out-of-date entries can't happen (below) | Replaced by 3 tests that force out-of-date entries or check they never occur | All 3 pass |
| 4 | Snapshot: `queueSize` is the valid entries, not the raw heap length | **Failed**: `39 == 109` | The test assumed every dearer copy was still in the heap at the end. Most had already been popped and skipped, after their node was expanded. | Checks that the heap holds at least two entries for each valid one: each valid entry still has its dearer copy behind it | Passes |
| 5 | Paper grid with out-of-date entries pushed on purpose | **Passed** even with the skip line removed | The dearer copies cost 10 more, so all of them cost at least 10. The end is reached at g = 5, so the run stopped before any copy came out, and the skip line was never needed | A second test queue whose copies cost only 1 more, so they come out before the end and have to be skipped | Fails without the skip line, passes with it |
| 6 | Dropdown: the two choices give different paths | **Failed**: `10 < 10` (both paths the same length) | On the test grid (start and end on row 5, a band of weights with a gap at the top), going round cost 19 and going through cost 13, so Dijkstra's correctly went straight through, the same as BFS. The test grid was wrong, not the code | Start and end moved to row 1, next to the gap: going round now costs 11 and going through costs 13 | Passes: BFS 9 moves, cost 13; Dijkstra's 11 moves, cost 11 |
| 7 | State panel in the real window | All 23 tests passed, but **the screenshot showed clipped rows**: commas looked like full stops and the bottom row was cut off | The Treeview's default row height is fixed in pixels. On this high-DPI screen the font is taller than that. The 70-pixel Node column was also too narrow for positions like "(100, 100)" | Row height set from the font's line height, and each column's width measured from the widest text it must hold | Rows readable in the screenshot; 2 new tests |
| 7 | Column width test | **Passed** even with the old fixed widths put back | The hidden test window isn't DPI-aware, so the font is smaller there and fits in 70 pixels | The test builds the panel at normal and at double scaling (`tk scaling 2.0`, like a 200% screen) | Fails with fixed widths at double scaling, passes with measured widths |

**Problems 1 to 6 needed no change to the code.** In each of them the test was wrong, not the code, so the test was corrected. Problem 7 was a real problem in `visualiser.py`, found from a screenshot rather than a failing test. The original versions of the two part 2 Dijkstra's tests were rerun against the final `algorithms.py`: they still fail the same way (`3 == 2` and `36 > 36`), and the replacement tests pass against that same code.

**1. PriorityQueue tests that passed by luck (`tests/test_priority_queue.py`).** The tests were run against a copy of `PriorityQueue` storing `(priority, node)` without the counter. At first only 2 of 11 failed. After the change, 4 fail without the counter and all 11 pass with it, because `push` stores `(priority, self.counter, node)`.
```python
# Before: the ties happen to sort the same way they were pushed
queue.push("a5", 5)
queue.push("b1", 1)
queue.push("c5", 5)
...
for priority, i in items:
    queue.push(i, priority)

# After: the ties sort the opposite way, so only the counter keeps them in order
queue.push("z5", 5)
queue.push("y1", 1)
queue.push("x5", 5)
...
for priority, i in items:
    queue.push(-i, priority)
```

**2a. Start next to end (`tests/test_dijkstra.py`).**
```python
# Before
assert len(steps) == 2

# After
assert positions(step.currentNode for step in steps) == [(2, 2), (2, 1), (3, 2)]
```

**2b. Out-of-date entries.** The test grid was meant to reach a weighted cell first by an expensive route, then by a cheaper one. It didn't, so the algorithm was run on 2,000 random grids with walls and weights: **not one produced an out-of-date entry.**
- **The reason:** the cost of a move is the weight of the cell being entered, so every route into a cell adds the same amount at the last step. Dijkstra's expands nodes cheapest first, so the first time a cell is found, it is found from the cheapest neighbour that can reach it. That first cost can never be beaten, so no node is ever pushed twice.
- **Decision:** the skip line is kept. It is in the pseudocode, it costs nothing, and it keeps Dijkstra's correct if the cost rules ever change, for example to diagonal moves.
- **How it is tested now:** a test-only queue pushes every entry twice, forcing an out-of-date copy of every node. pytest's `monkeypatch` swaps it in, so Dijkstra's uses it without any change to `algorithms.py`. The tests check that each node is still expanded once, no extra steps are recorded, and the steps and path are the same as with the normal queue. A separate test records that, with normal cell weights, every push is either expanded or still in the queue at the end.
```python
# Before
grid = makeGrid(6, 6, (0, 0), (5, 5), weights=[(1, 0)])
...
assert pushes > len(algorithm.expanded)

# After
class DoublePushQueue(PriorityQueue):
    def push(self, node, priority):
        super().push(node, priority)
        super().push(node, priority)

def test_out_of_date_entries_are_skipped(monkeypatch):
    ...
    monkeypatch.setattr("algorithms.PriorityQueue", DoublePushQueue)
    ...
    assert len(expandedNodes) == len(set(expandedNodes))
```

**4. Snapshot `queueSize` test (`tests/test_dijkstra.py`).** `StalePushQueue` pushes every entry twice, the second copy 10 dearer. Once a node is expanded, its dearer copy is popped later and skipped, so it leaves the heap. Only the copies of nodes still waiting stay behind.
```python
# Before: assumed none of the dearer copies had left the heap
assert queue.size() == 2 * steps[-1].queueSize + 2 * len(steps) - 1

# After: each valid entry still has its dearer copy waiting behind it
assert queue.size() >= 2 * steps[-1].queueSize
```

**5. Paper grid with out-of-date entries (`tests/test_dijkstra.py`).** `StalePushQueue` now has an `extra` amount for the dearer copy. The paper grid test uses a subclass with `extra = 1`.
```python
# Before: copies cost 10 more, so none came out before the end (g = 5)
class StalePushQueue(PriorityQueue):
    def push(self, node, priority):
        super().push(node, priority)
        super().push(node, priority + 10)

monkeypatch.setattr("algorithms.PriorityQueue", StalePushQueue)

# After: the paper grid test uses copies that cost only 1 more
class StalePushQueue(PriorityQueue):
    extra = 10

    def push(self, node, priority):
        super().push(node, priority)
        super().push(node, priority + self.extra)

class SlightlyStalePushQueue(StalePushQueue):
    extra = 1

monkeypatch.setattr("algorithms.PriorityQueue", SlightlyStalePushQueue)
```

**6. Dropdown test grid (`tests/test_algorithm_menu.py`).**
```python
# Before: start and end far from the gap, so going round cost more (19 vs 13)
grid.setStart(0, 5)
grid.setEnd(9, 5)
...
assert len(bfsPath) < len(dijkstraPath)

# After: start and end next to the gap, so going round is cheaper (11 vs 13)
grid.setStart(0, 1)
grid.setEnd(9, 1)
...
assert (len(bfsPath) - 1, cost(bfsPath)) == (9, 13)
assert (len(dijkstraPath) - 1, cost(dijkstraPath)) == (11, 11)
```

**7. State panel row height and column widths (`visualiser.py`).**
```python
# Before: fixed pixel sizes
STATE_COLUMNS = [("node", "Node", 70), ("g", "g", 50), ("h", "h", 50), ("f", "f", 50)]
...
self.stateTable = ttk.Treeview(panel, columns=..., show="headings",
                               height=STATE_ROWS, selectmode="none")
for key, heading, width in STATE_COLUMNS:
    self.stateTable.column(key, width=width, anchor="center", stretch=False)

# After: sizes measured from the font, so they scale with the screen
STATE_COLUMNS = [("node", "Node", "(100, 100)"), ("g", "g", "00000"),
                 ("h", "h", "00000"), ("f", "f", "00000")]
...
font = tkfont.nametofont("TkDefaultFont")
ttk.Style(self.root).configure(STATE_STYLE, rowheight=font.metrics("linespace") + 4)
self.stateTable = ttk.Treeview(panel, columns=..., show="headings",
                               height=STATE_ROWS, selectmode="none", style=STATE_STYLE)
for key, heading, widest in STATE_COLUMNS:
    self.stateTable.column(key, width=font.measure(widest) + 16, anchor="center", stretch=False)
```

**7b. Column width test (`tests/test_state_panel.py`).**
```python
# Before: only checked at the hidden window's normal scaling
def test_node_column_fits_the_biggest_position(app):
    ...

# After: checked at normal and double scaling
@pytest.mark.parametrize("scaling", [1.0, 2.0])
def test_columns_fit_the_biggest_values_at_any_screen_scaling(root, scaling):
    root.tk.call("tk", "scaling", scaling)
    visualiser = Visualiser(root, Grid(10, 10))
    ...
```

### 3.4 Testing

**Automated tests: 546, all passing** (`py -m pytest`), including 11 in `tests/test_priority_queue.py`, 137 in `tests/test_dijkstra.py`, 16 in `tests/test_algorithm_menu.py` and 33 in `tests/test_state_panel.py`.

**PriorityQueue (11 tests).** The three asked for in the plan are "lowest priority first", "same priority, order it went in" and "`isEmpty` before and after popping".

| Test | Checks | Fails without the counter? |
|---|---|---|
| Lowest priority first | Five items pushed in a jumbled order come out 1, 2, 4, 7, 9 | No (doesn't involve ties) |
| `pop()` returns the node | Returns the node object itself, not the tuple | No |
| Same priority, order it went in | Four items with priority 3 come out in the order pushed | **Yes** |
| Ties mixed with other priorities | Ties keep their order among other priorities | **Yes** (after the fix) |
| Nodes never compared | 50 `Node`s with the same priority come out in order without crashing | **Yes** (`TypeError`) |
| `isEmpty` before and after popping | True at the start; false after pushing and after popping one; true after popping the last | No |
| Same node pushed twice | The cheaper copy comes out first | No |
| Pushes between pops | Order is still correct when pushing and popping are mixed | No |
| 1,000 random items | Come out sorted, with ties in the order pushed | **Yes** (after the fix) |
| Decimal priorities | 2.25 before 2.5 before 10.0 | No |
| Pop from an empty queue | Raises an `IndexError` | No |

**Dijkstra's (137 tests).**

| Area | Checks |
|---|---|
| Basics | Subclass of `Algorithm` named "Dijkstra's"; missing start or end rejected; open 10×10 gives 19 cells (cost 18); start next to end; every cost starts at infinity and the start at 0; parent of the start is `None` |
| Weights | Goes round weights when that is cheaper (cost 6, not 16); goes through a weight when there is no other way (cost 8); a weighted end is counted once; on a row of weights BFS takes fewer cells but costs 26, while Dijkstra's costs 8 |
| Cheapest path | On 40 random grids (walls and weights), the path is valid and its cost equals the cheapest possible, worked out separately by Bellman-Ford |
| Expanded set | Each node expanded once on a hand-made grid and on 20 random weighted grids; out-of-date entries are skipped and record no step; normal cell weights never create out-of-date entries |
| Order | Nodes come out cheapest first; equal costs come out in the order found (up, right, down, left) |
| Steps | First step expands the start; last step expands the end with an empty frontier; numbered from 1; `newFrontier` never holds an expanded node or a wall |
| Snapshot | Entries are `(node, g, 0, g)` in pop order; capped at 20 while `queueSize` is not; the first entry is the node expanded next |
| Out-of-date entries in the snapshot (part 4) | Expanded nodes removed; entries dearer than the node's current cost removed; an entry equal to the cost kept; sorted with ties in push order, without removing anything from the queue; with a dearer copy of every entry pushed, every snapshot and `queueSize` match a normal run; `queueSize` is smaller than the raw heap; an expanded node is never shown; on a 30×30 weighted grid, the snapshot is sorted, at most 20 entries, and never shows a node twice |
| Paper grid (part 5) | Same 11 steps, pushes, queues and `queueSize` as the hand trace; same path, costing 5; the tie between (1,1) and the end goes to (1,1); T5 and T6; no node expanded twice; with out-of-date entries pushed on purpose, the trace is unchanged; a node whose cost improves from 9 to 4 is shown and counted once |
| No weights (part 5) | On 30 random grids with walls but no weights (29 have a path), Dijkstra's path costs the same as BFS's and has the same length; the paper grid without its weights costs 3 with both |
| No path | Walled-in start gives an empty path and one step; a wall splitting the grid expands each of the 50 reachable cells once |
| Other | Running twice starts fresh; the grid is not changed; a 100×100 grid with 3,000 weights finishes in under 2 seconds |

**Checking the tests against broken versions.** The tests were run against copies of Dijkstra's, each with one line broken. Every one was caught.

| Broken version | Tests that failed | The line in the real code that makes them pass |
|---|---|---|
| Skip line removed | 2: `test_out_of_date_entries_are_skipped`, `test_no_step_is_recorded_for_a_skipped_entry` | `if current in self.expanded: continue`, straight after the pop and before a step is recorded |
| Every cell costs 1 (weights ignored) | 19 | `newCost = self.cost[current] + neighbour.weight`, so a weighted cell adds 5 instead of 1 |
| Queue pops the highest cost first | 40 | `heapq.heappush(self.heap, (priority, self.counter, node))` stores the priority as it is, so `heapq` (smallest first) pops the lowest cost first |
| Snapshot keeps expanded nodes | 2 | `if node in self.expanded or ...: continue` in `validEntries` |
| Snapshot keeps entries dearer than the current cost | 3 | `... or priority > self.cost[node]: continue` |
| Snapshot not sorted | 4 | `valid.sort()` |
| Snapshot ties in reverse push order | 2 | `valid.sort()` sorts on the whole `(priority, counter, node)` tuple, so the counter breaks ties |
| `queueSize` uses the raw heap length | 3 | `self.recordStep(current, newFrontier, snapshot, len(valid))` |
| `h` recorded as `None` | 1 | `(node, g, 0, g)` |

#### Part 5: Dijkstra's tested before the GUI

The paper grid, typed up. Positions are (row, column), so the start (1,0) is `x = 0, y = 1` in the code.

```
     0  1  2  3  4
0    1  1  1  1  #
1    S  5  5  E  1
2    1  5  5  1  1
3    1  #  1  1  1
4    1  1  1  1  1
```

| Check | How | Result |
|---|---|---|
| Paper grid gives the same steps, queue contents and path as the hand trace | `test_paper_grid_gives_the_same_steps_and_queues_as_the_hand_trace` compares all 11 steps (expanded node and g, nodes pushed and their g, the queue afterwards, `queueSize`) with the hand trace typed in as a table. `test_paper_grid_gives_the_same_path_as_the_hand_trace` checks the path | **Pass.** Every step matches, including the tie at step 10: (1,1) and the end both have g = 5, and (1,1) comes first because it was pushed in step 1 |
| T5: the path goes around the weighted cells | `py tests/terminal_t5_t6.py`, and `test_t5_path_goes_around_the_weighted_cells` | **Pass.** 5 moves, cost 5, no weighted cells on the path |
| T6: BFS has fewer moves but a higher cost | `py tests/terminal_t5_t6.py`, and `test_t6_bfs_has_fewer_moves_but_a_higher_cost` | **Pass.** BFS: 3 moves, cost 11. Dijkstra's: 5 moves, cost 5 |
| No weights: Dijkstra's costs the same as BFS | `test_without_weights_dijkstra_costs_the_same_as_bfs` on 30 random grids, and the paper grid with its weights taken out | **Pass.** Same cost and length every time |
| No duplicates: no node is `currentNode` twice | `test_paper_grid_has_no_node_expanded_twice`, plus the earlier tests on 20 random weighted grids | **Pass** |
| No path: a walled-in start returns an empty path without crashing | `test_walled_in_start_gives_an_empty_path_and_one_step` (from part 3) | **Pass.** Empty path, one step, `queueSize` 0 |
| Out-of-date entries are never in a snapshot | See below | **Pass** |

**Out-of-date entries made on purpose.** No grid can make a node's cost improve here. Moving onto a cell always costs that cell's own weight, wherever the move comes from. Nodes are expanded cheapest first, so the first neighbour to find a cell has the lowest cost of any neighbour that will ever find it, and a later one can't offer a cheaper way in. (This was checked on 2,000 random grids in part 3: no node was ever pushed twice.) So the out-of-date entries are made in the tests instead:
- `test_a_cost_that_improves_leaves_an_out_of_date_entry_that_is_not_shown` builds the queue by hand. A node is pushed at cost 9 and then at cost 4, as if a cheaper way had been found. The heap holds 3 entries, but the snapshot shows the node once, at 4, and `queueSize` is 2.
- `test_paper_grid_with_out_of_date_entries_still_matches_the_hand_trace` runs the paper grid with a queue that adds a copy of every entry costing 1 more. Every step, queue and path still match the hand trace exactly.

**T5 and T6 output** (`py tests/terminal_t5_t6.py`):

```
============================================================
T5: Dijkstra's on the weighted grid goes around the weighted cells
============================================================

Dijkstra's
        0  1  2  3  4 
  0    [1][1][1][1] # 
  1    [S] 5  5 [E] 1 
  2     1  5  5  1  1 
  3     1  #  1  1  1 
  4     1  1  1  1  1 
  [ ] = on the path, # = wall, numbers = cost of entering the cell
  Path: (1,0) -> (0,0) -> (0,1) -> (0,2) -> (0,3) -> (1,3)
  Moves: 5   Cost: 5   Steps: 11

  Step  Expanded  Pushed                      Queue afterwards (front -> back)
     1  (1,0):0   (0,0):1, (1,1):5, (2,0):1   (0,0):1, (2,0):1, (1,1):5
     2  (0,0):1   (0,1):2                     (2,0):1, (0,1):2, (1,1):5
     3  (2,0):1   (2,1):6, (3,0):2            (0,1):2, (3,0):2, (1,1):5, (2,1):6
     4  (0,1):2   (0,2):3                     (3,0):2, (0,2):3, (1,1):5, (2,1):6
     5  (3,0):2   (4,0):3                     (0,2):3, (4,0):3, (1,1):5, (2,1):6
     6  (0,2):3   (0,3):4, (1,2):8            (4,0):3, (0,3):4, (1,1):5, (2,1):6, (1,2):8
     7  (4,0):3   (4,1):4                     (0,3):4, (4,1):4, (1,1):5, (2,1):6, (1,2):8
     8  (0,3):4   (1,3):5                     (4,1):4, (1,1):5, (1,3):5, (2,1):6, (1,2):8
     9  (4,1):4   (4,2):5                     (1,1):5, (1,3):5, (4,2):5, (2,1):6, (1,2):8
    10  (1,1):5   none                        (1,3):5, (4,2):5, (2,1):6, (1,2):8
    11  (1,3):5   none                        (4,2):5, (2,1):6, (1,2):8

  Weighted cells on the path: none
  T5 PASS

============================================================
T6: BFS on the same grid has fewer moves but a higher cost
============================================================

BFS
        0  1  2  3  4 
  0     1  1  1  1  # 
  1    [S][5][5][E] 1 
  2     1  5  5  1  1 
  3     1  #  1  1  1 
  4     1  1  1  1  1 
  [ ] = on the path, # = wall, numbers = cost of entering the cell
  Path: (1,0) -> (1,1) -> (1,2) -> (1,3)
  Moves: 3   Cost: 11   Steps: 10

  BFS:        3 moves, cost 11
  Dijkstra's: 5 moves, cost 5
  T6 PASS
```

**Checking the part 5 tests against broken versions.** Only the part 5 tests were run (39 tests).

| Broken version | Tests that failed |
|---|---|
| Every cell costs 1 (weights ignored) | 6 |
| Ties broken the wrong way round (newest first) | 3 |
| Snapshot keeps entries dearer than the current cost | 2 |
| Skip line removed | 1 (after the change in problem 5) |
| Neighbours found in a different order (right before up) | 2 |
| BFS uses a stack instead of a queue | 24 |

"Snapshot keeps expanded nodes" isn't caught by the part 5 tests, because on the paper grid an expanded node's dearer copy is also dearer than its cost, so the cost check removes it anyway. It is caught by 2 of the part 4 tests.

#### Part 6: Algorithm dropdown

**Automated tests (16, `tests/test_algorithm_menu.py`).**

| Area | Checks |
|---|---|
| The dropdown | A read-only `ttk.Combobox` in the editing controls, just before Run; offers "BFS" then "Dijkstra's"; BFS selected at the start; typing into it is ignored; choosing changes the selection; setting the list again keeps a choice that is still offered |
| Run uses the selection | With BFS selected, the replay has exactly BFS's steps and path, and the metrics say "Algorithm: BFS"; the same for Dijkstra's; clicking the Run button (not just calling the method) uses the selection; on a weighted grid BFS gives 9 moves costing 13 and Dijkstra's 11 moves costing 11 |
| Screens | Hidden on screen 2 and back after Stop; the choice is kept after Stop, Clear Grid and Resize; switching from Dijkstra's to BFS between runs uses the new choice; Dijkstra's with no start shows "Place the start and end before running" and stays on screen 1 |
| Metrics | The algorithm label is wide enough for "Algorithm: Dijkstra's" |

**Checking the tests against broken versions.**

| Broken version | Tests that failed |
|---|---|
| Run always uses BFS (the old code) | 3 |
| Run always uses Dijkstra's | 3 |
| Dropdown can be typed in | 2 |
| Algorithm label left at 16 characters | 1 |
| No algorithm selected at the start | 5 |

**Real window, real mouse clicks (10 of 10 passed).** A script moved the actual mouse pointer and clicked: the dropdown arrow, then "Dijkstra's" in the list, then Run, then Stop. It then chose BFS and ran it again on the same grid. The grid is 20×20 with a two-cell-wide band of weights and a gap at the top.

| Check | Result |
|---|---|
| BFS selected at the start | Pass |
| Clicking the arrow opens the list, showing BFS and Dijkstra's | Pass |
| Clicking "Dijkstra's" selects it | Pass |
| Run moves to screen 2, and the metrics say "Algorithm: Dijkstra's" | Pass |
| Dijkstra's path goes round the weights through the gap | Pass: 19 moves, cost 19, 240 steps |
| Stop goes back to screen 1, still on Dijkstra's | Pass |
| BFS on the same grid: metrics say "Algorithm: BFS", and the path goes through the weights | Pass: 15 moves, cost 23, 196 steps |

The 36 real-window checks from iteration 2 were run again and all passed, so the BFS controls still work with the dropdown added.

Screenshots are in `screenshots/iteration 3/`.

| Dropdown open | Dijkstra's selected |
|---|---|
| <img src="screenshots/iteration%203/dropdown_open.png" width="300"> | <img src="screenshots/iteration%203/dropdown_closed_Dijkstras.png" width="300"> |

| Dijkstra's: round the weights (19 moves, cost 19) | BFS: through the weights (15 moves, cost 23) |
|---|---|
| <img src="screenshots/iteration%203/dijkstras_run_finished.png" width="300"> | <img src="screenshots/iteration%203/bfs_run_finished_same_grid.png" width="300"> |

Also saved: [dropdown_closed_BFS.png](screenshots/iteration%203/dropdown_closed_BFS.png).

#### Part 7: Internal state panel

**Automated tests (26, `tests/test_state_panel.py`).**

| Area | Checks |
|---|---|
| Formatting | `None` shows as "–"; numbers, including 0, show as they are; a node shows as "(3, 4)"; a BFS row is the node then three dashes; "and N more" appears only above 20 entries (checked at 0, 1, 19, 20, 21 and 35) |
| The panel | A `ttk.Treeview` with columns Node, g, h, f and headings only; room for 20 rows; rows tall enough for the font; columns wide enough for "(100, 100)" and a 5-digit cost at normal and double scaling |
| Screens | Hidden on screen 1; shown on screen 2 to the right of the grid; Stop hides it and empties it |
| What it shows | Dijkstra's on the paper grid matches the hand trace's queue at all 11 steps; step 1 shows (0, 0), (0, 2), (1, 1) with g 1, 1, 5; Step Back shows the earlier queue again; each Play tick updates it; BFS rows have dashes; a walled-in start shows an empty table; on a 40×40 grid, for BFS and Dijkstra's at every step, the rows match the snapshot, there are never more than 20, and "and N more" is right |

**Checking the tests against broken versions.**

| Broken version | Tests that failed |
|---|---|
| `None` shown as the text "None" | 3 |
| Node shown as (y, x) | 7 |
| Node shown as (3,4) with no space | 7 |
| "and 0 more" shown when nothing is hidden | 8 |
| N counts the whole queue, not just the hidden part | 8 |
| Table not updated on each step | 7 |
| Old rows not cleared before adding new ones | 6 |
| Panel not hidden on screen 1 | 1 |
| Table not emptied by Stop | 1 |
| Default row height (before problem 7) | 1 |
| Fixed pixel widths (before problem 7) | 1 (after problem 7b) |

**Real window (8 of 8 passed).** The paper grid was run with Dijkstra's by clicking Run, then Step Forward 7 times, then Play, then Stop. Then a 30×30 grid was run with Dijkstra's and with BFS.

| Check | Result |
|---|---|
| Panel appears after Run, to the right of the grid | Pass |
| Step 8 shows the tie: (1, 1) above the end (3, 1), both g = 5 | Pass |
| Play reaches the last step, and the queue is (2, 4), (1, 2), (2, 1) as in the hand trace | Pass |
| Stop hides and empties the panel | Pass |
| Dijkstra's on 30×30, step 151: 20 rows and "and 19 more" (queue of 39) | Pass |
| BFS on 30×30, step 61: dashes for g, h and f, and "and 4 more" (queue of 24) | Pass |

The 36 iteration 2 real-window checks and the 10 dropdown checks were run again and all passed.

| Paper grid, step 8 (the tie) | Paper grid, last step |
|---|---|
| <img src="screenshots/iteration%203/state_panel_dijkstra_paper_step8.png" width="300"> | <img src="screenshots/iteration%203/state_panel_dijkstra_paper_last_step.png" width="300"> |

| Dijkstra's: 20 rows and "and 19 more" | BFS: dashes for g, h and f |
|---|---|
| <img src="screenshots/iteration%203/state_panel_dijkstra_and_n_more.png" width="300"> | <img src="screenshots/iteration%203/state_panel_bfs_dashes.png" width="300"> |

#### Part 8: Panel refreshed on every step change, and BFS

The code from part 7 already did this, so no code was changed. Seven tests were added to `tests/test_state_panel.py` (33 in total) to prove it.

| Test | Checks |
|---|---|
| Panel follows every way the step changes (BFS and Dijkstra's) | Clicks Run, Step Forward ×5, Step Back ×3, Play with 4 ticks, Pause, Step Forward to the end, Play (restarts at step 1), then Stop. After each one the rows and "and N more" match `steps[i]` |
| Stepping back from the end to the start (BFS and Dijkstra's) | Step Back from the last step all the way to step 1; every step's queue is shown, in order |
| Step Back reads the stored step | Stepping back 4 and forward 4 gives the same rows, and no stored snapshot is changed |
| BFS queue first in, first out | The queue is worked out from the steps alone: take the front node, add the new frontier at the back. At every step the table shows that order, with dashes for g, h and f |
| BFS top row is the next node taken | At every step, the top row is the node expanded at the next step |

**Checking the tests against broken versions.**

| Broken version | Tests that failed |
|---|---|
| Panel only refreshed on Step Forward | 13 |
| Step Back redraws the grid and metrics but not the panel | 5 |
| Play's restart at step 1 doesn't refresh the panel | 2 |
| BFS queue shown back to front | 3 |
| Rows sorted by position instead of queue order | 12 |

The 36 iteration 2 checks, 10 dropdown checks and 8 state panel checks were run again in the real window, and all passed.

### 3.5 Wrap-up tests

**Test plan results.** All run in the real window, using real clicks on the canvas, the actual buttons, and the algorithm dropdown. Grid positions are (x, y) unless marked (row, col).

| No. | Test description / purpose | Test data (input) | Expected outcome | SC | Actual outcome | Pass / Fail |
|---|---|---|---|---|---|---|
| T5 | Dijkstra's goes around weighted cells | The 5×5 paper grid, drawn by clicking: start (row 1, col 0), end (row 1, col 3), walls (0,4) and (3,1), weights in rows 1–2, cols 1–2 (row, col). Dijkstra's chosen, Run, step to the end | The path goes around the weighted cells | – | Path (1,0) → (0,0) → (0,1) → (0,2) → (0,3) → (1,3) (row, col): over the top, 5 moves, cost 5, no weighted cells. "Step 11 of 11", status "Finished", metrics "Algorithm: Dijkstra's". Also passed in the terminal in part 5. | Pass |
| T6 | BFS on the same grid has fewer moves but a higher cost | Same grid as T5; BFS chosen, Run, step to the end | BFS: fewer moves, higher cost than Dijkstra's | – | BFS path (1,0) → (1,1) → (1,2) → (1,3) (row, col): straight through the weights, 3 moves, cost 11. Dijkstra's: 5 moves, cost 5. Also passed in the terminal in part 5. | Pass |
| T9 (Dijkstra's) | Walled-in start, now with Dijkstra's | 20×20; start (5,10) with walls on all four sides; end (15,10); Dijkstra's chosen; Run, then Play | Empty path, a "no path found" message, no crash or hang | – | Status "Finished – no path found", "Step 1 of 1", "Frontier size: 0", empty path, empty internal state panel. Play did nothing (no timer started). No crash or hang. | Pass |
| T10 | *Not run yet: the test plan row is needed* | | | | | |
| T13 (recheck, with panel) | Step forward | 20×20; start (2,2), end (17,15), wall in column 9 from row 0 to 13, weight (5,5). Step Forward clicked 15 times instead of Play. Done once with BFS and once with Dijkstra's | One node expanded and coloured per click; panel and metrics update each time | SC6 | For both algorithms, every click moved exactly one step and turned exactly one new node blue. The metrics changed every click. **The panel changed on all 15 clicks**, and each time it matched that step's stored queue. Ended at "Nodes visited: 16, Step 16 of 257" with 10 rows in the panel. The top row is (0, 1): dashes for BFS, and g = 3, h = 0, f = 3 for Dijkstra's. | Pass |
| T14 (recheck, with panel) | Step back | Same grid as T13. Step Forward 10 times, then Step Back 3 times. Done once with BFS and once with Dijkstra's | Grid, panel and metrics exactly match step 7 from the way forward | SC6 | For both algorithms it ended on "Step 8 of 257". All 400 cell colours, the metrics, the status and **the panel's 9 rows** were identical to the same step on the way forward. The two screenshots, which include the panel, match pixel for pixel. | Pass |

**Notes:**
- **T5 and T6 test data.** These used the paper grid from the hand trace, the same grid used in the terminal in part 5.
- **T13 and T14.** In iteration 2 these could only check the grid, the metrics and the status, because the internal state panel didn't exist yet. Both now also check the panel. They were run with both algorithms, because BFS shows dashes and Dijkstra's shows g, h and f.
- **T14 numbering** is the same as in iteration 2: "step 7" is step index 7, which the app labels "Step 8".
- **Other checks run at the same time.** The 36 iteration 2 checks, the 10 dropdown checks and the 8 state panel checks were all run in the real window again, and all passed. The automated suite has 546 tests, all passing.

### 3.6 Evidence

All screenshots are in `screenshots/iteration 3/`.

**T5 and T6: the paper grid with Dijkstra's and with BFS.**

| The grid | T5: Dijkstra's goes round (5 moves, cost 5) | T6: BFS goes through (3 moves, cost 11) |
|---|---|---|
| <img src="screenshots/iteration%203/T5_T6_paper_grid.png" width="220"> | <img src="screenshots/iteration%203/T5_dijkstras_paper_grid_path.png" width="220"> | <img src="screenshots/iteration%203/T6_bfs_paper_grid_path.png" width="220"> |

**T9 with Dijkstra's: walled-in start.**

<img src="screenshots/iteration%203/T9_dijkstras_walled_in_start.png" width="300">

**T13 recheck: Step Forward, with the panel.**

| BFS after 15 clicks | Dijkstra's after 15 clicks |
|---|---|
| <img src="screenshots/iteration%203/T13_bfs_after_15_clicks.png" width="300"> | <img src="screenshots/iteration%203/T13_dijkstras_after_15_clicks.png" width="300"> |

The screenshots after 5 clicks are also saved: [BFS](screenshots/iteration%203/T13_bfs_after_5_clicks.png) and [Dijkstra's](screenshots/iteration%203/T13_dijkstras_after_5_clicks.png).

**T14 recheck: Step Back, with the panel (Dijkstra's).** The first and last screenshots match pixel for pixel, panel included.

| Step 8 on the way forward | After 10 forward (Step 11) | Step 8 after 3 Step Backs |
|---|---|---|
| <img src="screenshots/iteration%203/T14_dijkstras_step7_on_the_way_forward.png" width="220"> | <img src="screenshots/iteration%203/T14_dijkstras_after_10_forward.png" width="220"> | <img src="screenshots/iteration%203/T14_dijkstras_step7_after_3_step_backs.png" width="220"> |

The same three screenshots for BFS: [on the way forward](screenshots/iteration%203/T14_bfs_step7_on_the_way_forward.png), [after 10 forward](screenshots/iteration%203/T14_bfs_after_10_forward.png), [after 3 Step Backs](screenshots/iteration%203/T14_bfs_step7_after_3_step_backs.png). These also match pixel for pixel.

### 3.7 Still to do

- Run T10 once its test plan row is added.
- ~~Add Dijkstra's to the GUI, so it can be chosen and replayed on screen 2.~~ Done in part 6.

## Iteration 4: A* (in progress)

**Started:** Thursday 24 December 2026
**Aim:** Add A*, which uses a heuristic to guess how far each node is from the end, starting with the heuristic itself.

### 4.1 What was built

| # | Part | Files | Commit |
|---|---|---|---|
| 2 | The heuristic: `manhattanDistance`, and an `AStar` class with `heuristicMap` and `heuristic(node, end)`, which stores each node's h the first time it is worked out | `algorithms.py`, `tests/test_heuristic.py` | 9f27828 |
| 2 | Evidence for the heuristic: a terminal script for the three checks in the plan, and a screenshot of it | `tests/terminal_heuristic.py`, `screenshots/iteration 4/` | 606362d |
| 2 | Design change: `AStar` now inherits from `Dijkstra` instead of straight from `Algorithm`. `Dijkstra` has a `heuristic` method that returns 0 and uses f = g + h as the priority; `AStar` only overrides `heuristic` (see 4.3) | `algorithms.py`, `tests/test_heuristic.py` | ae2e396 |
| 4 | Queue snapshot for A*: entries are `(node, g, h, f)` with all three filled in; an entry is out of date if its node has been expanded or its priority is higher than g + h. Already done by the design change, so only a comment changed in the code; the rest is new tests, a terminal script and a screenshot | `algorithms.py`, `tests/test_astar_snapshot.py`, `tests/terminal_astar_snapshot.py`, `screenshots/iteration 4/` | 437afdf |
| 5 | A* tested before the GUI: the paper grid against the hand trace, T7 in the terminal, never more nodes expanded than Dijkstra's, f = g at the end node, no path, no duplicates. No code change was needed, only new tests, two terminal scripts and two screenshots | `tests/test_astar.py`, `tests/terminal_astar_paper_grid.py`, `tests/terminal_t7.py`, `screenshots/iteration 4/` | f7552dc |
| 6 | GUI: A* added to the algorithm dropdown, so the panel's h and f columns fill in by themselves; a key above the panel's table explains g, h and f | `controller.py`, `visualiser.py`, `tests/test_astar_gui.py`, `tests/test_algorithm_menu.py`, `tests/test_state_panel.py`, `screenshots/iteration 4/` | c2c57e1 |
| 7 | Wrap-up: T7, T8 and T9 (with A*) run in the real window. T8 failed, and a further test on mazes with dead ends shows why | `tests/test_t8_maze.py`, `tests/terminal_t8.py`, `screenshots/iteration 4/`, `development_log.md` | ba3e1cd |

### 4.2 How the main parts work

- **The heuristic (part 2).** `manhattanDistance(a, b)` returns `|x₁ − x₂| + |y₁ − y₂|`: the number of up, down, left and right moves between two cells if there were no walls.
  - **Why Manhattan distance.** The grid only allows moves up, down, left and right, and every move costs at least 1. So the real cost from a node to the end can never be less than this, which means A* will still find the cheapest path.
  - **Whole numbers.** The positions are whole numbers, so h is always a whole number, and unlike `costArray` it is never infinity.
- **The cache.** `heuristicMap` is a dictionary from each node to its h value, as in the data dictionary. It is set up in `Dijkstra.__init__`, so `AStar` gets it by inheritance (see 4.3).
  - `heuristic(node, end)` first checks whether the node is already in `heuristicMap`. If it is, the stored value is returned. If not, the Manhattan distance is worked out, stored and then returned.
  ```python
  def heuristic(self, node, end):
      if node not in self.heuristicMap:
          self.heuristicMap[node] = manhattanDistance(node, end)
      return self.heuristicMap[node]
  ```
  - **Why it must be emptied each run.** The stored values only hold for one end node. If the end is moved between runs, the old values would be wrong. `heuristicMap` starts empty, and `run` empties it again at the start of every run, like the other dictionaries.
- **One `run` for both algorithms.** After the design change in 4.3, `Dijkstra.run` uses f = g + h as the priority, where h comes from `self.heuristic(node, self.end)`.
  - For a `Dijkstra` object, h is 0, so f = g and it behaves exactly as in iteration 3.
  - For an `AStar` object, Python uses `AStar`'s `heuristic` instead, so h is the Manhattan distance and nodes nearer the end come out sooner. Nothing else in `run` changes.
  - **Out-of-date entries.** An entry is now out of date if its priority is higher than the node's current f, not its current g. For Dijkstra's these are the same thing, because h is 0.
  - **Snapshot entries** are `(node, g, h, f)` with the real h and f, so the internal state panel will show them for A* without any change.
  - `AStar.name` is "A*". It is not in the algorithm dropdown yet.
- **Queue snapshot for A* (part 4).** Each entry is `(node, g, h, f)`, with all three values filled in: g from `cost`, h from `heuristic`, and f = g + h, which is the entry's priority.
  - **Out-of-date entries.** An entry is left out if its node has already been expanded, or if its priority is higher than that node's current g + h. The rest are sorted, with ties in push order, and the first 20 are shown. `queueSize` counts the entries left after the out-of-date ones are removed.
  - **No code change was needed.** The design change in 4.3 had already made `validEntries` compare with `self.f(node)`, which is g + h, and made `recordQueueStep` record the real h and f. Only the comment in `validEntries` was changed, to say "g + h" as the plan does.
  - **Why this matters more for A* than for Dijkstra's.** With Dijkstra's, a node's cost could never improve after it was first pushed, because every way into a cell costs the same and nodes come out in order of g. So out-of-date entries only appeared in the tests where they were pushed on purpose. A* takes nodes out in order of f, not g, so it can reach a node first by a dearer route and later find a cheaper one. This happened in 47 of 200 random grids that were tried.
  - **A small example.** On a 5×5 grid with start (1, 3), end (2, 2), a wall at (2, 3) and a weight at (1, 2), node (1, 1) is first found through the weight at step 6, with g = 6, h = 2, f = 8. At step 9 it is found again through (0, 1), with g = 4, f = 6. The heap now holds both entries, but the snapshot shows (1, 1) once, with the new values, and `queueSize` is 5 although the heap holds 6 (see 4.7).
- **Why A* never expands more nodes than Dijkstra's (part 5).** Let C be the cost of the cheapest path.
  - Dijkstra's takes nodes out in order of g, so it expands every reachable node with g less than C before it reaches the end.
  - A* only expands a node if its f = g + h is at most C. The Manhattan distance never overestimates, and it is only 0 at the end itself, so every other node A* expands has g less than C.
  - So every node A* expands is also expanded by Dijkstra's, which is a stronger result than just "fewer or the same". The tests check this, as well as the counts.
  - When there is no path, both expand every node the start can reach, so they expand the same number.
- **A* in the GUI (part 6).**
  - **Dropdown.** `controller.py` now has `ALGORITHMS = {BFS.name: BFS, Dijkstra.name: Dijkstra, AStar.name: AStar}`. That one line puts "A*" in the dropdown, after BFS and Dijkstra's, and makes Run create an `AStar` when it is selected. Nothing in `visualiser.py` had to change for this, as planned in iteration 3.
  - **h and f.** The panel's h and f columns already existed from iteration 3, and A*'s snapshot already records the real h and f (part 4), so they fill in by themselves. For example, step 1 of the paper grid shows (0, 0) 1 4 5, (0, 2) 1 4 5 and (1, 1) 5 2 7.
  - **Key.** A label inside the panel, between "Queue (next out at the top)" and the table, explains the column headings:
    ```
    g = cost so far
    h = estimate to end
    f = g + h
    ```
    The words come from `STATE_KEY` in `visualiser.py`. This is for users such as Arabella who may not know the terms, and supports NFR1 (usable without instructions). It is shown for every algorithm, because the headings are the same for all three.
  - **Why three lines, not one.** On one line ("g = cost so far · h = estimate to end · f = g + h") the key is wider than the four columns of the table, so it would have made the whole panel wider and taken space from the grid. Each line on its own is narrower than the table, at normal and at double screen scaling.

### 4.3 Design change: AStar inherits from Dijkstra's

**What the design said.** Section 6 of the design says "BFS, Dijkstra and AStar all inherit from an abstract Algorithm class". Figure 5, the class diagram, shows three inheritance arrows going up to `Algorithm`, one each from `BFS`, `Dijkstra` and `AStar`, with the `heuristic` method on `AStar` only.

**What was changed.** `AStar` is now a subclass of `Dijkstra`, which is still a subclass of `Algorithm`. `Dijkstra` has a `heuristic` method that always returns 0, and `AStar` only overrides that one method.

**Why.** A* is the same algorithm as Dijkstra's, except that the priority is f = g + h instead of g. Following the design exactly would have meant copying all of `Dijkstra.run`, `validEntries` and `recordQueueStep` into `AStar` and changing a few lines in each. Two copies of the same code would have to be kept the same by hand, and a fix made in one could easily be missed in the other. With the change:
- **There is no duplicated code.** `AStar` is a few lines long, and `run` is shared.
- **It is a clear example of inheritance and polymorphism.** `run` calls `self.heuristic(...)` without knowing which class it belongs to, and Python picks the right version: 0 for Dijkstra's, the Manhattan distance for A*.
- **The rest of the design still holds.** All three algorithms are still subclasses of `Algorithm`, with the same `run(grid)` and `reconstructPath`, so the Controller and Visualiser still don't need to know which one is running.

**Before** (part 2): `AStar` came straight from `Algorithm`, and `Dijkstra` had no heuristic.
```python
class AStar(Algorithm):
    name = "A*"

    def __init__(self):
        super().__init__()
        self.heuristicMap = {}

    def heuristic(self, node, end):
        ...
```
```python
# in Dijkstra.run
priorityQueue.push(start, 0)
...
priorityQueue.push(neighbour, newCost)
```

**After:** `Dijkstra` has the heuristic, and the priority is f.
```python
class Dijkstra(Algorithm):
    def __init__(self):
        super().__init__()
        self.heuristicMap = {}
        self.end = None  # set by run

    def heuristic(self, node, end):
        return 0

    def f(self, node):
        return self.cost[node] + self.heuristic(node, self.end)
```
```python
# in Dijkstra.run
self.end = end
self.heuristicMap = {}
priorityQueue.push(start, self.f(start))
...
priorityQueue.push(neighbour, self.f(neighbour))
```
```python
class AStar(Dijkstra):
    name = "A*"

    def heuristic(self, node, end):
        if node not in self.heuristicMap:
            self.heuristicMap[node] = manhattanDistance(node, end)
        return self.heuristicMap[node]
```
- `validEntries` now checks `priority > self.f(node)` instead of `priority > self.cost[node]`.
- `recordQueueStep` records `(node, g, h, f)` using the real h, instead of always `(node, g, 0, g)`.

**A problem found while making the change.** Five Dijkstra's tests failed at first, because `self.end` was only set inside `run` (problem 2 in 4.4).

**Checking nothing broke.** All 137 Dijkstra's tests from iteration 3 passed unchanged after the change, including the hand trace of the paper grid, so Dijkstra's still behaves exactly as before.

**Figure 5 needs updating** (see 4.8): the arrow from `AStar` should go to `Dijkstra` instead of `Algorithm`, and `Dijkstra` should show `heuristic()` (returning 0) and `heuristicMap`. Section 6's sentence should also say that AStar inherits from Dijkstra's.

### 4.4 Problems found and fixed

| # | Where | What happened | Why | Change | Result |
|---|---|---|---|---|---|
| 1 | Data dictionary (design) | The data type of `heuristicMap` was given as `Dictionary<Node, Float>` | Manhattan distances on the grid are always whole numbers, and unlike `costArray` they never need to be infinity, so a float is never stored | The type should be `Dictionary<Node, Integer>`, so the data dictionary matches what the code stores. A test checks that h is an `int` | The design document still needs changing (see 4.8) |
| 2 | Design change: 5 Dijkstra's tests on `validEntries` | **Failed**: `AttributeError: 'Dijkstra' object has no attribute 'end'` | `self.end` was only set inside `run`, but these tests fill in `expanded` and `cost` by hand and call `validEntries` on a `Dijkstra` that has never been run. `validEntries` now calls `self.f(node)`, which needs `self.end` | `__init__` sets `self.end = None`, so the attribute always exists. Dijkstra's `heuristic` never uses `end`, so `None` is fine there | All 137 Dijkstra's tests pass |
| 3 | Part 2 evidence: terminal screenshot | A thin strip of whatever was behind the console appeared down the right-hand edge | `GetWindowRect` includes the invisible border Windows 11 puts round a window for resizing, so the area grabbed was a little bigger than the window | The area is taken from the window's visible frame instead (`DwmGetWindowAttribute` with `DWMWA_EXTENDED_FRAME_BOUNDS`) | Only the console is in the screenshot |
| 4 | Part 4 evidence: terminal screenshot | The console window was taller than the space above the taskbar and ran off the left edge of the screen, so part of the output was cut off | The window opens wherever Windows places it, and the output needed 38 lines | The window is moved to the top left of the screen before the screenshot | All of the output is in the screenshot |
| 5 | Part 4 evidence: terminal screenshot | The screenshot showed a different window instead of the console | The screenshot copied that part of the screen, and Windows didn't bring the console in front of the window that was already there | The image was deleted without being used. The console is now captured with `PrintWindow`, which makes the window draw itself into an image, so other windows can't appear in it | The screenshot shows only the console |
| 6 | Part 4: looking for a small grid with an out-of-date entry | **Error**: `ValueError: Width must be between 5 and 100` | The search tried 4×3 grids, which `Grid` doesn't allow | 5×5 grids were searched instead | The 5×5 grid used in the tests and the screenshot was found |
| 7 | Part 5: step 4 rejected update test | **Failed**: `KeyError` on a `Node` | The test built a second copy of the paper grid to look up (1, 1), so the node it asked about was not one A* had seen. The algorithm was right; the test was wrong | The test keeps the grid A* ran on and looks (1, 1) up in that | Passes |
| 8 | Part 5 tests against broken versions | `newCost < cost[neighbour]` changed to `<=` **passed** all of `tests/test_astar.py` | In the step 4 example the new cost is 7 and the old one 5, so `<` and `<=` give the same answer. The difference only shows when a node is reached a second time at exactly the same cost: with `<=` it would be pushed again and shown twice in the queue | A test on an open 6×6 grid, where (1, 1) can be reached from two sides with g = 2, checks that no node is pushed twice and none is shown twice | Fails with `<=`, passes with `<` |
| 9 | Part 5 terminal scripts | The columns of the paper grid, the grid names in T7 and the T7 table did not line up. In T7, a weighted cell on a path was drawn as a path cell, so grid A looked as if 12 moves should cost 12, not 16 | The headings were spaced by hand, and the path marks are drawn over the cell type | Headings worked out from the column widths; a line added to the T7 key explaining that weighted cells on a path are drawn as path cells | Lined up and explained in the screenshots |
| 10 | Part 6: three new GUI tests | **Failed**: `AttributeError: 'Visualiser' object has no attribute 'finalPath'` (twice) and `'Controller' object has no attribute 'screen'` | The tests were written using the wrong attribute names. The path shown on screen 2 is `visualiser.path` (`finalPath` belongs to the algorithm), and the screen number is `controller.currentScreen` | The tests use `visualiser.path` and `controller.currentScreen`. The algorithm was right; the tests were wrong | All 17 pass |
| 11 | Part 6 evidence: dropdown screenshot | A strip of whatever was behind the app showed along the bottom of the screenshot | The area grabbed was made taller in case the open list hung below the window, but the list fits inside the window | The screenshot was cropped to the bottom of the window, and the uncropped one deleted | Only the app is in the screenshot |
| 12 | Part 7 write-up: the explanation of maze 18 in 4.6 | The first explanation of why A* saved nothing on maze 18 said its dead ends lay between the start and the end, so h couldn't rule them out | This was a guess, written without checking what the algorithms actually did on that maze | The program was run on maze 18 and the visited nodes counted: all three visited only the 45 cells on the path, so they never went into a dead end at all. The explanation in 4.6 was rewritten to say this | The explanation matches what the program does |

**Problem 1 is a mistake in the design.** Problem 2 was a real error in the code, caught by the existing tests. Problems 3 to 5 were in how the evidence screenshots were taken, not in the program. Problem 6 was in a search script, not the program; the `Grid` validation from iteration 1 rejected the size as it should. Problems 7 and 8 were in the tests: in 7 the test was wrong, and in 8 a test was missing. Problem 9 was in the layout of the terminal output. Problem 10 was in the tests, and 11 in taking a screenshot. Problem 12 was in an explanation in this log, not in the program.

**2. `self.end` before `run` (`algorithms.py`).**
```python
# Before: self.end only existed once run had started
class Dijkstra(Algorithm):
    def __init__(self):
        super().__init__()
        self.heuristicMap = {}

# After
class Dijkstra(Algorithm):
    def __init__(self):
        super().__init__()
        self.heuristicMap = {}
        self.end = None  # set by run
```

**7. Rejected update test (`tests/test_astar.py`).**
```python
# Before: paperGrid() makes a new grid, so its (1, 1) is a different Node
steps, path = astar.run(paperGrid())
...
assert astar.cost[paperGrid().getNode(1, 1)] is not None

# After: the same grid A* ran on
grid = paperGrid()
steps, path = astar.run(grid)
...
assert astar.cost[grid.getNode(1, 1)] == 5
```

**8. Equal cost is not an improvement (`tests/test_astar.py`).** New test:
```python
def test_a_route_that_costs_the_same_is_not_pushed_again(monkeypatch):
    ...
    grid = makeGrid(6, 6, (0, 0), (5, 5))
    ...
    pushed = [position for position, priority in RecordingQueue.pushes]
    assert len(pushed) == len(set(pushed))
```

**3 to 5. Taking the terminal screenshots.**
```python
# Before: copies the part of the screen where the window should be
r = wintypes.RECT()
user32.GetWindowRect(hwnd, ctypes.byref(r))
ImageGrab.grab((r.left, r.top, r.right, r.bottom))

# After: the window is moved into view and draws itself, then the image is
# cropped to its visible frame
user32.SetWindowPos(hwnd, 0, 40, 20, 0, 0, SWP_NOSIZE | SWP_NOZORDER)
user32.PrintWindow(hwnd, memoryDC, PW_RENDERFULLCONTENT)
dwmapi.DwmGetWindowAttribute(hwnd, DWMWA_EXTENDED_FRAME_BOUNDS, ctypes.byref(frame), ctypes.sizeof(frame))
```

### 4.5 Testing

**Automated tests: 868, all passing** (`py -m pytest`), including 82 in `tests/test_heuristic.py`, 57 in `tests/test_astar_snapshot.py`, 154 in `tests/test_astar.py`, 17 in `tests/test_astar_gui.py` and 9 in `tests/test_t8_maze.py`.

**The heuristic (15 tests).** The three asked for in the plan are the first three in the table.

| Test | Checks |
|---|---|
| h of the end node | `heuristic(end, end)` is 0 |
| 3 across and 2 down | A node at (5, 4) with the end at (2, 2) has h = 5 |
| Same node twice | After the first call the node is in `heuristicMap` with the value 5; the second call gives the same value, and the distance was only worked out once. This is checked by swapping `manhattanDistance` for a version that counts its calls |
| Every direction | With the end at (5, 5), the four nodes 3 across and 2 down or up, on either side, all have h = 5 |
| Order of the nodes | `manhattanDistance(a, b)` equals `manhattanDistance(b, a)` |
| Walls ignored | A full wall between two cells doesn't change the distance (9) |
| Whole number | h from (0, 0) to (9, 9) is 18, stored as an `int` |
| Stored value returned | A value already in `heuristicMap` is returned as it is |
| Whole grid | Asking for every node of a 10×10 grid three times gives the right h each time, with only 100 calculations |
| Starts empty | A new `AStar` has an empty `heuristicMap`, and each `AStar` has its own |
| Basics | `AStar` is a subclass of `Algorithm` named "A*" |

**The design change (67 tests).** Added in 4.3.

| Test | Checks |
|---|---|
| Inherits from Dijkstra's | The order Python looks up methods in is `AStar`, `Dijkstra`, `Algorithm` |
| Only overrides `heuristic` | The only method `AStar` defines is `heuristic`; its `run` is `Dijkstra.run` |
| Dijkstra's heuristic | Always 0, and `heuristicMap` stays empty |
| Polymorphism | The same call, `heuristic((5, 4), (2, 2))`, gives 0 for Dijkstra's and 5 for A* |
| As cheap as Dijkstra's | On 30 random grids with walls and weights, A*'s path is valid and costs the same as Dijkstra's, or both find no path |
| Fewer nodes expanded | On an open 20×20 grid from (2, 10) to (17, 10), both paths cost 15, but A* expands 16 nodes and Dijkstra's expands 251 |
| A* snapshot | On 30 random grids, every entry has h equal to the Manhattan distance and f = g + h, the entries are in order of f, and the first entry is always the node expanded next |
| Dijkstra's snapshot | h is still 0 and f = g |
| End moved | After running, moving the end and running again, every stored h is the distance to the new end |

**In the terminal.** `py tests/terminal_heuristic.py` runs the three checks from the plan on an 8×6 grid with the end at (2, 2) and prints PASS or FAIL for each. It then prints h for every node, so the pattern can be checked by eye: h goes up by 1 for each step away from the end, in any direction, and walls would make no difference. All three checks pass (see 4.7).

**Checking the tests against broken versions.** The tests were run against copies of the heuristic, each with one line broken. Every one was caught.

| Broken version | Tests failed |
|---|---|
| `abs()` removed: `(a.x - b.x) + (a.y - b.y)` | 7 |
| Only the x difference counted | 9 |
| No cache: works out the distance every time | 3 |
| Cache filled but the distance still worked out every time | 3 |

The same was done for the design change, running the whole test suite each time. Every one was caught.

| Broken version | Tests failed |
|---|---|
| `AStar` inherits from `Algorithm` again | 77 |
| Dijkstra's `heuristic` returns 1 instead of 0 | 8 |
| `f` ignores h (`return self.cost[node]`) | 32 |
| Neighbours pushed with g instead of f | 31 |
| Start pushed with 0 instead of f | 1 |
| `validEntries` compares with g instead of f | 30 |
| Snapshot always records h as 0 | 30 |
| `run` doesn't empty `heuristicMap` | 1 |

**The queue snapshot for A* (57 tests, part 4).** In `tests/test_astar_snapshot.py`.

| Test | Checks |
|---|---|
| Entry equal to g + h kept | (5, 5) with g = 3, h = 8 and priority 11 is kept. Comparing with g alone, as Dijkstra's used to, would wrongly remove it |
| Entry dearer than g + h removed | (5, 5) pushed with f = 15, then with f = 11 after its g drops to 3: only the 11 is kept |
| Expanded node removed | An entry for an expanded node is left out |
| Order of f, not g | (0, 0) has the lowest g but f = 19, so it comes last; two entries with f = 6 stay in push order |
| All three values filled in | On 30 random grids, g, h and f are never `None`, are whole numbers, h is the Manhattan distance and f = g + h |
| Small grid | On the 5×5 grid above, steps 6 and 9 show exactly the expected entries and `queueSize` 5; (1, 1) is shown once at step 9 with f = 6, while the old f = 8 copy is still in the heap |
| `queueSize` on random grids | On 60 random grids, at every step `queueSize` equals the number of different nodes still waiting in the heap, and no node is shown twice. The test also checks that it really met out-of-date entries for nodes not yet expanded |
| Extra dearer copies | With a copy of every entry pushed 10 more, or 1 more, every snapshot, `queueSize` and path match a normal run (10 random grids each) |
| Capped at 20 | On a 40×40 grid the queue grows past 20, but the snapshot never holds more than 20 |

**In the terminal.** `py tests/terminal_astar_snapshot.py` runs A* on the small grid and prints, for steps 6 and 9, the raw heap with out-of-date entries marked, then the snapshot that is shown, with PASS next to each entry where f = g + h (see 4.7).

The snapshot tests were also run against broken versions of the code. Every one was caught.

| Broken version | Tests failed |
|---|---|
| Compares with g instead of g + h | 7 |
| Out-of-date check removed (only expanded nodes left out) | 31 |
| Expanded check removed | 1 |
| Not sorted | 21 |
| h recorded as `None` | 31 |
| f recorded as `None` | 31 |
| `queueSize` is the raw heap length | 22 |

**A* tested before the GUI (154 tests, part 5).** In `tests/test_astar.py`. All positions are (x, y), the same as the A* hand trace.

| Area | Checks |
|---|---|
| Paper grid | Same 7 steps as the hand trace: the node expanded with its g, h and f, the nodes pushed, the queue afterwards with g, h and f, and `queueSize`. Same path, (0,1) → (0,0) → (1,0) → (2,0) → (3,0) → (3,1), costing 5. 7 nodes expanded against 11 for Dijkstra's |
| Step 3 tie | (1, 1) and (0, 3) both have f = 7; (1, 1) was pushed first, in step 1, so it is ahead of (0, 3) |
| Step 4 rejected update | Expanding (1, 0) checks (1, 1): 2 + 5 = 7 is not less than 5, so (1, 1) is not in step 4's `newFrontier`, it was only ever pushed once (in step 1, with f = 7), and its cost stays 5 |
| Equal cost | On an open grid, a node reached a second time at the same cost is not pushed again, and no node is shown twice in the queue (problem 8) |
| T7 | On the 5 T7 grids (below), A*'s path is valid and costs the same as Dijkstra's. Every grid has walls and weighted cells. On grid E the two routes are different but both cost 14 |
| Same cost on random grids | On 100 random grids with walls and weights, A* and Dijkstra's both find a path or both don't, and the costs are equal |
| Fewer or the same | On the paper grid, the 5 T7 grids, 100 random grids and a 30×30 grid, A* never expands more nodes than Dijkstra's, and every node A* expands is also expanded by Dijkstra's. With no path, both expand all 50 reachable cells |
| At the end node | On 30 random grids, the last step expands the end; in the step before, the end is at the front of the queue with h = 0 and f = g = the path cost. On the paper grid it is shown as (3, 1) 5+0=5 |
| No path | A walled-in start gives an empty path, one step, an empty frontier and an empty queue, without crashing. A walled-in end gives an empty path after expanding every other reachable cell |
| No duplicates | No node is `currentNode` twice: on all the grids above, and on 20 random grids with dearer copies of every entry pushed on purpose (10 more and 1 more) |
| Other | Running twice gives the hand trace both times; running doesn't change the grid |

**T7 test data.** `#` is a wall, `5` a weighted cell, `S` the start and `E` the end.

```
Grid A      Grid B      Grid C      Grid D      Grid E
S.5.....    ....#...    S...5...    ..5..5..    S.......
.5#.5#..    .S5.#.5.    ###.5.#.    S#5##5#.    .555555.
.5#.5#..    ..5.#.5.    ....5.#.    .#5..5#.    .5....5.
..#.....    ..5...5.    .####.#.    .#.#5.#.    .5.##.5.
.5555#..    ..5.#.5E    ......#.    ...#.5.E    .5.#E.5.
.....#.E    ....#...    .55555.E    .5...5..    ...#....
```

**In the terminal.**
- `py tests/terminal_astar_paper_grid.py` prints each step of A* on the paper grid in the same form as the hand trace, with "MATCHES the hand trace" under each step, then the path, its cost and the number of nodes expanded. It ends with PASS.
- `py tests/terminal_t7.py` runs A* and Dijkstra's on the 5 T7 grids and draws both paths on each grid. A table gives each algorithm's cost, moves and nodes expanded, and whether the routes are the same. Every grid passes, and it ends with "T7 PASS" (see 4.7).

The part 5 tests were also run against broken versions of the code. Every one was caught, the second only after the test for problem 8 was added.

| Broken version | Tests failed |
|---|---|
| Ties go to the newest entry instead of the oldest | 3 |
| `newCost <= cost[neighbour]` instead of `<` | 0 at first, 1 after problem 8 was fixed |
| Heuristic doubled, so it can overestimate | 17 |
| Out-of-date entries not skipped | 3 |
| Doesn't stop when the end is expanded | 10 |
| h always 0, so A* is the same as Dijkstra's | 7 |
| Weights ignored (every move costs 1) | 42 |

**A* in the GUI (part 6).** 17 new tests in `tests/test_astar_gui.py`, and 3 existing tests in `tests/test_state_panel.py` now also run with A*.

| Test | Checks |
|---|---|
| Dropdown | Offers BFS, Dijkstra's and A*, in that order, and is wide enough for every name. This replaces the iteration 3 test that expected only BFS and Dijkstra's |
| Run uses A* | Choosing A* and pressing Run gives the same steps and path as `AStar().run`, and the metrics say "Algorithm: A*" |
| Against Dijkstra's | On the dropdown test grid, A* costs 11, the same as Dijkstra's, and takes fewer steps |
| Stop | A* stays selected after Stop |
| Paper grid in the panel | At every one of the 7 steps, the panel's rows match the A* hand trace, with g, h and f filled in. Step 1 shows (0, 0) 1 4 5, (0, 2) 1 4 5, (1, 1) 5 2 7 |
| Step Back | After 5 Step Forwards and 2 Step Backs, the panel shows step 4's queue again |
| f = g + h | On every row of every step of a run, f equals g + h |
| Key | Reads "g = cost so far", "h = estimate to end", "f = g + h", left-aligned, inside the panel just above the table |
| Key width | Each line is narrower than the table, at normal and double scaling, so the key doesn't widen the panel |
| Key shown | Shown on screen 2 for BFS, Dijkstra's and A*; hidden with the panel on screen 1 |
| Existing panel tests with A* | The big-queue test (20 rows and "and N more"), the test that the panel follows every way the step changes, and the step-back-to-the-start test |

**Checking the tests against broken versions.** Every one was caught by the whole test suite.

| Broken version | Tests failed |
|---|---|
| A* left out of `ALGORITHMS` | 13 |
| "A*" in the dropdown runs Dijkstra's | 6 |
| Key not packed | 4 |
| Key on one line | 4 |
| Key centred | 1 |
| Key below the table | 1 |

**In the real window (16 checks, all passing).** Using real mouse clicks on the dropdown, Run, Step Forward, Step Back and Stop, on the paper grid drawn by clicking the canvas:
- The open dropdown lists BFS, Dijkstra's and A*, and clicking A* selects it.
- Run goes to screen 2 with "Algorithm: A*" in the metrics.
- The key is shown above the table, reads g, h and f correctly, and is no wider than the table.
- Step 1, step 3 (after two Step Forward clicks) and step 7 match the hand trace in the panel. At step 3, (1, 1) is above (0, 3), both with f = 7.
- The path is (0,1) → (0,0) → (1,0) → (2,0) → (3,0) → (3,1), costing 5.
- Step Back shows step 6 again.
- Stop goes back to screen 1 with A* still selected, and the panel and key are hidden.

The iteration 2 checks (36), the dropdown checks (10), the state panel checks (8) and the iteration 3 wrap-up (7) were all run again and still pass.

**T8 and the mazes (9 tests, part 7).** In `tests/test_t8_maze.py`. These record the T8 finding in 4.6 so it can be checked again later.

| Test | Checks |
|---|---|
| Single corridor | The T8 maze has 127 open cells; every one has one or two open neighbours, and only the start and the end have one. So there are no branches and no dead ends |
| T8 finding | BFS, Dijkstra's and A* all visit 127 nodes and find the same path of 126 moves |
| Up to the end | With the end at three different places along the corridor, all three visit exactly the cells from the start to the end, and no more |
| Dead-end mazes | 20 mazes with dead ends each have a path from corner to corner. On every one, A* visits no more nodes than Dijkstra's and BFS, which visit the same number. In total BFS and Dijkstra's visit 1,730 and A* 1,532. A* visits fewer on 19 of the 20; maze 18 is the exception |
| Maze 5 | BFS 96, Dijkstra's 96, A* 71 |

### 4.6 Wrap-up tests

**Test plan results.** All run in the real window, drawing the grids by clicking the canvas and using the actual buttons and the algorithm dropdown. Grid positions are (x, y).

| No. | Test description / purpose | Test data (input) | Expected outcome | SC | Actual outcome | Pass / Fail |
|---|---|---|---|---|---|---|
| T7 | A*'s path costs the same as Dijkstra's | The 5 T7 grids from part 5 (8×6, with walls and weighted cells; see 4.5), each run with Dijkstra's and then A* | A*'s path cost equals Dijkstra's every time; the route itself can differ where there are ties | – | Costs equal on all 5: A 16 and 16, B 13 and 13, C 16 and 16, D 16 and 16, E 14 and 14. A* visited fewer nodes on every grid (36 against 41, 32 against 37, 23 against 32, 24 against 33, 35 against 41). On grid E the routes differ: A* crosses the row of weights at x = 4, Dijkstra's at x = 5. Also passed in the terminal in part 5 | Pass |
| T8 | A* visits fewer nodes than BFS and Dijkstra's in a maze | 15×15 maze with a single narrow corridor, one cell wide, winding left and right down the grid (every odd row is a wall with one gap, at alternate ends). Start (0, 0), end (0, 14). Run with BFS, Dijkstra's and A* | A* visits fewer nodes than BFS and Dijkstra's | – | All three: "Nodes visited: 127", "Step 127 of 127", the same path of 126 moves, costing 126. 127 is every open cell in the maze. A* did **not** visit fewer nodes | **Fail** |
| T9 (A*) | Walled-in start, now with A* | 20×20; start (5,10) with walls on all four sides; end (15,10); A* chosen; Run, then Play | Empty path, a "no path found" message, no crash or hang | – | Status "Finished – no path found", "Step 1 of 1", "Frontier size: 0", empty path, empty internal state panel. Play did nothing (no timer started). No crash or hang | Pass |
| T11 | *Not run yet: the test plan row is needed* | | | | | |

**Why T8 failed.** The program is working correctly; the expected outcome was wrong for this kind of maze.
- **There is only one way through.** In a single corridor with no branches, the only path from the start to the end goes through every cell between them. Any algorithm that finds the path has to visit all of those cells, so none of them can visit fewer than the others.
- **The heuristic has nothing to choose between.** A* saves work by using h to put off nodes that lead away from the end. In the corridor, each node has only one unvisited neighbour, so the queue never holds more than one node (`Frontier size` is 0 or 1 at every step). There is never a second option for A* to put off.
- **The heuristic is often wrong here, but it doesn't matter.** Half the corridor runs away from the end (for example, the top row runs to x = 14 while the end is at x = 0), so h goes up as A* moves along it. A* still has to follow it, because it is the only way.
- **BFS and Dijkstra's behave the same too.** There are no weights, so every move costs 1, and with only one way through all three take the nodes in exactly the same order.
- **The tests confirm it** for other positions of the end: wherever the end is along the corridor, all three visit exactly the cells from the start to the end (4.5).

**Further test: where A* does save work.** To see what makes the difference, the three algorithms were also run on 20 mazes with dead ends (15×15, corner to corner), made by a random depth-first search. These still have only one route between any two cells, but there are many wrong turns.
- A* visited no more nodes than BFS and Dijkstra's on any of them, and fewer on 19 of the 20. In total: BFS 1,730, Dijkstra's 1,730, A* 1,532, about 11% fewer.
- The biggest saving was maze 5: 96 nodes for Dijkstra's against 71 for A*, 26% fewer, with the same path costing 60. The screenshots in 4.7 show Dijkstra's exploring the dead ends along the top and right of the maze, which A* mostly skips because they lead away from the end.
- Maze 18 had no saving at all (45, 45, 45). All three visited only the 45 cells on the path itself: none of them went into a dead end before reaching the end, so there was nothing for A* to save. For these algorithms, it behaves like the single corridor.
- On an open 20×20 grid, A* visited 16 nodes against 251 for Dijkstra's (part 5).

**What this means for the evaluation.** A* only visits fewer nodes when there are choices, and some of them lead away from the end, so the heuristic can rule them out. The more open the grid, the bigger the saving: about 94% on an open grid, about 11% on mazes with dead ends, and none at all in a single corridor. T8's expected outcome assumed A* is always faster in a maze, which is not true. A better version of T8 would use a maze with dead ends or a more open grid, and expect A* to visit **no more** nodes than the others, and fewer when there are wrong turns.

**Notes:**
- **T7 test data** is the same 5 grids used in the terminal in part 5, drawn by clicking the canvas this time.
- **T9 with A*** used the same grid as in iterations 2 and 3.
- **Other checks run at the same time.** The 36 iteration 2 checks, the 10 dropdown checks, the 8 state panel checks, the 7 iteration 3 wrap-up checks and the 16 A* GUI checks from part 6 were all run in the real window again, and all passed. The automated suite has 868 tests, all passing.

### 4.7 Evidence

All screenshots are in `screenshots/iteration 4/`.

**The heuristic in the terminal.** The three checks from the plan all pass. Check 3 shows the node was in `heuristicMap` after the first call, and the distance was only worked out once. The table under them shows h for every node on the grid, with the end marked E and the node from check 2 in brackets.

<img src="screenshots/iteration%204/heuristic_terminal_checks.png" width="450">

**The A* queue snapshot in the terminal (part 4).** At step 6, (1, 1) is found through the weight with f = 8. At step 9 it is found more cheaply, with f = 6. The raw heap now holds two entries for (1, 1), and the old one is marked out of date because 8 > g + h = 4 + 2. The snapshot shows (1, 1) only once, with g = 4, h = 2, f = 6, every entry has f = g + h, and `queueSize` is 5 although the heap holds 6.

<img src="screenshots/iteration%204/astar_snapshot_out_of_date_entry.png" width="550">

**A* on the paper grid against the hand trace (part 5).** Every step matches the hand trace: the node expanded, the nodes pushed and the queue afterwards, with g, h and f. The path costs 5, and A* expands 7 nodes against 11 for Dijkstra's.

<img src="screenshots/iteration%204/astar_paper_grid_hand_trace.png" width="550">

**T7: A* costs the same as Dijkstra's (part 5).** On all 5 grids with walls and weights the two costs are equal, and A* expands fewer nodes each time. On grid E the routes differ (`a` and `d`) but both cost 14.

<img src="screenshots/iteration%204/T7_astar_and_dijkstras_same_cost.png" width="650">

**A* in the dropdown (part 6).** The open list now has A* after BFS and Dijkstra's.

<img src="screenshots/iteration%204/dropdown_open_with_a_star.png" width="550">

**A* on the paper grid, with the key (part 6).** On the left, step 3: the key above the table explains g, h and f, and the h and f columns are filled in. The rows match the hand trace's queue after step 3, including the tie: (1, 1) and (0, 3) both have f = 7, and (1, 1) is above because it was pushed first. On the right, the finished run: the path (yellow) goes along the top, matching the hand trace, after 7 steps.

| Step 3 of 7 | Finished (step 7 of 7) |
|---|---|
| <img src="screenshots/iteration%204/astar_paper_grid_step3_panel_with_key.png" width="400"> | <img src="screenshots/iteration%204/astar_paper_grid_finished.png" width="400"> |

**T7 in the real window: grid E with Dijkstra's and with A*.** The two routes are different but both cost 14. A* crosses the row of weights one cell earlier, at x = 4, and visits 35 nodes against 41.

| Dijkstra's (cost 14, 41 visited) | A* (cost 14, 35 visited) |
|---|---|
| <img src="screenshots/iteration%204/T7_grid_E_dijkstras.png" width="400"> | <img src="screenshots/iteration%204/T7_grid_E_astar.png" width="400"> |

**T8: the single-corridor maze (failed).** The whole corridor is the path (yellow), so every open cell is visited. Below it are the "Live metrics" bars from the three finished runs, one under the other: BFS, Dijkstra's and A* all visited 127 nodes.

<img src="screenshots/iteration%204/T8_astar_corridor_finished.png" width="400">

<img src="screenshots/iteration%204/T8_metrics_bfs_dijkstras_astar.png" width="600">

**T8 in the terminal, with the further test.** The corridor maze gives 127 for all three. Below it, the 20 mazes with dead ends: A* visits fewer on 19 of them, and 11% fewer in total.

<img src="screenshots/iteration%204/T8_terminal_corridor_and_dead_end_mazes.png" width="650">

**Further test: maze 5, with dead ends.** Dijkstra's (left) visits 96 nodes, going into the dead ends along the top and down the right. A* (right) visits 71 and mostly skips them, because they lead away from the end. Both find the same path, costing 60.

| Dijkstra's (96 visited) | A* (71 visited) |
|---|---|
| <img src="screenshots/iteration%204/maze5_dead_ends_dijkstras.png" width="400"> | <img src="screenshots/iteration%204/maze5_dead_ends_astar.png" width="400"> |

**T9 with A*: walled-in start.**

<img src="screenshots/iteration%204/T9_astar_walled_in_start.png" width="300">

### 4.8 Still to do

- **Change the data type of `heuristicMap`** in the data dictionary from `Dictionary<Node, Float>` to `Dictionary<Node, Integer>` (problem 1 in 4.4).
- **Update Figure 5** (the class diagram) in the design: move the inheritance arrow from `AStar` so it goes to `Dijkstra` instead of `Algorithm`, and add `heuristic()` and `heuristicMap` to `Dijkstra`. Change the sentence in section 6 to match (see 4.3).
- ~~Add A* to the algorithm dropdown.~~ Done in part 6.
- Run T11 once its test plan row is added.
- Use the T8 finding in the evaluation (see 4.6), and consider changing T8's test data or expected outcome in the test plan.

## Iteration 5: metrics (in progress)

**Started:** Sunday 27 December 2026
**Aim:** Work out metrics after each run, store them, and show them on a results screen (screen 3) to compare the algorithms. Then export the comparison to a CSV file, lay screen 3 out as in Figure 3, add the Random Maze button from Section 2.1, and let the user draw walls and weights by clicking and dragging. Finally, polish the program: grey out Run until it can be used, check every status message, and tidy the code.

**What iteration 5 is about, in short.** By the end of iteration 4 the program could run BFS, Dijkstra's and A* and replay them step by step. Nothing stayed afterwards, though: the live metrics disappeared when the user pressed Stop, so there was no way to put the three algorithms side by side. Iteration 5 adds that in four parts, each building on the one before, and then three more: the random maze from Section 2.1, click-and-drag, and polishing:

| Part | What it adds | Main file |
|---|---|---|
| 1 | A `Metrics` class that works out four numbers for one run: nodes visited, path length, path cost and the time taken | `metrics.py` |
| 2 | A dictionary in the controller, `comparisonResults`, that keeps the `Metrics` of each algorithm run on the current grid, and is emptied when the grid is edited | `controller.py` |
| 3 | Screen 3, Results and Comparison, which shows the run's summary, the final grid with the path, and a table comparing every algorithm run on this grid | `visualiser.py`, `controller.py` |
| 4 | An Export Metrics button on screen 3 that saves the comparison table as a CSV file, written by `Metrics.exportCSV()`. Screen 3 is laid out as in Figure 3, with a button panel under the table, and a Try Another Grid button is added. The status bar now wraps long messages | `metrics.py`, `visualiser.py`, `controller.py` |
| 5 | A Random Maze button on screen 1 that builds a maze by recursive backtracking, using a stack. Every maze it makes can be solved | `maze.py`, `visualiser.py`, `controller.py` |
| 6 | Click-and-drag on screen 1: holding the mouse button down and moving paints walls or weights (or removes them) along the way, instead of one click per cell | `controller.py` |
| 7 | Polish: Run is greyed out until the start and end are both placed, the status bar says the right thing at every stage, and the code has docstrings and the data dictionary's names | every program file |

**What now happens when the user runs an algorithm:**
1. **Run** is pressed. The controller calls `Metrics.measure`, which runs the algorithm, times it, and returns the steps, the path and a `Metrics` object (part 1).
2. The `Metrics` object is stored in `comparisonResults` under the algorithm's name, for example `comparisonResults["A*"]` (part 2).
3. The replay plays on screen 2 as before. When it reaches the last step, a **View Results** button appears (part 3).
4. **View Results** opens screen 3: the summary line, the final grid and the comparison table (part 3).
5. **Back to Editor** returns to screen 1 with the grid and `comparisonResults` kept, so the user can run another algorithm and fill in its row (part 3).
6. **Editing the grid** empties `comparisonResults`, because the stored results were for the old grid (part 2).
7. **Export Metrics** on screen 3 saves the comparison table as a CSV file, in a place the user chooses (part 4).
8. **Try Another Grid** on screen 3 returns to screen 1 with a blank grid of the same size and `comparisonResults` emptied, to start a new comparison (part 4).
9. **Random Maze** on screen 1 replaces the grid with a new maze, with the start and end already placed, so Run can be pressed straight away (part 5).
10. **Clicking and dragging** on screen 1 paints walls or weights along the mouse's path, or removes them, depending on what the first click did (part 6).
11. **Run** stays greyed out until both the start and the end are placed, and the status bar always says what to do next (part 7).

How the three screens now connect:

```
             Run                       View Results (last step only)
 Screen 1  ------->  Screen 2 (replay)  ---------------------------->  Screen 3 (results)
 (editing) <-------                                                         |
     ^  ^    Stop                                                           |
     |  +-------------- Back to Editor: grid and results kept --------------+
     |                                                                      |
     +------------- Try Another Grid: grid and results cleared -------------+
```

### 5.1 What was built

| # | Part | Files | Commit |
|---|---|---|---|
| 1 | `Metrics` class: `nodesVisited`, `pathLength`, `pathCost` and `timeElapsed`, worked out after a run, with `run()` timed by `time.perf_counter()` | `metrics.py`, `tests/test_metrics.py`, `tests/terminal_metrics.py`, `screenshots/iteration 5/` | 23ff33f |
| 1 | Metrics tested on a small grid worked out by hand: path cost with weighted cells on the path, length and cost 0 with no path, `nodesVisited` equal to the number of steps, and `timeElapsed` 0 or more | `tests/test_metrics.py`, `tests/terminal_metrics.py`, `screenshots/iteration 5/` | 23ff33f |
| 2 | Storing results for comparison: after each run, that algorithm's `Metrics` is stored in `comparisonResults`, keyed by its name; running it again replaces the entry; editing the grid empties the dictionary (decision table 9.1, A5) | `controller.py`, `tests/test_comparison.py` | 3fa58da |
| 3 | Screen 3, Results and Comparison: a View Results button on the last step of the replay; a summary line; the final grid with the path; a comparison table with one row per algorithm and dashes for those not run; Back to Editor, which keeps the grid and the stored results | `visualiser.py`, `controller.py`, `tests/test_results_screen.py`, `tests/test_controller.py`, `screenshots/iteration 5/` | 9125a21 |
| 4 | Export Metrics (SC9): a button on screen 3, at the top of the button panel, that saves the comparison table to a CSV file chosen in a save dialog. `Metrics.exportCSV()` writes the header row from Section 10, then one row per algorithm run on the current grid. Cancelling does nothing; a file that can't be written, for example because it is open in Excel, shows a message instead of crashing | `metrics.py`, `visualiser.py`, `controller.py`, `tests/test_export.py`, `screenshots/iteration 5/` | 60bd38b |
| 4 | Screen 3 laid out as in Figure 3: the summary line across the top, the grid on the left, and on the right the comparison table with a button panel under it (Export Metrics, Try Another Grid, Back to Editor). Try Another Grid is new: it clears the grid and the stored results and returns to the editor. T17 tested | `visualiser.py`, `controller.py`, `tests/test_results_screen.py`, `tests/test_export.py`, `screenshots/iteration 5/` | 60bd38b |
| 4 | The status bar wraps a long message onto more lines, instead of making the window wider | `visualiser.py`, `tests/test_status_wrap.py`, `screenshots/iteration 5/` | 60bd38b |
| 5 | Random Maze (Section 2.1): a `MazeGenerator` class that builds a maze by recursive backtracking with a stack, and a Random Maze button next to Clear Grid. Every maze can be solved; on an even grid size the last row and column stay walls; the start and end are placed in opposite corners. T20 run | `maze.py`, `visualiser.py`, `controller.py`, `tests/test_maze.py`, `tests/terminal_t20.py`, `screenshots/iteration 5/` | debd405 |
| 6 | Click-and-drag: `<B1-Motion>` bound on the canvas. The drag only acts when the mouse moves into a new cell, and paints rather than toggles, following the first click (walls made → makes walls; a wall removed → removes walls; the same for weights). Ignored in Set Start and Set End modes, and follows decision table 9.1. Cells the mouse jumps over are filled in along a straight line | `controller.py`, `tests/test_drag.py`, `screenshots/iteration 5/` | 20e316f |
| 7 | Run greyed out until the start and end are both placed. **Not in the design** (see 5.2) | `controller.py`, `visualiser.py`, `tests/test_polish.py`, `tests/test_screen2.py` | not yet committed |
| 7 | The status bar checked at every stage: each screen 1 prompt says what is still missing, "Ready" once both are placed, "Press Play" after Run, the finished messages point to View Results, and screen 3 has its own prompt | `controller.py`, `tests/test_polish.py`, `screenshots/iteration 5/` | not yet committed |
| 7 | Code tidied: a docstring for every file, class and function, no debug prints (both checked by tests), and `cost`, `counter` and `path` renamed to the data dictionary's `costArray`, `insertionCounter` and `finalPath` | every program file, the tests that used the old names | not yet committed |
| 7 | A fix to part 6, found with the real mouse: letting go of the button paints up to where it was let go | `controller.py`, `tests/test_drag.py`, `screenshots/iteration 5/` | not yet committed |

### 5.2 How the main parts work

- **`Metrics` (part 1).** A new class in `metrics.py` holding four values for one run:

  | Value | Worked out as | Paper grid with A* |
  |---|---|---|
  | `nodesVisited` | The number of steps, one per node expanded | 7 |
  | `pathLength` | The number of nodes in the final path, start and end included | 6 |
  | `pathCost` | The sum of the weights of every path node after the start | 5 |
  | `timeElapsed` | The time taken by `run()`, in milliseconds | about 0.1 ms |

  - **`Metrics.fromRun(steps, path, timeElapsed)`** works out the first three values from a finished run.
  - **`Metrics.measure(algorithm, grid)`** times the run and returns the steps, the path and the metrics together:
    ```python
    start = perf_counter()
    steps, path = algorithm.run(grid)
    timeElapsed = (perf_counter() - start) * 1000  # seconds to milliseconds
    ```
    Only `run()` is between the two clock readings, so working out the other metrics isn't counted in the time.
  - **Why `perf_counter()`.** It is Python's most precise clock for measuring short times, and it can't jump if the computer's clock is changed. A run on a small grid takes well under a millisecond, so a less precise clock could show 0.
  - **Why the start is left out of `pathCost`.** A move costs the weight of the cell it goes into, the same rule as Dijkstra's and A*, so `pathCost` equals the end node's g. The start is never moved into.
  - **`pathLength` counts nodes, not moves.** It is one more than the number of moves. The iteration 4 log gives paths in moves (for example "126 moves" in T8), which is a `pathLength` of 127.
  - **No path:** `pathLength` and `pathCost` are both 0, and `nodesVisited` is still the number of steps.
  - At first `Metrics` wasn't used by the GUI: `Controller.runAlgorithm` still called `run()` directly. Part 2 changed that.

**The part 1 code.** The whole of `metrics.py`:

<img src="screenshots/iteration%205/code_metrics_class.png" width="750">

- **Lines 7–11:** each `Metrics` object holds the four values for one run. The comments say what each one means, so the units can't be mixed up (for example, `timeElapsed` is in milliseconds, not seconds).
- **Lines 14–19, `fromRun`:** works out three of the values from a finished run.
  - `nodesVisited` is the number of steps, because each step expands one node (line 15).
  - `pathLength` is the number of nodes in the path, start and end included (line 16).
  - `pathCost` adds up the weights of the path nodes (line 18). `path[1:]` skips the first node, the start, because a move costs the weight of the cell it goes into, and the start is never moved into.
- **Lines 22–28, `measure`:** the method the controller uses.
  - Line 25 reads the clock, line 26 runs the algorithm, and line 27 reads the clock again. Only `run()` is between the two readings, so working out the metrics isn't counted in the time.
  - `perf_counter()` gives seconds, so line 27 multiplies by 1000 to give milliseconds.
  - Line 28 returns the steps and path as well, so the controller doesn't have to run the algorithm a second time to get the replay.

- **Storing results for comparison (part 2).** The controller keeps a dictionary, `comparisonResults`, holding the `Metrics` of the last run of each algorithm on the current grid.
  - **Storing.** `runAlgorithm` now calls `Metrics.measure` instead of `run()`, then stores the result under the algorithm's name, for example `comparisonResults["A*"]`. Running the same algorithm again replaces its entry, so there is never more than one entry per algorithm. A run that can't start (no start or end) stores nothing.
  - **Clearing (A5).** In iteration 1, decision table 9.1's action A5 was left as a comment in `handleGridClick`, because `comparisonResults` didn't exist yet. It is now done: rule 4, the only rule that changes a cell, calls `clearComparison()`, which empties the dictionary. The stored results were worked out on the old grid, so they would no longer match it.
    ```python
    # Before (rule 4 of handleGridClick)
    self.applyMode(self.grid.nodes[x][y])
    self.showPrompt()
    # A5: once Metrics exists in Iteration 5, clear self.comparisonResults
    # here, because the stored results no longer match the grid.

    # After
    self.applyMode(self.grid.nodes[x][y])
    self.showPrompt()
    # A5: the stored results no longer match the grid.
    self.clearComparison()
    ```
  - **Other edits.** Clear Grid and Resize also change the grid, so they call `clearComparison()` too. A resize that is rejected (not a number, or out of range) leaves the grid as it was, so it keeps the results.
  - **What doesn't clear it.** Rules 1 to 3 of decision table 9.1 (a click on screen 2, outside the grid, or on the start or end) don't change the grid, so the results are kept. Stop, the playback buttons, changing the mode and changing the algorithm don't change the grid either.
  - At first nothing on screen showed `comparisonResults`. Part 3 added screen 3 to show it.

**The part 2 code.** `runAlgorithm` in `controller.py`, which stores the results:

<img src="screenshots/iteration%205/code_run_algorithm_stores_metrics.png" width="550">

- **Line 111:** makes an object of whichever algorithm is selected in the dropdown.
- **Line 112:** `Metrics.measure` runs and times it (part 1).
- **Lines 113–116:** if there is no start or end, `run()` raises a `ValueError`. The message is shown and the method returns, so nothing is stored and the program stays on screen 1.
- **Line 119:** stores the metrics under the algorithm's name. A dictionary key can only appear once, so running the same algorithm again replaces its old entry.
- **Lines 120–123:** load the replay and move to screen 2, as before.

`handleGridClick`, which clears the results when a cell changes. Lines 196–201 belong to part 3 and are explained there.

<img src="screenshots/iteration%205/code_handle_grid_click_rule1_and_a5.png" width="620">

- **Lines 195–207:** the conditions of decision table 9.1 are checked in order. Rules 1 to 3 (screen 2 or 3, outside the grid, on the start or end) leave the grid unchanged and never reach line 213, so the stored results are kept.
- **Lines 209–213, rule 4:** the only rule that changes a cell. After the change, line 213 calls `clearComparison()`. This is action A5, which was only a comment until now.
- **Lines 215–218:** `clearComparison()` replaces the dictionary with an empty one. It is a method of its own because Clear Grid and Resize call it too, so the three places can't do it differently.

- **Screen 3: Results and Comparison (part 3).**
  - **How you get there: a View Results button, not an automatic switch.** When the replay reaches the last step, a View Results button appears next to Stop on screen 2. Pressing it opens screen 3. The program doesn't switch to screen 3 by itself when the replay ends.
    - **Why.** The user may still want to look at the last few steps, for example to watch the path appear again or to check the queue in the internal state panel. An automatic switch would take them away from the replay at the moment it finishes, and they would have to run it again to step back.
    - The button is hidden on every other step. Stepping back from the last step hides it, and stepping forward to the last step shows it again. Pressing Play on the last step starts the replay again from step 1, so the button goes until the end is reached again.
    - `viewResults()` also checks that it is on screen 2 and on the last step, so it does nothing if it is ever called at another time.
  - **What screen 3 shows.**
    - **The summary line**, at the top next to Back to Editor. It uses `nodesVisited`, `pathLength` and `pathCost` from the run's `Metrics`, for example "Dijkstra's: 11 steps taken · Path length 6 · Path cost 5". With no path it reads "BFS: 18 steps taken · No path found".
    - **The final grid**, as it was on the last step of the replay, with the path in yellow. The playback buttons, live metrics and internal state panel are hidden.
    - **The comparison table**, a `ttk.Treeview` on the right with one row per algorithm, always in the order BFS, Dijkstra's, A* (the dropdown's order). Its columns are Algorithm, Nodes visited, Path length, Path cost and Time (ms), with the time to 3 decimal places. An algorithm with no entry in `comparisonResults` shows a dash in every column, and a note under the table says "– = not run on this grid yet".
  - **Back to Editor** goes back to screen 1. It does the same as Stop: the grid and `comparisonResults` are kept, so the user can pick another algorithm, run it, and see a second row filled in on screen 3. The table is only emptied when the grid is edited (A5 from part 2).
  - **A new message for rule 1 on screen 3.** Decision table 9.1's rule 1 blocks clicks on the grid while a visualisation is showing, with the message "Stop the visualisation to edit the grid". Screen 3 has no Stop button, so that message would tell the user to press a button that isn't there. On screen 3, rule 1 now shows "Press Back to Editor to edit the grid" instead. Screen 2 is unchanged.
    ```python
    # Before (rule 1 of handleGridClick)
    if self.currentScreen in VISUALISATION_SCREENS:
        # Rule 1 (A1)
        self.showMessage(EDIT_BLOCKED_MESSAGE)

    # After
    if self.currentScreen in VISUALISATION_SCREENS:
        # Rule 1 (A1)
        if self.currentScreen == RESULTS_SCREEN:
            self.showMessage(RESULTS_EDIT_BLOCKED_MESSAGE)
        else:
            self.showMessage(EDIT_BLOCKED_MESSAGE)
    ```

**The part 3 code.**

*1. Showing View Results only on the last step:* `updatePlayback` in `visualiser.py`, which runs after every step.

<img src="screenshots/iteration%205/code_update_playback_view_results_button.png" width="650">

- **Line 382:** the index of the last step. Steps are numbered from 0, so it is one less than the number of steps.
- **Lines 389–390:** on the last step the button is packed (placed on screen) straight after Stop.
- **Lines 391–392:** on any other step it is taken off the screen with `pack_forget()`. Step Back from the last step goes through this line, which is why the button disappears again.

*2. Moving between the screens:* `viewResults` and `backToEditor` in `controller.py`.

<img src="screenshots/iteration%205/code_view_results_and_back_to_editor.png" width="700">

- **Lines 128–129:** a safety check. View Results only works on screen 2 and on the last step; at any other time the method returns without doing anything.
- **Line 130:** stops the playback timer if it is running.
- **Line 131:** records that the program is now on screen 3, which the rule 1 check in `handleGridClick` uses.
- **Line 132:** asks the view to draw screen 3. It passes the name of the algorithm just run (for the summary), all the stored results, and the list of every algorithm name (`list(ALGORITHMS)`), so that every algorithm gets a row even if it hasn't been run.
- **Lines 135–138:** Back to Editor just calls `stop()`, the same as the Stop button on screen 2. `stop()` was already written to keep the grid, and part 2 made sure it doesn't clear `comparisonResults`, so nothing new was needed.

*3. The summary line and the table rows:* two functions in `visualiser.py`.

<img src="screenshots/iteration%205/code_summary_text_and_comparison_row.png" width="650">

- **Lines 89–94, `summaryText`:** builds the summary line. Line 92 checks for no path: `pathLength` is 0 only when no path was found (part 1), and then line 93 gives "No path found" instead of the length and cost.
- **Lines 97–102, `comparisonRow`:** builds one row of the table. If the algorithm has no stored result, `metrics` is `None` and line 100 fills the row with dashes. Otherwise the numbers are turned into text, with the time rounded to 3 decimal places (line 102).
- These are plain functions, not methods, so the tests can check the text they give without opening a window.

*4. Drawing screen 3:* `showResults` in `visualiser.py`.

<img src="screenshots/iteration%205/code_show_results.png" width="750">

- **Line 312:** writes the summary line.
- **Line 313:** deletes the old rows first, otherwise rows from the last visit to screen 3 would still be there.
- **Lines 314–315:** adds one row per algorithm, in the order given (BFS, Dijkstra's, A*). `results.get(rowName)` gives `None` for an algorithm with no entry, which `comparisonRow` turns into dashes.
- **Line 316:** makes the table exactly as many rows high as there are algorithms.
- **Lines 318–322:** hides screen 2's playback buttons, live metrics and internal state panel, and shows the summary bar above the grid and the comparison table to its right. The grid itself is not redrawn, so it still shows the last step with the path.

**Export Metrics (part 4).** This follows Section 2.3 (the button on screen 3, SC9), Section 10 (what the file contains and which errors to handle) and the notes under Figure 5 (`exportCSV()` goes in the `Metrics` class). It is the only file the program writes, and it never reads it back.

- **Where the button is: screen 3 now follows the Figure 3 wireframe.** In part 3, Back to Editor and the summary line shared a bar above the grid, and Export Metrics was first added to that bar. Figure 3 lays screen 3 out differently, so the screen was changed to match it:
  - the summary line runs across the top, on its own;
  - the final grid takes up the left side;
  - the right-hand column has the comparison table at the top, and a smaller button panel under it, with three buttons stacked in this order: **Export Metrics**, **Try Another Grid**, **Back to Editor**.

  Export Metrics is at the top of the button panel, straight under the table it exports. None of the three buttons is on screens 1 or 2.
- **Decision: what makes Try Another Grid different from Back to Editor.** Figure 3 shows them as two buttons, but the table in Section 2.3 gives them one row, as if they did the same thing. They now do different things:
  - **Back to Editor** keeps the grid and `comparisonResults`, so the user can run another algorithm on the same grid and fill in another row. This is what T17 needs.
  - **Try Another Grid** clears the grid (every cell empty, with no start or end, at the same size) and empties `comparisonResults`, then returns to the editor. It is for starting a new comparison on a new grid. It does the same as Stop followed by Clear Grid, so the results are emptied in the same place as before (A5, part 2).
  - Like Clear Grid on screen 1, it doesn't ask "are you sure?" first.
- **Choosing where to save.** The button opens Windows' standard save dialog with `filedialog.asksaveasfilename(defaultextension=".csv")`.
  - If the user types a name without `.csv`, it is added, so `t18_real` is saved as `t18_real.csv`.
  - If the user picks a file that already exists, Windows asks whether to replace it. Yes replaces the whole file; nothing is added to the old contents.
  - If the user presses Cancel, the dialog returns an empty string. The program then does nothing: no file, no message, and it stays on screen 3.
  - The dialog is opened by a small method in the view, `askSaveFilename()`, not by the controller. This keeps all the Tkinter code in the view, as for the rest of the program, and lets the tests replace the dialog (see 5.4).
- **What is in the file.** The `csv` module writes the header row from Section 10, "Algorithm, Nodes visited, Path length, Path cost, Time (ms)", then one row per algorithm run on the current grid, in the dropdown's order. The values are written the same way as in the table on screen, with the time to 3 decimal places, so the file and the screen match (T18).
  - **Decision: algorithms that haven't been run are left out of the file**, instead of being written with dashes as on screen. Section 10 asks for one row per algorithm run on the current grid. A dash in a number column would also make Excel treat that column as text, so it couldn't be sorted or averaged.
  - Every row in the file is for the same grid, because `comparisonResults` is emptied whenever the grid is edited (part 2). There is always at least one row, because screen 3 can only be reached after a run.
- **`newline=""`.** The `csv` module already ends each row with `\r\n`. Without `newline=""`, Python on Windows turns the `\n` into `\r\n` as well, giving `\r\r\n`, which Excel shows as a blank line between every row.
- **Errors.** Writing the file is wrapped in `try`/`except` for `PermissionError` and `OSError`. If Windows refuses, the status bar says "Could not save the file. Close it if it is open in another program, such as Excel, and try again." The program stays on screen 3, keeps the results, and the user can try again.
  - The usual cause is the file being open in Excel, which locks it. Choosing a folder that has been deleted, or a place the user isn't allowed to write to, gives the same message.
  - `PermissionError` is a kind of `OSError`, so `OSError` on its own would catch both. Both are named because they are the two in the design, and it shows that the Excel case is handled on purpose.
- **When it works**, the status bar says "Results saved to" and the file's name, for example "Results saved to t18_real.csv". It shows only the name, not the whole folder path, so it fits in the status bar.

**The part 4 code.**

*1. Writing the file:* `csvRows` and `exportCSV` in the `Metrics` class (`metrics.py`).

<img src="screenshots/iteration%205/code_csv_rows_and_export_csv.png" width="650">

- **Lines 34 and 48, `@staticmethod`:** these two methods work on the whole dictionary of results, not on one `Metrics` object, so they don't need `self`. They are called on the class: `Metrics.exportCSV(...)`.
- **Lines 40–43:** goes through the algorithm names in the dropdown's order. An algorithm with no entry in `results` is skipped with `continue`, so it gets no row.
- **Lines 44–45:** builds one row, with the time rounded to 3 decimal places as in the table.
- **Line 53:** opens the file for writing. `"w"` replaces a file that is already there, `newline=""` stops the blank lines, and `encoding="utf-8"` is used so the file is the same on any computer.
- **Lines 54–56:** writes the header row, then all the rows. The `with` block closes the file even if writing fails part way.

*2. The button's method:* `exportResults` in `controller.py`.

<img src="screenshots/iteration%205/code_export_results.png" width="650">

- **Line 154:** asks the view for a file name, which opens the save dialog.
- **Lines 155–157:** an empty string means the user cancelled, so the method stops there.
- **Line 159:** writes the file. `list(ALGORITHMS)` gives the names in the dropdown's order, BFS, Dijkstra's, A*.
- **Lines 160–163:** if Windows refuses to write the file, the message is shown, and `return` stops the "saved" message from being shown afterwards.
- **Line 164:** the file was written, so the status bar shows its name. `os.path.basename` takes the name off the end of the full path.

*3. The save dialog:* `askSaveFilename` in `visualiser.py`.

<img src="screenshots/iteration%205/code_ask_save_filename.png" width="600">

- **Line 481:** `parent=self.root` keeps the dialog in front of the program's window. Its title is "Export metrics". `defaultextension=".csv"` adds `.csv` when the user leaves it off.
- **Line 482:** CSV files are listed first, so the dialog shows CSV files to begin with.

*4. Screen 3's layout:* `buildResultsScreen` in `visualiser.py`.

<img src="screenshots/iteration%205/code_build_results_screen.png" width="700">

- **Lines 294–297:** the bar across the top now holds only the summary line.
- **Lines 299–303:** a new frame, `resultsSide`, is the right-hand column. The comparison panel is now inside it, at the top.
- **Lines 304–316:** the comparison table and the note under it, unchanged from part 3.
- **Lines 320–322:** the button panel, a frame with a border, packed under the comparison panel in the same column.
- **Lines 323–328:** the three buttons, stacked in Figure 3's order. `fill="x"` makes them all the width of the panel. The last one gets a gap underneath as well, so it doesn't touch the panel's border.

Because the comparison panel and the buttons are now inside `resultsSide`, showing and hiding screen 3 packs and unpacks that one frame:

```python
# Before (showResults and showEditingControls)
self.comparisonPanel.pack(side="right", anchor="n", padx=(0, 5), before=self.canvas)
self.comparisonPanel.pack_forget()

# After
self.resultsSide.pack(side="right", anchor="n", padx=(0, 5), before=self.canvas)
self.resultsSide.pack_forget()
```

*5. Back to Editor and Try Another Grid:* in `controller.py`.

<img src="screenshots/iteration%205/code_back_to_editor_and_try_another_grid.png" width="620">

- **Lines 141–144, Back to Editor:** unchanged from part 3. `stop()` goes back to screen 1 and keeps the grid and the results.
- **Line 149:** Try Another Grid also starts with `stop()`, so the replay is cleared and screen 1 is shown.
- **Line 150:** then `clearGrid()`, the same method as the Clear Grid button. It empties every cell, removes the start and end, empties `comparisonResults` and redraws the grid. Reusing it means Try Another Grid can't clear the grid differently from Clear Grid.

**The status bar wraps long messages (part 4).** The export error, "Could not save the file. Close it if it is open in another program, such as Excel, and try again.", is longer than the status bar. Tkinter gives a label enough room for its whole text on one line, so the status bar asked for more width, the whole window got wider, and the grid moved to the right (problem 15). Now a long message wraps onto a second line, and the window stays the same width.

- **How.** The label is given `width=1`, so it asks for a width of only one character, whatever its text. It still stretches across the space it is packed into (`fill="x"`), so a short message shows as before. Its `wraplength`, the width at which the text breaks onto a new line, is kept equal to the label's real width.
- **When the window changes size**, for example moving from screen 1 to the wider screen 3, Tkinter sends the label a `<Configure>` event. `wrapStatus()` runs then and sets the new wrap width.
- **Where it wraps.** On screens 2 and 3, the right-hand panel (the internal state panel, or the comparison table and buttons) takes up the whole right-hand side of the window, from top to bottom. So the status bar is as wide as the grid's column, and a long message wraps under the grid.
- **Why not shorten the message instead.** A shorter one would lose the instruction ("close it ... and try again"), and the next long message would cause the same problem.

<img src="screenshots/iteration%205/code_status_label_wraps.png" width="600">

- **Lines 139–140:** `justify="left"` lines up the second line with the first on the left. `wraplength=CANVAS_SIZE` is a starting value, until the window has been laid out.
- **Line 142:** runs `wrapStatus` every time the status bar changes size.

<img src="screenshots/iteration%205/code_wrap_status.png" width="750">

- **Line 489:** the space taken up by the label's border, highlight and padding, on both sides.
- **Line 490:** the wrap width is the label's width less that space. It is never allowed below 1, because a `wraplength` of 0 means "never wrap".
- **Lines 491–492:** only changes the setting if it is different. Changing it can make the label resize again, so this stops it going round in a loop.

**Random Maze (part 5).** Section 2.1 has a Random Maze button on screen 1, which "auto-generates an obstacle layout, useful for users who want to see algorithm behaviour quickly without manually placing walls". Section 4.1 puts it last in the build order, after the metrics, the comparison screen and the CSV export.

- **Decision: a proper maze generator instead of random walls.** The simplest way would be to make each cell a wall at random. That often walls in the start or the end, so many layouts would have no path, which is why T20 allowed for "no path found". A maze generator called **recursive backtracking** was chosen instead:
  - **every maze it makes can be solved.** Every room is joined to the maze by exactly one route, so there is always a path from the start to the end. T20's expected outcome changes to "a path is always found".
  - **it uses a stack.** BFS uses a queue and Dijkstra's and A* use a priority queue, so this adds a third data structure, which is good for the write-up.
  - **it was expected to take noticeably longer to build** than scattering random walls. Measured in the real window on the largest grid, 100 × 100, building the maze takes about 21–27 ms. The button takes about 0.8 seconds altogether, but almost all of that is redrawing the 10,000 cells, and Clear Grid takes the same time. So the wait the user sees is the redrawing, not the maze algorithm.
  - **it works best on odd grid sizes** (see below).
- **How it works.** The cells where x and y are both even are **rooms**. Every other cell starts as a wall.
  1. Every cell becomes a wall, and the start and end are removed.
  2. The top-left room, (0, 0), is opened, pushed onto the stack and marked as visited.
  3. Look at the room on top of the stack. Find its neighbouring rooms, two cells away up, right, down or left, that are inside the grid and haven't been visited.
  4. If there are any, pick one at random, open the wall cell between the two rooms and the new room, mark it as visited and push it onto the stack. The maze grows a corridor in that direction.
  5. If there are none, the corridor has reached a dead end, so pop the room off the stack. This "backtracks" one room, to look for another way out from the room before.
  6. Repeat from 3 until the stack is empty. By then every room has been visited.
  7. Place the start in the top-left room and the end in the room in the far corner.
- **Why it is always solvable.** A room is only opened from a room already in the maze, and the wall between them is opened at the same time, so every room is joined to the first one. A room is never opened twice, because it is in `visited`, so no loops are made. That means exactly one route between any two rooms. The tests check this by counting: with r rooms there are r − 1 openings between them, so exactly 2r − 1 open cells.
- **Decision: a stack (a list), not Python recursion.** The method is called recursive backtracking because it is usually written as a function that calls itself for each new room. Written that way, Python keeps a frame for every room on the current route, and Python stops at 1,000 frames (its recursion limit). On a 99 × 99 grid the route gets up to 1,346 rooms deep. A recursive version was tried outside the program: it crashed with `RecursionError` on all 10 mazes at 99 × 99, and on none at 50 × 50. The program's version keeps the route in its own list, used as a stack (`append` to push, `pop` to pop, `[-1]` to look at the top), so its size is only limited by memory.
- **Decision: even grid sizes.** Rooms are on even coordinates, so a maze fits a grid exactly when its size is odd: on 25 × 25 the rooms run from 0 to 24 and the maze fills the whole grid. Grids can be any size from 5 to 100, and the default is 20 × 20, so even sizes have to work too. On an even size the last row and column can't be rooms, so **they stay walls**, and the end goes in the last room, (18, 18) on 20 × 20.
  - Other choices were thought about. Only allowing odd sizes would go against the 5 to 100 range in the design and the even default. Opening random gaps into the spare row and column would give some rooms two routes, so the maze would no longer have exactly one route between any two rooms.
  - Leaving them as walls is simple, the maze can still always be solved, and it only loses one row and one column.
- **Decision: where it lives.** The maze is built by a `MazeGenerator` class in its own file, `maze.py`, not by a `generateMaze` method on `Grid`. `Grid` stores the cells; making a maze is an algorithm, like BFS, with its own data (the stack and the visited set), so it gets its own class. It is also given its random number generator, so a test can pass one with a fixed seed and get the same maze every time. The controller holds one `MazeGenerator` and calls `generate(grid)` when the button is pressed.
- **Decision: the start and end are placed by the maze.** The old start and end would usually be inside walls after a new maze, so the maze places them itself: the start in the top-left room and the end in the room in the far corner. Run can be pressed straight away, which T20 needs, and opposite corners give a long route.
- **What else the button does.** Every cell becomes a wall or empty, so any weights are removed. `comparisonResults` is emptied (A5 from part 2: the grid has changed). The grid is redrawn and the status bar says "Random maze ready: choose an algorithm and press Run". The button is with the editing controls, so it only appears on screen 1, and `randomMaze()` also checks for screen 1, like `viewResults()` checks for screen 2.
- **What it shows about the algorithms.** There is only one route through the maze, so BFS, Dijkstra's and A* all find the same path. The difference between them is how many nodes they visit on the way.
- **The window on screen 1** is one button wider than before, because Random Maze sits next to Clear Grid in the row of editing controls.

**The part 5 code.**

*1. The maze generator:* `maze.py`.

<img src="screenshots/iteration%205/code_maze_generator.png" width="750">

- **Line 15, `DIRECTIONS`:** the four directions, two cells at a time, as rooms are two cells apart.
- **Lines 18–21, `lastRoom`:** the highest even coordinate: size − 1 on an odd size, size − 2 on an even one, so the end is always on a room.
- **Lines 27–29:** the random number generator, the stack (a list of nodes) and the visited set.
- **Lines 33–37:** every cell becomes a wall, and the old start and end are removed.
- **Lines 40–43:** the first room is opened and becomes the only thing on the stack and in `visited`.
- **Line 45:** looks at the top of the stack without removing it.
- **Lines 47–49:** a dead end: pop, which backtracks one room.
- **Lines 50–55:** picks a random unvisited neighbour, opens the wall halfway between (line 51 works out its position) and the room itself, then marks it visited and pushes it.
- **Lines 58–59:** the start and end, in opposite corners.
- **Lines 61–70, `unvisitedRooms`:** the neighbouring rooms that are inside the grid and not yet visited.

*2. The button's method:* `randomMaze` in `controller.py`.

<img src="screenshots/iteration%205/code_random_maze.png" width="650">

- **Lines 205–206:** only on screen 1.
- **Line 207:** builds the new maze in the current grid, at its current size.
- **Line 208:** empties `comparisonResults` (A5).
- **Lines 209–210:** redraws every cell and shows the message.

*3. Adding the button:* the other changes, in `controller.py` and `visualiser.py`.

```python
# controller.py: new import and message
from maze import MazeGenerator
MAZE_READY_MESSAGE = "Random maze ready: choose an algorithm and press Run"

# controller.py, Controller.__init__
# Before
self.visualiser.clearButton.config(command=self.clearGrid)

# After: the button calls randomMaze, and the controller keeps one MazeGenerator.
# The tests can swap it for one with a fixed seed.
self.visualiser.clearButton.config(command=self.clearGrid)
self.visualiser.mazeButton.config(command=self.randomMaze)
self.mazeGenerator = MazeGenerator()

# visualiser.py, buildControls: the button, straight after Clear Grid
self.mazeButton = tk.Button(controls, text="Random Maze")
self.mazeButton.pack(side="left", padx=(5, 0))
```

**For the design document.** The text below is ready to go into the design, as asked (see 5.6).

*Section 4.2, pseudocode for the maze generator.* Recursive backtracking was chosen because every maze it makes can be solved: every room is joined to the maze by exactly one route, so there is always a path from the start to the end. It also uses a stack, a different data structure from the queue in BFS and the priority queue in Dijkstra's and A*.

```
PROCEDURE generateMaze(grid)
    FOR EACH node IN grid
        node.cellType ← "wall"
    ENDFOR
    first ← grid.getNode(0, 0)
    first.cellType ← "empty"
    stack ← [first]
    visited ← {first}
    WHILE stack IS NOT EMPTY
        current ← top of stack
        choices ← the rooms two cells up, right, down or left of current
                  that are inside the grid and not in visited
        IF choices IS EMPTY THEN
            POP stack                          // dead end: backtrack one room
        ELSE
            next ← a random room from choices
            the cell halfway between current and next ← "empty"
            next.cellType ← "empty"
            ADD next TO visited
            PUSH next ONTO stack
        ENDIF
    ENDWHILE
    grid.setStart(0, 0)
    grid.setEnd(lastRoom(grid.width), lastRoom(grid.height))
ENDPROCEDURE

FUNCTION lastRoom(size)
    IF size IS ODD THEN
        RETURN size - 1
    ELSE
        RETURN size - 2                        // on an even size the last row and column stay walls
    ENDIF
ENDFUNCTION
```

*Figure 5 notes.* Add a `MazeGenerator` class, with attributes `stack`, `visited` and `rng`, and methods `generate(grid)` and `unvisitedRooms(grid, room)`. The `Controller` has one (association), and it changes the `Grid`'s nodes.

*Data dictionary.*

| Variable | Data type | Description | Validation / range |
|---|---|---|---|
| stack | List of Node | The rooms on the current route, from the first room to the one being carved from. The top is the current room; popping it backtracks one room | Empty before and after `generate`; never holds more nodes than there are rooms |
| visited | Set of Node | The rooms already joined to the maze, so that none is opened twice | Holds every room by the end |
| rng | Random | The random number generator that picks the next room | A fixed seed can be given for testing |

*Test plan.* T20: "Click Random Maze 10 times, run BFS each time." Expected outcome: **a path is always found**.

*Section 2.1, Random Maze.* Builds a maze by recursive backtracking and places the start and end in opposite corners. Grids can be any size from 5 to 100; on an even size the last row and column stay walls.

**Click-and-drag (part 6).** Until now every wall or weight needed its own click. Now the user can hold the mouse button down and drag across the grid.

- **Binding.** The canvas now has `<B1-Motion>` bound as well as `<Button-1>`. Tkinter sends `<B1-Motion>` every time the mouse moves while button 1 is held. `<ButtonRelease-1>` ends the drag. The mouse position is turned into a cell the same way as for a click: divide by the cell's width and height, and round down.
- **Only when the mouse moves into a new cell.** `<B1-Motion>` fires for every pixel the mouse moves, so a cell 30 pixels wide gets about 30 events. If each one toggled the cell, it would flick between wall and empty all the way across. The controller remembers the last cell (`lastDragCell`), and an event in the same cell returns straight away.
- **Paint, don't toggle.** The first click decides what the whole drag does, and is stored in `dragAdding`:
  - `True`: the click **added** a wall (or weight), so the drag adds them. Cells that are already walls are left as they are.
  - `False`: the click **removed** one, so the drag removes them. Empty cells are left empty.
  - `None`: the drag doesn't paint at all.

  To do this without writing the rules twice, each cell the drag reaches is given to the same `applyMode` as a click, but only if a click there would go the same way as the first click. So painting walls turns a weight into a wall (a click would), and removing walls leaves weights alone (a click in Wall mode would never make a weight empty). Weight mode works the same way.
- **Set Start and Set End.** The drag is ignored: `dragAdding` stays `None`, so only the first click moves the start or end.
- **Decision table 9.1 still applies to every cell of a drag.**
  - **Rule 1:** on screens 2 and 3 the first click shows the usual message and doesn't start a drag, so nothing is painted. The drag doesn't show the message again for every cell.
  - **Rule 2:** cells outside the grid are skipped. If the mouse leaves the grid and comes back, painting carries on.
  - **Rule 3:** the drag goes over the start and end without changing them, and carries on past them.
  - **A5:** every cell the drag changes empties `comparisonResults`, like a click. Moving over cells that are already painted changes nothing, so nothing is emptied.
- **A click that is turned down** (rules 1 to 3) also clears `dragAdding`, so it can never carry on an earlier drag.
- **Decision: filling in cells the mouse jumps over.** The first check with the real mouse found that fast drags left gaps (problem 22). When the mouse moves quickly, Windows only reports where it is now, not every pixel it passed. On a 100 × 100 grid the cells are only 6 pixels wide, so the mouse can jump several cells between two events:

  | Mouse movement per event | Cells painted out of 90 |
  |---|---|
  | 2 pixels | 57 |
  | 6 pixels | 22 |
  | 12 pixels | 10 |
  | 24 pixels | 6 |

  So when the mouse arrives in a new cell, the drag now paints every cell on the straight line from the last cell to this one, using **Bresenham's line algorithm**. This still follows the plan: it only acts on cells the mouse has moved into, and it still paints rather than toggles. A slow drag is unchanged, because the line between two neighbouring cells is just the new cell.
  - **How Bresenham's algorithm works.** It walks from one cell to the other one step at a time. `error` keeps track of how far the cells so far are from the true line. At each step it moves along x, along y, or both (diagonally), whichever keeps the cells closest to the true line. It only uses whole numbers, adding and comparing, so it is fast and exact.
  - When the line passes exactly halfway between two cells, either is equally close. This version picks one way; the other way would also be a correct line with no gaps.

**The part 6 code.**

*1. The bindings and the drag's state:* in `Controller.__init__`.

<img src="screenshots/iteration%205/code_drag_bindings.png" width="650">

- **Lines 67–69:** a click, a drag and the release each have their own method.
- **Lines 72–73:** `dragAdding` (`True`, `False` or `None`, explained above) and `lastDragCell`, the cell the mouse was last in.

*2. The first click decides what the drag does:* `handleGridClick`.

<img src="screenshots/iteration%205/code_handle_grid_click_drag_start.png" width="650">

- **Line 265:** every click starts by clearing `dragAdding`, so a click that is turned down by rules 1 to 3 never starts a drag.
- **Lines 283–286:** only in Wall and Weight mode (`PAINT_TYPES`): `dragAdding` is `True` if the cell isn't that type yet, so this click adds one, and `False` if it is, so this click removes it. This is worked out before line 287 changes the cell.

*3. The drag:* `handleGridDrag`, `paintCell` and `endDrag`.

<img src="screenshots/iteration%205/code_handle_grid_drag.png" width="650">

- **Lines 294–295:** no painting if the first click didn't start one, or if the program is no longer on screen 1.
- **Lines 298–300:** still in the same cell, so nothing to do. This is what stops one cell changing on every pixel.
- **Lines 301–307:** remembers the new cell, then paints every cell on the line from the last cell to this one. `[1:]` leaves out the first cell, the last one, which was already painted.
- **Lines 310–314:** rules 2 and 3: outside the grid, or the start or end, are skipped.
- **Lines 315–319:** paint, don't toggle. `adds` is what a click here would do. If it doesn't match the first click, the cell is left alone.
- **Lines 320–321:** the same `applyMode` as a click, then A5.
- **Lines 323–325:** releasing the button ends the drag.

*4. The line between two cells:* `lineCells`, a function on its own at the top of `controller.py`, so it can be tested without a window.

<img src="screenshots/iteration%205/code_line_cells.png" width="600">

- **Lines 39–43:** the distance to go in x and y (dy is kept negative), which way to step in each, and the starting error.
- **Lines 44–47:** adds each cell, and stops at the last one.
- **Lines 48–54:** `doubled` is twice the error. If it is at least `dy`, step along x; if it is at most `dx`, step along y; if both, the step is diagonal.

- **Polish (part 7).** Three jobs: grey out Run until it can be used, check that the status bar makes sense at every stage, and tidy the code (comments and docstrings, no debug prints, names that match the data dictionary).

  **1. Run is greyed out until the start and end are both placed.** This is **not in the design**. It was added in iteration 5 because pressing Run without a start or end used to be allowed, and only then did the status bar say "Place the start and end before running". Greying the button out stops that mistake before it happens, and shows the user straight away that something is still needed, which helps SC1.
  - `Controller.updateRunButton()` checks whether the grid has both a start and an end, and tells the view. `Visualiser.setRunEnabled()` sets the button's state to `"normal"` or `"disabled"`. A disabled Tkinter button is drawn greyed out and does nothing when clicked.
  - **When it is checked.** Only a few things can add or remove the start or end: a click in Set Start or Set End mode, Clear Grid, Resize (a new grid has neither), Random Maze (places both) and Try Another Grid (clears the grid). Every one of these except Random Maze already ended by calling `showPrompt()`, so `showPrompt()` now calls `updateRunButton()` as well, and `randomMaze()` calls it itself. The controller also calls `showPrompt()` when the program starts, so Run starts greyed out.
  - Walls, weights and drags never touch the start or end, so they leave Run as it was. Stop and Back to Editor don't change the grid, so Run is still enabled when the editor comes back.
  - **The safety net is kept.** `runAlgorithm()` still catches the `ValueError` the algorithms raise without a start or end, and shows the message. The button can't be pressed then, but if `runAlgorithm()` were ever called another way, the program still wouldn't crash.

  **2. The status bar at every stage.** Every message was listed, and checked against what the user can actually do at that moment. Three were wrong for the moment they were shown (problem 25), and four could say more about what to do next:

  | Stage | Before | After | Why it changed |
  |---|---|---|---|
  | Program opens, nothing placed | Place start & end, then press Run | Use Set Start and Set End to place the start and end, then press Run | Names the two buttons to use |
  | Only the start placed | Place start & end, then press Run | Now use Set End to place the end, then press Run | Says only what is still missing |
  | Only the end placed | Place start & end, then press Run | Now use Set Start to place the start, then press Run | The same |
  | Both placed (also after Stop and Back to Editor) | Place start & end, then press Run | Ready: choose an algorithm and press Run | **Wrong before:** it asked for a start and end that were already there |
  | Random Maze | Random maze ready: choose an algorithm and press Run | (no change) | Already right |
  | Just after Run | Paused | Press Play to watch the search, or step through it | **Wrong before:** nothing had been played, so nothing was paused |
  | Playing, paused, stepping | Running… / Paused | (no change) | Already right |
  | Last step | Finished, or Finished – no path found | Finished – path found. Press View Results to compare (or no path found) | Points to the button that has just appeared |
  | Screen 3 | Finished (left over from screen 2) | Export Metrics saves this table. Back to Editor keeps the grid to try another algorithm | **Wrong before:** a message from the screen before. Now it says what screen 3's buttons do |
  | Clicks blocked by rule 1 | Stop the visualisation to edit the grid / Press Back to Editor to edit the grid | (no change) | Already right, and each names the button on its own screen |
  | Resize errors, export messages | e.g. Width must be between 5 and 100; Results saved to results.csv | (no change) | Already right |

  - The four screen 1 prompts all come from `showPrompt()`, which looks at whether the start and end are placed. That is why one method can also set the Run button: the prompt and the button depend on exactly the same thing, so they can't disagree.
  - "Press Play to watch the search" is only shown straight after Run. Pausing later still says "Paused", even on step 1.
  - A run with only one step (a walled-in start) is already on its last step, so straight after Run it says "Finished – no path found", as before.

  **3. Tidying the code.**
  - **Debug prints:** none were left in the program files. A test now checks this, so one can't be left in by mistake later.
  - **Docstrings:** every file now starts with a docstring saying what it is for, and every class, method and function has one, saying what it does (the class docstring covers `__init__`). Where a method used to start with a comment saying what it did, that comment became its docstring. Comments that explain *why* a line is there were kept as comments. A test checks that nothing is missing a docstring.
  - **Names that match the data dictionary.** Each variable in the data dictionary was looked up in the code. Three had different names:

  | Data dictionary | Was called | Where | Now |
  |---|---|---|---|
  | `costArray` | `cost` | `Dijkstra` (and so `AStar`) | `costArray` |
  | `insertionCounter` | `counter` | `PriorityQueue` | `insertionCounter`, and each heap entry is now unpacked as `(priority, insertionOrder, node)`, the words the data dictionary uses |
  | `finalPath` | `path` | `Visualiser`, `Controller.runAlgorithm`, `Metrics.measure` and `Metrics.fromRun` | `finalPath`. The algorithms already used `finalPath` |

  The others (`queue`, `priorityQueue`, `heuristicMap`, `parent`, `expanded`, `steps`, `comparisonResults`, `stack`, `visited`) already matched. `costArray` and `expanded` are now also set up empty in `Dijkstra.__init__`, so they exist before the first run, like `heuristicMap`. The tests were changed to the new names; nothing else about them changed.

  **4. A drag fix found while checking (part 6).** Running the real-mouse drag check again (it couldn't run before, problem 24) showed that fast drags still lost the last few cells: on 100 × 100, cells 91 to 94 of a drag to 94 were often left empty. A log of the mouse events showed why. The last motion event was at, say, cell 91, and the next event was the release, at cell 94. Windows had reported letting go of the button without a motion event for the last stretch, and `endDrag` ignored where the release happened. Now `endDrag` paints the line up to the release position first, using the same `handleGridDrag` as a motion event, so all its rules still apply (screen 1 only, only a drag that a click started, paint don't toggle, skip the start and end). A release in the cell that was last painted changes nothing, so a click without moving still changes just one cell.

**The part 7 code.**

*1. The messages:* at the top of `controller.py`, grouped by screen.

<img src="screenshots/iteration%205/code_status_prompts.png" width="700">

- **Lines 24–28:** the four screen 1 prompts and the Random Maze message.
- **Lines 34–39:** screen 2, with its rule 1 message last. `READY_TO_PLAY` is new, and the two finished messages now point to View Results.
- **Lines 41–44:** screen 3, with its rule 1 message and the export error. `RESULTS_PROMPT` is new.

*2. The prompt and the Run button:* `showPrompt` and `updateRunButton`.

<img src="screenshots/iteration%205/code_show_prompt_and_update_run_button.png" width="650">

- **Lines 427–436:** picks the prompt from whether the start and end are placed.
- **Line 437:** sets the Run button at the same time, so the prompt and the button always agree.
- **Lines 443–444:** Run is enabled only if there is a start *and* an end.

<img src="screenshots/iteration%205/code_set_run_enabled.png" width="600">

- **Line 541** (`visualiser.py`): `"disabled"` greys the button out and makes it ignore clicks.

*3. The status on screens 2 and 3:* the end of `runAlgorithm`, and `updateStatus`.

<img src="screenshots/iteration%205/code_run_algorithm_ready_to_play.png" width="650">

- **Lines 180–184:** the safety net, kept although Run is greyed out.
- **Lines 191–194:** straight after Run, the replay is on step 1 and nothing has played, so it says to press Play, unless the run has only one step and is already finished.

<img src="screenshots/iteration%205/code_update_status_screen_3.png" width="650">

- **Lines 242–243:** on screen 3, the screen 3 prompt instead of a message left over from screen 2.

*4. The release finishes the drag:* `endDrag`.

<img src="screenshots/iteration%205/code_end_drag_paints_to_release.png" width="600">

- **Lines 373–376:** the release event has the mouse position, so the line is painted up to it before the drag ends. `event` is `None` only when `endDrag` is called from code instead of by Tkinter.

*5. A name from the data dictionary:* `PriorityQueue`.

<img src="screenshots/iteration%205/code_priority_queue_insertion_counter.png" width="600">

- **Line 27:** `insertionCounter`, as in the data dictionary, starts at 0.
- **Lines 31–32:** each push stores the counter as the entry's `insertionOrder`, then adds 1.
- **Line 36:** the entry is unpacked with the same three names the data dictionary gives.

### 5.3 Problems found and fixed

| # | Where | What happened | Why | Change | Result |
|---|---|---|---|---|---|
| 1 | Part 1: `tests/terminal_metrics.py` | The script's description said all the expected values came from the hand traces, but there is no BFS hand trace | The BFS values were taken from the program's output, not worked out separately, so checking against them proved nothing | BFS's order was worked out by hand, taking neighbours up, right, down, left: (0,1) (0,0) (1,1) (0,2) (1,0) (2,1) (1,2) (0,3) (2,0), then the end (3,1), which is 10 nodes. The path and its cost of 11 are from T6 in iteration 3. The description now says where each value comes from | BFS's expected values are checked independently |
| 2 | Part 1 evidence: terminal screenshot | The last line wrapped in the middle of a word | It was longer than the console was wide | The line was split in two | Reads properly in the screenshot |
| 3 | Part 2: this log | The hand-worked metrics tests were labelled "part 2" in 5.1, 5.4 and 5.5, but they were written for part 1. Part 2 is storing the results | They were added after part 1 was first written up, and were labelled as the next part instead of the part they belong to | Relabelled as part 1 everywhere, before part 2 was written up | Each part's tests are under the right part |
| 4 | Part 3: `tests/test_controller.py` (from iteration 1) | After the rule 1 message change, `test_rule1_clicks_during_visualisation_are_rejected_with_message` failed for screen 3 | The test was written in iteration 1, when screens 2 and 3 were planned to share one message. It still expected "Stop the visualisation to edit the grid" on screen 3 | The test now expects the screen 3 message on screen 3. `test_rule1_applies_even_outside_the_grid` only checked screen 2, so it now checks both screens, each with its own message | Both tests pass, and now cover both messages |
| 5 | Part 3: `tests/test_results_screen.py` | A new test, "View Results pauses playback", failed: the replay was still playing afterwards | The test pressed Play on the last step and then View Results. Play on the last step starts again from step 1, so it was no longer the last step and View Results correctly did nothing. The replay also stops by itself on the last step, so it can't be playing on the last step | The test was replaced by one that checks this: after Play on the last step, View Results is hidden, pressing it does nothing, and the replay carries on. The `pause()` in `viewResults()` was kept as a safeguard, but no test can reach it | 25 tests pass |
| 6 | Part 3: real-window check | "Grid kept after Back to Editor" failed, although the A* results afterwards matched the paper grid | Resize makes a new `Grid`. The check script still held the grid from before the resize, so it was looking at an empty grid. The "click blocked on screen 3" check had the same mistake, so its pass didn't prove anything | The script now uses the controller's current grid (`c.grid`) for every check | All 21 checks pass |
| 7 | Evidence: screenshots of the test runs | In the first screenshot of the screen 3 tests, the command had scrolled off the top and a line wrapped. In the screenshot of the three iteration 5 test files, the command wrapped onto a second line, which scrolled off the top | The console windows were too short and too narrow for the output | Both were taken again with wider, taller windows | The command and every line of output are in each screenshot |
| 8 | Evidence: screenshot of the full test suite | Twice the screenshot script stopped with "window not found", and left two console windows open | While a program runs, Windows adds the command to the console's title. The script looks for the exact title, and only waits 20 seconds; the full suite takes about 27 seconds, so the title didn't match until it was too late | The two windows were closed, and a copy of the script that waits up to 60 seconds was used | The full suite is in the screenshot |
| 9 | Part 4: real-window check | In the first run, the save dialog was never answered: "real save dialog opened" failed, and "cancel: no file written" passed only because nothing had been saved, so that pass proved nothing. In the second run, with the button pressed by `invoke()`, the check froze with the dialog open, and even its time-out didn't go off | The dialog was meant to be answered by a second thread in the same Python program. While the real Windows dialog was open, the other threads in that program didn't get to run, so the thread that types into the dialog, and the time-out thread, never ran | The dialog is now answered by a separate helper program, started just before Export Metrics is pressed. It waits for the window titled "Export metrics", types the file name or presses Escape, and writes down what it saw so the check can test it. The time-out is done by the command that starts the check | The dialog is answered every time, and the cancel check now also checks that the dialog really opened |
| 10 | Part 4: real-window check | Windows showed "The file name is not valid" for `C:/Users/.../pathfinding_export_check\files\t18_real`, and the box stayed on screen until it was closed by hand | The script was given its folder with forward slashes, and added the file name with backslashes, so the typed path mixed `/` and `\`. The save dialog rejected it | The script now tidies the folder path with `os.path.normpath`, which turns every `/` into `\`. The helper also presses Escape on any "Export metrics" window still open at the end, so a failed run can't leave a box on screen | All 15 checks pass |
| 11 | Part 4: names | The button was first labelled "Export CSV", and the file was written by a function on its own, `writeResultsCsv()`, outside any class | It was written from the part 4 instructions before Section 2.3 and the notes under Figure 5 were checked. They call the button Export Metrics and put `exportCSV()` in the `Metrics` class | Renamed and moved into `Metrics` before it was committed (code below). The tests were changed to match, with two new ones: the button's text, and `Metrics.exportCSV` existing | 966 tests pass; the broken versions were run again and all 8 were still caught |
| 12 | Evidence: screenshots | In the console screenshot of the exported file, the command wrapped onto a second line, twice. In the first screenshot of the export tests, the command had scrolled off the top and the Python path wrapped | The console windows were too narrow and too short | Taken again with wider, taller windows | Every line reads properly in each screenshot |
| 13 | Part 4: `tests/test_results_screen.py` | After the layout change, 3 tests failed: after Back to Editor, the comparison panel was still reported as shown | The tests' `shown()` helper only checked whether the widget itself was packed. The comparison panel is now packed inside the right-hand column, and stays packed there when the column is hidden, so it always looked shown. The screen itself was right | `shown()` now checks the widget and every frame it sits in, and says it is shown only if all of them are packed | All the tests pass; the check is stricter than before |
| 14 | Evidence: screenshot of the new screen 3 tests | The first try showed "no tests ran" and "file or directory not found: or" | The command picked out the new tests by name with `-k "t17 or ..."`. The screenshot script passes the command to the Windows console, which didn't understand the quotes, so pytest got the words separately | The whole screen 3 test file was run instead, in a taller window, which shows the new tests along with the old ones | All 33 tests are in the screenshot |
| 15 | Part 4: the status bar (from iteration 1) | Showing the export error made the whole window wider, which moved the grid to the right | A Tkinter label asks for enough room to show its whole text on one line. The export error was the first message longer than the window | The status bar asks for a width of one character (`width=1`) and wraps its text at its real width (see 5.2) | The window stays the same width, and the message takes two lines |
| 16 | Part 5: comment in `maze.py` | The comment above the start and end said the end goes in "the room furthest from it" | It goes in the room in the far corner, which isn't always the room furthest along the maze from the start | Changed to "the room in the far corner" | The comment matches the code |
| 17 | Part 5: `tests/test_maze.py` | Two helper names, `paperGrid_like` and `paperGrid_and_run`, didn't follow the camelCase used everywhere else, and `paperGrid` was imported but never used | Written in a hurry when the tests were first drafted | Renamed (the first was replaced by a plain list, the second became `placeStartEndAndRun`) and the import removed, before anything was committed | The tests read like the rest |
| 18 | Evidence: part 4 code screenshots | After the Random Maze changes, the part 4 code screenshots were taken again with new line numbers, and the numbers in 5.2 changed to match. Those screenshots had already been committed with part 4 (60bd38b), so this overwrote committed evidence | New lines had been added above that code (the Random Maze button and the maze generator in the controller), and it wasn't checked whether the screenshots were committed before replacing them | The committed screenshots were put back from git, and the line numbers in 5.2 changed back. Part 4's screenshots and line numbers show the code as it was when part 4 was committed, like part 3's | The committed evidence is unchanged |
| 19 | Part 6: `tests/test_drag.py` | A new test, "moves inside one cell don't look at the grid again", failed on the program: it expected the next new cell to be looked up once, but it was looked up twice | The test was wrong. The new cell is checked once by the drag, and again by `setObstacle` when it is painted | The test now checks that the new cell is looked up, without counting how often | Passes, and still catches the two broken versions it was written for |
| 20 | Part 6: `tests/test_drag.py` | A new test of `lineCells` expected (0, 0), (1, 0), (2, 1), (3, 1), (4, 2) for the line to (4, 2), but the program gave (0, 0), (1, 1), (2, 1), (3, 2), (4, 2) | The line passes exactly halfway between two cells at x = 1 and x = 3. The expected answer was worked out rounding down there, and Bresenham's algorithm rounds up. Both are correct lines, so the test was wrong | The test now uses lines that never pass exactly halfway, to (5, 2) and (2, 5), so only one answer is right | Passes |
| 21 | Part 6: checking against broken versions | Adding three new broken versions to the checking script failed, and the script ran with its old list instead | The new versions were written into the script from a one-line command, and the code inside them had been escaped wrongly | The change was made with a separate script file instead | All 14 broken versions ran |
| 22 | Part 6: the drag (program) | In the first check with the real mouse, fast drags on a 100 × 100 grid left gaps: as few as 6 of 90 cells were painted | When the mouse moves quickly, Windows only reports where it is now, so the mouse jumps over cells, which are only 6 pixels wide on 100 × 100 | The drag paints every cell on the straight line from the last cell to the new one, with Bresenham's line algorithm (see 5.2) | The automated tests of jumps over many cells pass; the real-mouse check needs running again (problem 24) |
| 23 | Evidence: code screenshot of the bindings | The line numbers in the picture were one too low | The lines asked for started on a blank line. The program that draws the picture drops a blank first line, but still numbered from it | Taken again starting on line 67. The other code screenshots all start on a line of code, so they were right | The numbers match the file |
| 24 | Part 6: second check with the real mouse | 7 of the 10 checks failed, and then taking the screenshot failed with "screen grab failed" | The Windows screen had locked overnight. While it is locked, the real mouse can't reach the window and nothing on screen can be captured, so the check couldn't work. It was nothing to do with the program | Run again in part 7 with the screen unlocked (problem 30). Two broken versions also timed out at about the same time; run again on their own, both were caught | 21 of 21 checks passed, three times |
| 25 | Part 7: the status bar (from iterations 1 and 2) | Three messages were wrong for the moment they were shown: "Place start & end, then press Run" even when both were already placed (after Stop, after Back to Editor, and after any wall click); "Paused" straight after Run, when nothing had played; and "Finished" still showing on screen 3 | `showPrompt` always showed the same text, written when the grid was always empty at that point. `updateStatus` was written for screen 2, and screen 3 reused it | The prompt is chosen from whether the start and end are placed; Run shows "Press Play…"; screen 3 has its own prompt (5.2) | Every stage's message is checked by a test |
| 26 | Part 7: names | `cost`, `counter` and the visualiser's `path` didn't match the data dictionary's `costArray`, `insertionCounter` and `finalPath` | The names were chosen while the code was being written, and weren't checked against the data dictionary afterwards | Renamed in the program and the tests (5.2) | The names match, and tests check them |
| 27 | Part 7: tests | After Run was greyed out, 46 tests failed | They set the start and end straight on the grid (`grid.setStart`) instead of clicking, so the controller never knew and Run stayed greyed out; pressing a greyed-out button does nothing. The program was right: the real program only places them by clicks | The test helpers now place them by clicking through the controller, or tell the controller (`updateRunButton`) after setting the grid. One legend test had been passing without reaching screen 2 at all, so it now checks that it is on screen 2. To be sure no other test was passing by accident, the whole suite was run once with a greyed-out Run made to raise an error when pressed: only the three tests that press it on purpose failed | All pass |
| 28 | Part 7: the first version of the "Press Play" prompt | A test failed: pressing Pause straight after Play said "Press Play to watch the search" instead of "Paused" | The first version chose that prompt whenever the replay was on step 1 and not playing, and the pause came before the first step | It is now only shown straight after Run | "Paused" after every pause |
| 29 | Part 7: renaming | Most screen 2 and screen 3 tests failed with `'Visualiser' object has no attribute 'path'` | The renaming script missed one use of `self.path`, in `showStep` | Changed by hand | All pass |
| 30 | Part 6: the drag (program), found in part 7 | With the real mouse, fast drags on 100 × 100 still left the last few cells of a drag empty: as few as 82 of 90 painted, and a different number each run | A log of the mouse events showed no gaps in the middle. Windows had reported letting go of the button without a motion event for the last stretch, and `endDrag` ignored where the button was let go | `endDrag` now paints the line up to the release position, through the same checks as a motion event (5.2) | 90 of 90 at every speed, in three runs |
| 31 | Part 6: the real-mouse check script | The fast diagonal check failed although the line had no gaps | It compared the cells with one straight line from end to end. The drag is drawn in pieces between the positions Windows reports, and each piece can sit a row off that one line | The check now asks for a connected line with no gaps, with every cell within one row of the straight line | Passes |
| 32 | Part 7: the earlier real-window check scripts | Run again after part 7, most of them crashed or failed straight away | Like the tests in problem 27, they set the start and end straight on the grid, so Run stayed greyed out. Some used the old name `v.path`, and the maze check compared the status with the old text "Finished" | Each script now tells the controller after setting the start or end on the grid, uses the new names, and compares with the message constants | All pass |
| 33 | Part 7: real-window checks | Some checks then failed with missed clicks: the state panel 6 of 8, the A* GUI 14 of 16, and screen 3 10 of 21, then 9 of 21 | My mistake: an earlier batch of checks was still running when the next batch was started, and later a screen 3 check was started while the second batch was still running. Two scripts were moving the same mouse | Each was run again on its own, after checking that nothing else was using the mouse | All pass |

**Problem 11, the code change.**

```python
# Before: metrics.py, a function outside the class
def writeResultsCsv(filename, results, names):
    ...

# controller.py
writeResultsCsv(filename, self.comparisonResults, list(ALGORITHMS))

# visualiser.py
self.exportButton = tk.Button(controls, text="Export CSV")

# After: metrics.py, a method of the Metrics class (csvRows was moved in as well)
class Metrics:
    ...
    @staticmethod
    def exportCSV(filename, results, names):
        ...

# controller.py
Metrics.exportCSV(filename, self.comparisonResults, list(ALGORITHMS))

# visualiser.py
self.exportButton = tk.Button(controls, text="Export Metrics")
```

**Problems 1, 3, 7, 8, 12, 14, 16, 18 and 21 were in the write-up, the comments, the evidence and the checking scripts**, not in the program. Problem 4 was an iteration 1 test that no longer matched a deliberate change, and problem 13 was a test helper that no longer worked after a deliberate change. Problems 5, 6, 9, 10 and 17 were mistakes in the new test and check scripts: in each, the program was right and the test or check was wrong. Problem 11 was the program not using the design's names, found before it was committed. Problems 15 and 22 were the problems in the program itself. The status bar had always been able to widen the window, but no message was long enough to show it until part 4; and fast drags left gaps, which was only found with the real mouse. Problems 19 and 20 were mistakes in new tests, problem 23 in the evidence, and problem 24 was the computer, not the program. In part 7, problems 25, 26 and 30 were in the program: messages that were wrong for the moment they were shown, names that didn't match the design, and a drag losing its last cells, which only the real mouse showed. Problem 27 was tests that no longer matched a deliberate change, problems 28 and 29 were mistakes in making the part 7 changes, caught by the tests before anything was committed, and problems 31 to 33 were in the checking scripts and in how they were run.

### 5.4 Testing

**Summary of the main tests.** Each row is checked by an automated test (details in the tables below), and the part 3 and part 4 rows were also checked in the real window, with the actual buttons and, for part 4, the real save dialog.

| Part | What is tested | Test data (input) | Expected outcome | Actual outcome | Pass / Fail |
|---|---|---|---|---|---|
| 1 | Metrics on a grid worked out by hand | The 5×5 hand-worked grid below, with two weighted cells on the only route | Path 5 nodes, cost 12; nodes visited: BFS 14, Dijkstra's 14, A* 13 | As expected, and every node expanded in the hand-worked order | Pass |
| 1 | Metrics with no path | The same grid with (2, 2) made a wall | Path length 0, cost 0; 10 nodes visited by each | As expected | Pass |
| 1 | Metrics on the paper grid | The paper grid from iterations 3 and 4 | BFS 10, 4, 11; Dijkstra's 11, 6, 5; A* 7, 6, 5 | As expected | Pass |
| 1 | Time | Each algorithm 20 times on the hand-worked grid | `timeElapsed` 0 or more, in milliseconds | Always 0 or more; fractions of a millisecond | Pass |
| 2 | Two algorithms stored | Run BFS, then A*, on the paper grid | Two entries: BFS (10, 4, 11) and A* (7, 6, 5) | As expected | Pass |
| 2 | Same algorithm again | Run A* a second time | Still two entries; A*'s replaced | As expected | Pass |
| 2 | Editing clears | After the two runs, place one wall | `comparisonResults` empty | Empty | Pass |
| 2 | Clicks that don't edit | A click outside the grid, on the start, on the end, or on screen 2 | Results kept | Kept | Pass |
| 3 | View Results only on the last step | Dijkstra's on the paper grid, stepped through | Hidden on steps 1 to 10, shown on step 11; still on screen 2 until it is pressed | As expected; Step Back hid it again | Pass |
| 3 | Summary line | View Results after Dijkstra's | "Dijkstra's: 11 steps taken · Path length 6 · Path cost 5" | As expected | Pass |
| 3 | Summary with no path | End walled in, BFS | "BFS: 18 steps taken · No path found" | As expected | Pass |
| 3 | Comparison table | Only Dijkstra's run | Rows BFS, Dijkstra's, A*; Dijkstra's (11, 6, 5) and the other two dashes | As expected | Pass |
| 3 | Back to Editor keeps everything | Back to Editor, then A* | Grid unchanged; on screen 3, Dijkstra's (11, 6, 5) and A* (7, 6, 5) filled | As expected | Pass |
| 3 | Clicks on screen 3 | Click cell (4, 4) on screen 3 | Cell unchanged; "Press Back to Editor to edit the grid" | As expected | Pass |
| 4 | T17: compare algorithms on the same grid | BFS, then Dijkstra's, then A* on the paper grid, going back with Back to Editor between runs | The grid is the same before each run; the table shows BFS (10, 4, 11), Dijkstra's (11, 6, 5) and A* (7, 6, 5) for nodes visited, path length and path cost | As expected | Pass |
| 4 | Screen 3 layout (Figure 3) | Screen 3 after a run | Summary across the top; grid on the left; on the right, the table and under it Export Metrics, Try Another Grid, Back to Editor in that order; none of them on screens 1 or 2 | As expected | Pass |
| 4 | Try Another Grid | Press it on screen 3 after two runs | Screen 1; every cell empty, no start or end, still 5×5; `comparisonResults` empty | As expected | Pass |
| 4 | Long status message | The export error on screen 3 | The window stays the same width; the message wraps onto a second line | As expected | Pass |
| 5 | T20: random maze | Click Random Maze 10 times on the default 20 × 20 grid, run BFS each time | A path is always found | A path was found all 10 times, in 10 different mazes | Pass |
| 5 | Always solvable | Mazes on 9 sizes from 5 to 100 (10 each run with BFS) and on 4 rectangles | Every open cell reachable from the start; exactly one route between rooms; BFS finds a path every time | As expected | Pass |
| 5 | Even size | 6, 8, 10, 20, 50 and 100 | The last row and column are walls; the end is in the last room, (18, 18) on 20 × 20 | As expected | Pass |
| 5 | Largest grid | 100 × 100 | Builds without crashing | Built in about 21–27 ms | Pass |
| 6 | Drag paints walls | Wall mode, press on an empty cell and drag along a row | Every cell passed over becomes a wall; nothing else changes | As expected | Pass |
| 6 | Drag removes walls | Press on a wall and drag | Walls passed over removed; empty cells stay empty | As expected | Pass |
| 6 | One change per cell | Many pixel moves inside one cell, and back and forth over painted cells | Each cell changed once and never toggled back | As expected | Pass |
| 6 | Weights | Weight mode, the same two drags | Weights painted, then removed; walls left alone when removing | As expected | Pass |
| 6 | Set Start and Set End | Press and drag | Only the pressed cell becomes the start (or end) | As expected | Pass |
| 6 | Decision table 9.1 | Drags on screens 2 and 3, off the grid, and over the start and end | Nothing painted on screens 2 and 3; outside the grid skipped; start and end skipped and the drag carries on | As expected | Pass |
| 6 | Fast drag | One mouse event jumping several cells, and real fast drags on 100 × 100 | Every cell on the line between painted | As expected; with the real mouse, after the part 7 fix, 90 of 90 cells at every speed | Pass |
| 6 | Letting go (fixed in part 7) | Press, move to one cell, let go three cells further on | The cells up to where the button was let go are painted | As expected | Pass |
| 7 | Run greyed out | The program opening; then only the start; only the end; both | Greyed out until both are placed, then enabled; a greyed-out Run does nothing | As expected | Pass |
| 7 | Run after other actions | Clear Grid, Resize, a rejected resize, Random Maze, Stop, Back to Editor, Try Another Grid | Greyed out after Clear Grid, Resize and Try Another Grid; unchanged by a rejected resize; enabled after Random Maze; still enabled after Stop and Back to Editor | As expected | Pass |
| 7 | The status bar at every stage | Each stage in the table in 5.2 | The "after" message for that stage | As expected | Pass |
| 7 | Names and tidiness | The program files | `costArray`, `insertionCounter` and `finalPath` used; no `print` calls; a docstring for every file, class and function | As expected | Pass |
| 4 | Cancel | Export Metrics, then Cancel in the save dialog | No file written; nothing else changes | As expected | Pass |
| 4 | T18: export metrics to CSV | After T17 (BFS, Dijkstra's and A* run on the paper grid), Export Metrics, saved as `t18_real` with no extension typed | `t18_real.csv` created, with the header row, then BFS (10, 4, 11), Dijkstra's (11, 6, 5) and A* (7, 6, 5), each row matching the table on screen; no blank lines | As expected | Pass |
| 4 | File open in another program | The same file locked the way Excel locks a file it has open, then Export Metrics to it again | "Could not save the file. Close it if it is open in another program, such as Excel, and try again."; no crash; still on screen 3; the file unchanged | As expected | Pass |
| 4 | Folder that doesn't exist | A file name in a folder that doesn't exist | The same message | As expected | Pass |

**The test runs.** The full suite, then the three iteration 5 test files, then the screen 3 tests listed one by one.

<img src="screenshots/iteration%205/tests_full_suite.png" width="700">

<img src="screenshots/iteration%205/tests_iteration5_files.png" width="700">

<img src="screenshots/iteration%205/tests_results_screen_verbose.png" width="700">

**Automated tests: 1,182, all passing** (`py -m pytest`), including 29 in `tests/test_metrics.py`, 23 in `tests/test_comparison.py`, 33 in `tests/test_results_screen.py`, 20 in `tests/test_export.py`, 10 in `tests/test_status_wrap.py`, 82 in `tests/test_maze.py`, 52 in `tests/test_drag.py` and 61 in `tests/test_polish.py`. The screenshots above were taken after part 3, when there were 946; the part 4 tests are shown in their own screenshots below.

**Metrics (17 tests, part 1).**

| Test | Checks |
|---|---|
| Paper grid | BFS 10 visited, length 4, cost 11; Dijkstra's 11, 6, 5; A* 7, 6, 5, matching the hand traces and the hand check of BFS |
| `nodesVisited` | Equals the number of steps |
| `pathLength` | Counts nodes, not moves: start next to end gives 2 |
| Start left out | A hand-made path whose first node is weighted costs 1 + 5 + 1, not 5 + 1 + 5 + 1 |
| Weights counted | A path through two weighted cells costs 5 + 5 + 1 |
| No path | A walled-in start gives `nodesVisited` 1, `pathLength` 0 and `pathCost` 0 for all three algorithms |
| T8 maze | 127 visited, length 127, cost 126 |
| Random grids | On 20 random grids, all three values match the steps and path for every algorithm |
| Milliseconds | With the clock made to read 10.0 s then 10.25 s, `timeElapsed` is 250 ms |
| Only `run()` timed | The clock is read straight before `run()` and straight after it, and nowhere else |
| Real time | On a 100×100 grid, `timeElapsed` is a decimal number, 0 or more and under 10 seconds, and it is longer than for a 5×5 grid. At first this checked for more than 0; it was changed to 0 or more when the hand-worked tests were added, as the plan says |
| Other | `measure` returns the same steps and path as calling `run()`; a missing start or end is still rejected; a `Metrics` can be made directly |

**A small grid worked out by hand (12 tests, part 1).** 5×5, start (0, 2), end (4, 2), a wall down x = 2 except for the weighted cell (2, 2), and another weighted cell at (1, 2):

```
      x=0  1  2  3  4
y=0    .   .  #  .  .
y=1    .   .  #  .  .
y=2    S   5  5  .  E
y=3    .   .  #  .  .
y=4    .   .  #  .  .
```

- **The path, by hand.** The only way through the wall is (2, 2), and the only way into that is (1, 2), so every algorithm's path is (0,2) (1,2) (2,2) (3,2) (4,2): 5 nodes, costing 5 + 5 + 1 + 1 = 12.
- **Nodes visited, by hand**, taking neighbours up, right, down, left:
  - **BFS:** in the order they join the queue, until the end comes out: (0,2) (0,1) (1,2) (0,3) (0,0) (1,1) (2,2) (1,3) (0,4) (1,0) (3,2) (1,4) (3,1) (4,2), which is 14.
  - **Dijkstra's:** in order of cost. First the 9 cells left of the wall that cost 0 to 3, then (1,2) at 5, (2,2) at 10, (3,2) at 11, then (3,1) and the end, both at 12. (3,1) comes out first because it was pushed first. That makes 14.
  - **A*:** in order of f = g + h, with h = |x − 4| + |y − 2|: (0,2) with f 4; (0,1), (0,3), (1,1), (1,3) with f 6; (1,2), (0,0), (0,4), (1,0), (1,4) with f 8; then (2,2), (3,2) and the end with f 12. (3,1) and (3,3) have f 14, so they are never expanded. That makes 13.
- **No path.** With (2, 2) made into a wall, all three visit only the 10 cells left of the wall.
- The program matched the hand working exactly, including the order of every node expanded.

| Test (each for BFS, Dijkstra's and A*) | Checks |
|---|---|
| Path cost with weighted cells on the path | The path is the one above, with 2 weighted cells on it; `pathLength` 5 and `pathCost` 12 |
| `nodesVisited` equals the number of steps | The nodes are expanded in the hand-worked order, and `nodesVisited` equals the number of steps: 14, 14 and 13 |
| No path | Empty path; `pathLength` 0 and `pathCost` 0; `nodesVisited` equals the number of steps, 10 |
| Time 0 or more | Over 20 runs each, `timeElapsed` is always 0 or more. It varies between runs, so no exact value is tested |

**In the terminal.** `py tests/terminal_metrics.py` draws the hand-worked grid and prints the four metrics for each algorithm, with the expected values next to them, for the hand-worked grid, the same grid with no path, and the paper grid. Each row shows PASS when the first three match, `nodesVisited` equals the number of steps, and the time is 0 or more.

**Checking the tests against broken versions.** Every one was caught.

| Broken version | Tests failed |
|---|---|
| `nodesVisited` from the path instead of the steps | 6 |
| `pathLength` counts moves instead of nodes | 8 |
| `pathCost` includes the start | 8 |
| `pathCost` counts moves instead of weights | 4 |
| Time left in seconds | 2 |
| Clock started after `run()` | 1 |

After the hand-worked tests were added, the same broken versions failed 12, 11, 11, 7, 2 and 1 tests.

**Storing results for comparison (23 tests, part 2).** In `tests/test_comparison.py`, on the paper grid. The test asked for in the plan is the first in each half of the table.

| Test | Checks |
|---|---|
| Two algorithms, two entries | After running BFS and then A*, `comparisonResults` has two entries, "BFS" and "A*", each a `Metrics`: BFS (10, 4, 11) and A* (7, 6, 5) |
| All three | Three entries, in the order run; Dijkstra's (11, 6, 5) |
| Stored straight after Run | The stored `nodesVisited` and `pathLength` match the steps and path shown on screen 2 |
| Same algorithm again | Running A* again replaces its entry: still two entries, and a new `Metrics` with the same values |
| Run can't start | With no start or end, nothing is stored |
| Kept | Stop, Step Forward, Step Back, changing the mode and changing the algorithm keep the entries |

| Test | Checks |
|---|---|
| Edit empties it | After running BFS and A*, placing one wall empties `comparisonResults` |
| Every kind of edit | Placing or removing a wall, placing or removing a weight, moving the start and moving the end each empty it |
| Clear Grid and Resize | Each empties it |
| Rejected resize | "abc", 3 and 500 are rejected and keep the entries |
| Rules 1 to 3 | A click outside the grid, on the start, on the end, or on screen 2 (where it shows "Stop the visualisation to edit the grid") keeps the entries |
| Builds up again | After an edit, the next run starts a fresh dictionary with one entry |

**Checking the tests against broken versions.** Every one was caught.

| Broken version | Tests failed |
|---|---|
| Nothing stored after a run | 13 |
| Running again keeps the first entry (`setdefault`) | 1 |
| A5 left out: a click doesn't clear | 8 |
| Every click clears, even rules 1 to 3 | 2 |
| Clear Grid doesn't clear | 1 |
| Resize doesn't clear | 1 |
| Resize clears even when it is rejected | 3 |
| Stop clears | 11 |

**In the real window.** `runAlgorithm` changed, so the earlier real-window checks were run again: iteration 2 (36), the dropdown (10), the state panel (8), the iteration 3 wrap-up (7), the A* GUI (16) and the iteration 4 wrap-up. All passed, apart from T8, which fails as recorded in 4.6.

**Screen 3 (25 tests, part 3).** In `tests/test_results_screen.py`, on the paper grid.

| Test | Checks |
|---|---|
| Summary line | With a path: "Dijkstra's: 11 steps taken · Path length 6 · Path cost 5". With no path: ends "· No path found", with no path length |
| Table rows | An algorithm that ran shows its four values, with the time to 3 decimal places; one that didn't shows four dashes |
| View Results only on the last step | Hidden on every step before the last, shown on the last |
| No automatic switch | On the last step the program stays on screen 2 until View Results is pressed |
| Stepping back | Step Back from the last step hides the button; Step Forward shows it again |
| Ignored at other times | View Results does nothing before the last step, on screen 1, or after Play on the last step starts the replay again |
| Screen 3 layout | The summary, Back to Editor and the comparison table are shown; the playback buttons, live metrics, internal state panel and editing controls are hidden |
| Final grid | The path cells are yellow, and the start and end keep their colours |
| One row per algorithm | After Dijkstra's only: BFS, Dijkstra's, A* in that order, Dijkstra's filled, the other two dashes, and the table 3 rows high |
| Time | The time column matches the stored `timeElapsed` |
| Clicks blocked | A click on the grid on screen 3 changes nothing, shows "Press Back to Editor to edit the grid", and keeps the results |
| Back to Editor | Goes back to screen 1, with the comparison panel hidden; the walls, weights, start, end and `comparisonResults` are kept |
| A second algorithm | Dijkstra's, Back to Editor, then A*: two rows filled, (11, 6, 5) and (7, 6, 5), and BFS still dashes |
| All three | BFS (10, 4, 11), Dijkstra's (11, 6, 5) and A* (7, 6, 5), with no dashes |
| Edit after Back to Editor | Placing a wall empties the table, so only the next algorithm run is filled |
| Running again | After Back to Editor, Run opens screen 2 with the screen 3 parts hidden |

**Checking the tests against broken versions.** 19 of 20 were caught. They were run against `tests/test_results_screen.py` and `tests/test_controller.py`.

| Broken version | Tests failed |
|---|---|
| View Results shown on every step | 4 |
| View Results never hidden again | 2 |
| `viewResults()` works before the last step | 2 |
| `viewResults()` works from screen 1 | 0 (see below) |
| Screen not set to 3 | 2 |
| Internal state panel left showing on screen 3 | 1 |
| Summary: "No path found" never shown | 2 |
| Summary: path cost shows the steps instead | 2 |
| Not run shows zeros instead of dashes | 4 |
| Time to 1 decimal place | 2 |
| Only algorithms that ran get a row | 4 |
| Old rows not cleared | 2 |
| Table stays 1 row high | 1 |
| Rows sorted by name instead of in the dropdown's order | 5 |
| Back to Editor clears the results | 2 |
| Back to Editor clears the grid | 4 |
| Back to Editor does nothing | 3 |
| Comparison table left showing on screen 1 | 2 |
| Screen 3 shows the screen 2 rule 1 message | 6 |
| Clicks allowed on screen 3 | 6 |

The one not caught can't be caught by any test, because it doesn't change what the program does. On screen 1 there is no run loaded (Stop sets the current step to `None`), so the last-step check already stops `viewResults()` there, without the screen check.

**In the real window.** A new script ran 21 checks with real mouse clicks on the paper grid: running Dijkstra's, stepping to the last step, View Results appearing, Step Back and Step Forward hiding and showing it, opening screen 3, a blocked click, Back to Editor keeping the grid and results, then A* and BFS filling the other rows, and finally walling in the end for the no-path summary. All 21 passed. The earlier real-window checks were run again, since screen 2 has a new button: iteration 2 (36), the dropdown (10), the state panel (8), the iteration 3 wrap-up (7) and the A* GUI (16) all passed, and the iteration 4 wrap-up passed apart from T8, as before.

**Export Metrics (20 tests, part 4).** In `tests/test_export.py`, on the paper grid. An automated test can't click in the real save dialog, so `askSaveFilename()` is replaced by one that gives back a chosen file name, or an empty string for Cancel. The files are written for real, into a temporary folder that pytest makes for each test. T18's test data starts "after T17", so the T18 test runs T17 first and exports those same results.

| Test | Checks |
|---|---|
| Header | Exactly "Algorithm, Nodes visited, Path length, Path cost, Time (ms)" |
| Rows | One row per algorithm run, in the dropdown's order; algorithms not run are left out; with no results, only the header |
| Values | BFS (10, 4, 11), Dijkstra's (11, 6, 5), A* (7, 6, 5); the time to 3 decimal places; no path is written as length 0 and cost 0 |
| No blank lines | Each row ends with `\r\n` in the file, and `\r\r\n` never appears |
| Dijkstra's | The apostrophe doesn't make the `csv` module put quotes round the name |
| Existing file | Its old contents are replaced, not added to |
| The dialog | `asksaveasfilename` is called with `defaultextension=".csv"` and the program's window as its parent |
| The button | Labelled "Export Metrics"; on screen 3 at the top of the button panel, which is under the comparison table, with Try Another Grid and Back to Editor below it; not shown on screen 1 |
| `Metrics` class | `Metrics.exportCSV` exists, as in the notes under Figure 5 |
| Export from screen 3 | The file matches the table on screen, apart from the rows with dashes; the status bar says "Results saved to comparison.csv"; still on screen 3 |
| Cancel | No file; the status bar unchanged; still on screen 3; the results kept |
| `PermissionError` | `open` made to raise `PermissionError`, as when the file is open in Excel: the message is shown, no crash, still on screen 3 |
| `OSError` | A folder that doesn't exist (a real `FileNotFoundError`), and a folder chosen instead of a file (which Windows refuses with a real `PermissionError`): the message each time |
| After a failure | Exporting again to a good name works |
| Back to Editor | Exporting doesn't empty the results |
| T18 | After all three are run, the file has the header row, then BFS, Dijkstra's and A*, with every value matching the table on screen |

<img src="screenshots/iteration%205/tests_export_verbose.png" width="700">

**Checking the tests against broken versions.** Every one was caught. They were run against `tests/test_export.py` before and after the move into the `Metrics` class (problem 11), and all 8 were caught both times; the numbers are from the second run.

| Broken version | Tests failed |
|---|---|
| `newline=""` left out | 8 |
| Rows in the order run instead of the dropdown's order | 1 |
| Time to 2 decimal places | 8 |
| Path length and Path cost swapped in the header | 2 |
| Cancel not checked, so the empty name is passed to `open` | 1 |
| Only `PermissionError` caught, so a missing folder crashes | 1 |
| Nothing caught | 3 |
| The full path in the message instead of the file name | 2 |

**T17, the Figure 3 layout and Try Another Grid (8 tests, part 4).** Added to `tests/test_results_screen.py`, on the paper grid.

| Test | Checks |
|---|---|
| T17 | BFS, then Dijkstra's, then A*, going back with Back to Editor each time: the grid is identical before every run, and the table shows BFS (10, 4, 11), Dijkstra's (11, 6, 5) and A* (7, 6, 5), with a time in every row |
| Figure 3 layout | The summary line is in the bar above the grid, which fills the width; the right-hand column is on the right, with the comparison panel and then the button panel; the buttons are Export Metrics, Try Another Grid, Back to Editor, in that order |
| Button panel only on screen 3 | Not shown on screen 1 or on screen 2's last step; shown on screen 3 |
| Try Another Grid goes to screen 1 | Editing controls shown, screen 3 hidden, and the status bar back to "Place start & end, then press Run" |
| Grid cleared, size kept | Every cell empty, no start or end, still 5×5, and every cell drawn white again, so no path or visited colours are left |
| Results emptied | After BFS and A*, `comparisonResults` is empty |
| The table starts again | After Try Another Grid and the paper grid drawn again, only A* is filled in; BFS and Dijkstra's are dashes |
| The two buttons differ | Back to Editor keeps the grid and the results; Try Another Grid clears both |

<img src="screenshots/iteration%205/tests_results_screen_part4.png" width="700">

**Checking the tests against broken versions.** Every one was caught. They were run against `tests/test_results_screen.py` and `tests/test_export.py`.

| Broken version | Tests failed |
|---|---|
| Try Another Grid doesn't clear the grid | 4 |
| Try Another Grid doesn't leave screen 3 | 2 |
| Try Another Grid does the same as Back to Editor | 4 |
| Try Another Grid does nothing | 5 |
| Export Metrics below Try Another Grid | 2 |
| Back to Editor at the top of the panel | 2 |
| Right-hand column left showing on screen 1 | 3 |
| Button panel above the table | 2 |
| Right-hand column on the left | 1 |

**The status bar wrapping (10 tests, part 4).** In `tests/test_status_wrap.py`. The hidden window the tests use isn't sent `<Configure>` events, so the tests lay the window out and then call `wrapStatus()` themselves, as the real window would. The real window was checked separately (below).

| Test | Checks |
|---|---|
| Set up to wrap | `width=1`, the text lined up on the left, and `wrapStatus` bound to `<Configure>` |
| No wider (screens 1, 2 and 3) | A message three times the export error's length leaves the width the window asks for unchanged, on each screen |
| Wraps | That message makes the status bar taller, and the label still holds the whole message |
| Short message | Stays one line high |
| Wrap width | Equals the status bar's width less its border and padding |
| Follows the window | Changes when screen 3 makes the window wider, and still matches the status bar |
| Never 0 | With a width of 1 the wrap width is 1, not 0 or less |
| The export error | On screen 3, a failed export shows the message, and the window asks for no more width than before |

**Checking the tests against broken versions.** Every one was caught.

| Broken version | Tests failed |
|---|---|
| `width=1` left out | 2 |
| `wrapStatus` not bound to `<Configure>` | 1 |
| Border and padding not taken off | 2 |
| Wrap width allowed to reach 0 | 1 |
| `wrapStatus` does nothing | 3 |
| Text centred instead of on the left | 1 |

**In the real window.** The export script now has 25 checks. It uses the real Windows save dialog, which a small helper program answers (see problem 9).
- **T17, with real mouse clicks:** BFS, then Dijkstra's, then A* on the paper grid. View Results and Back to Editor were clicked with the real mouse each time, and the grid was checked to be the same before every run. The table showed BFS (10, 4, 11), Dijkstra's (11, 6, 5) and A* (7, 6, 5).
- **Layout:** Export Metrics was at the top of the button panel, which was below the table and to the right of the grid on the screen.

Then:
- Cancel: the dialog opened, and no file was written.
- T18: typing `t18_real` with no extension saved `t18_real.csv`. The file had the header row and the three rows, matching the table on screen, with no blank lines, and the status bar said "Results saved to t18_real.csv".
- The file was then locked the way Excel locks a file it has open (opened with no sharing allowed), and Export Metrics was pressed again with the same name. Windows asked whether to replace it, and the program showed the message, without crashing, stayed on screen 3, and left the file unchanged. Excel itself wasn't used, but the lock is the same kind.
- After the lock was released, exporting again worked.
- When the locked-file message appeared, the window kept exactly the same width, the status bar grew to two lines, and the wrap width had been set from the status bar's real width by the `<Configure>` event.
- Finally, Try Another Grid was clicked with the real mouse: screen 1, every cell empty, still 5×5, and `comparisonResults` empty.

All 25 passed. The screen 3 check from part 3 was also run again, since its buttons have moved: all 21 passed.

**Random maze (82 tests, part 5).** In `tests/test_maze.py`. Most tests run on 9 sizes (5, 6, 7, 8, 10, 25, 50, 99 and 100), so each counts several times. The mazes are made with fixed seeds, so a failure can be repeated. Whether a cell can be reached is checked with a short search written in the test file itself, not with the algorithms being compared. The button tests give the controller a `MazeGenerator` with a fixed seed, apart from the T20 test, which uses one with no seed, as the program does, so every click gives a new maze.

| Test | Checks |
|---|---|
| `lastRoom` | 5 → 4, 6 → 4, 7 → 6, 8 → 6, 99 → 98, 100 → 98 |
| Rooms open | Every cell with both coordinates even is open |
| Pillars | Every cell with both coordinates odd is a wall |
| Always solvable | Every open cell can be reached from the start |
| One route | Exactly 2r − 1 open cells for r rooms, so no loops |
| Rectangles | The same two checks on 5 × 100, 100 × 5, 20 × 31 and 31 × 20 |
| Even sizes | The last row and column are all walls |
| Odd sizes | The last row and column are used, and the very corner is open |
| Start and end | Start at (0, 0), end in the last room, both open |
| Replaces the old grid | Old weights, start and end are gone; every cell is a wall or empty |
| Stack and visited | The stack is empty at the end, and `visited` holds every room |
| Random | The same seed gives the same maze, a different seed a different one, and five mazes made with no seed are all different |
| Why a stack | On 99 × 99 the stack goes deeper than Python's recursion limit |
| T20 | On every size, 10 mazes each: BFS finds a path from the start to the end, through no walls, one cell at a time |
| Same path | On 7, 25 and 50, BFS, Dijkstra's and A* find exactly the same path, as there is only one route |
| The button | "Random Maze", straight after Clear Grid, only on screen 1 |
| Redraws | After a click, every cell on the canvas is the colour of its cell type, with the start and end coloured; the status bar shows the new message |
| A5 | A click empties `comparisonResults` |
| Other screens | `randomMaze()` does nothing on screens 2 and 3 |
| T20 through the program | 10 clicks, BFS run to the end each time: a path and "Finished" every time, and the mazes differ |
| Run straight away | After a click, A* can be run and its path goes from the start to the end |

**Checking the tests against broken versions.** Every one was caught. Each run stopped at the first failing test, so each shows 1 failed.

| Broken version | Tests failed |
|---|---|
| The wall between two rooms not opened | 1 |
| Moves one cell at a time instead of two | 1 |
| Looks at the bottom of the stack instead of the top | 1 |
| Always takes the first neighbour instead of a random one | 1 |
| End always in the very corner, even on an even size | 1 |
| `lastRoom` ignores even sizes | 1 |
| Old cells not turned into walls first | 1 |
| The button doesn't empty the results | 1 |
| The button doesn't redraw | 1 |
| Works on screens 2 and 3 | 1 |
| The button does nothing | 1 |

Versions that would loop forever, such as never popping the stack, weren't tried.

**In the terminal.** `py tests/terminal_t20.py` makes 10 mazes on the default 20 × 20 grid, with seeds 1 to 10 so the same mazes come out every time. It draws the first one with BFS's path, and prints the nodes visited and path length for each. All 10 found a path (screenshot in 5.5).

**In the real window.** A new script ran 33 checks with real mouse clicks, on the default 20 × 20 grid.
- **T20:** Random Maze was clicked 10 times. After each click it checked that the start was at (0, 0), the end at (18, 18), and the last row and column were walls. Then BFS was chosen, Run clicked, and the replay stepped to the end: BFS found a path from the start to the end every time, and the status bar said "Finished". Stop was clicked before the next maze. All 10 mazes were different.
- **Odd size:** after resizing to 25 × 25 and clicking Random Maze, the end was in the very corner, (24, 24), and the last row and column were used.
- **Largest grid:** a 100 × 100 maze was made without a crash.
- **Timing on 100 × 100:** building the maze took 21–27 ms, the whole button 764–777 ms, and Clear Grid 768–809 ms. In a second run the button took 417–648 ms and Clear Grid 681–817 ms. The redrawing varies from run to run, but building the maze itself stayed at 20–27 ms.

All 33 passed.

**Click-and-drag (44 tests, part 6).** In `tests/test_drag.py`. Tkinter doesn't deliver mouse events to the hidden window the tests use, so the tests call the click, drag and release methods directly, with the mouse positions a real drag would give: one pixel at a time from the centre of one cell to the centre of another, or one big jump. The real mouse was tested separately (below).

| Test | Checks |
|---|---|
| Bindings | `<Button-1>`, `<B1-Motion>` and `<ButtonRelease-1>` are bound on the canvas |
| `lineCells` | Along a row, a column, backwards, diagonally both ways, shallow and steep lines, and a single cell; on five lines in all directions, no gaps, the right ends and the right number of cells |
| Walls | A drag from an empty cell paints walls along the row; a drag from a wall removes them |
| One change per cell | Every pixel inside one cell leaves it a wall; each new cell is changed exactly once, in order; moves inside a cell don't look the cell up again |
| Paint, don't toggle | Back and forth three times leaves the cells painted; existing walls stay walls; empty cells stay empty when removing |
| Walls and weights | Painting walls covers weights, as a click does; removing walls leaves weights |
| Directions | Down a column and diagonally |
| Jumps | A jump of several cells in one event paints every cell between; a diagonal jump paints exactly the line; a jump over the start and end skips them; a jump back from off the grid paints only cells on it; a jump that removes walls |
| Weights | Weight mode paints weights, and a drag from a weight removes weights only |
| Set Start and Set End | The drag is ignored; only the pressed cell is the start (or end) |
| Rule 3 | The drag skips the start and end and carries on; a press on the start doesn't start a drag |
| Rule 2 | Off the grid and back on carries on; a press outside the grid doesn't start a drag |
| Rule 1 | No painting on screen 2 (with the rule 1 message) or screen 3; a drag that carries on into a run paints nothing more |
| Ending | Releasing ends the drag; each drag follows its own first click; a click that is turned down ends an earlier drag |
| Redrawing and A5 | Painted cells are redrawn; a drag that changes a cell empties `comparisonResults`; moving over cells already painted keeps them |

**Checking the tests against broken versions.** 12 of 14 were caught. Two timed out when the computer was busy (problem 24); run again on their own, both were caught.

| Broken version | Tests failed |
|---|---|
| `<B1-Motion>` not bound | 1 |
| `<ButtonRelease-1>` not bound | 1 |
| No same-cell check | 0 (see below) |
| Toggles instead of painting | 7 |
| Paints in Set Start and Set End too | 2 |
| Paints over the start and end | 2 |
| A turned-down click still starts a drag | 1 |
| Paints on screens 2 and 3 | 1 |
| Releasing doesn't end the drag | 1 |
| The drag doesn't empty the results | 1 |
| `lastDragCell` not updated | 1 |
| No line: only the cell under the mouse | 5 |
| The line leaves out the first new cell | 21 |
| Bresenham's step test `>=` changed to `>` | 0 (see below) |

The two not caught can't be caught by any test, because they don't change what the program does:
- **No same-cell check:** a move inside the same cell gives a line of one cell, and `[1:]` leaves that out, so nothing is painted either way. The check is kept because it makes the rule from the plan clear and skips working out the line.
- **`>` instead of `>=`:** this only changes which of two equally close cells is chosen when the line passes exactly halfway. Every line within 6 cells was compared: 28 came out different, and all 28 were still correct lines with no gaps.

Before the line was added, the first 11 broken versions were also run. Three weren't caught at first (no same-cell check, `lastDragCell` not updated, and a turned-down click still starting a drag), so two tests were added: moves inside one cell must not look the cell up again, and a turned-down click must end an earlier drag. Both versions were then caught.

**With the real mouse.** A new script dragged the real mouse across the program's window, moving it 2 pixels at a time, on a 20 × 20 grid. The first run, before the line was added, passed 11 of 12 checks:
- a wall drag along a row painted 16 walls with no gaps, and left the cells either side alone;
- a drag down column 2 that started on a wall, (2, 2), removed that wall and painted nothing; a drag down column 5 painted walls;
- a click without moving removed just that one wall;
- in Weight mode, a drag painted 7 weights along a row, and a drag starting on a weight removed 4 of them;
- dragging back and forth three times left the cells as walls;
- in Set Start mode the drag was ignored;
- a wall drag along the bottom row skipped the start and end and carried on;
- on screen 2 a drag changed nothing and showed the rule 1 message.

The one that failed was a drag on a 100 × 100 grid, which left gaps (problem 22, measured in 5.2). The line was added, and the script was changed so that the fast drags (2, 6, 12 and 24 pixels per event, and a fast diagonal) must paint every cell. That second run couldn't work because the screen was locked (problem 24). It was run in part 7, below.

**Polish (61 tests, part 7).** In `tests/test_polish.py`, with 3 more in `tests/test_screen2.py`. The tests place the start and end by clicking, as the user does.

| Test | Checks |
|---|---|
| Run greyed out | When the program opens; with only the start; with only the end. Enabled once both are placed, in either order. A greyed-out Run does nothing; an enabled one runs |
| Run after other actions | Moving the start keeps it enabled. Walls, weights, drags and clicks on the start or end don't change it. Clear Grid, Resize and Try Another Grid grey it out; a rejected resize leaves it as it was; Random Maze enables it; Stop and Back to Editor leave it enabled |
| Prompts on screen 1 | Nothing placed, only the start, only the end, both placed; after Clear Grid, Resize, Random Maze, Back to Editor and Try Another Grid; the resize errors |
| Prompts on screen 2 | "Press Play…" after Run; Running, Paused and stepping; Finished with and without a path, both pointing to View Results; a one-step run says Finished straight after Run |
| Prompts on screen 3 | The screen 3 prompt, which names two buttons that exist; the rule 1 messages on screens 2 and 3 |
| Prompts name real buttons | Set Start and Set End, named in the prompts, are the labels of the mode buttons |
| The safety net | `runAlgorithm` called directly without a start or end still shows the message and stays on screen 1 (3 tests in `tests/test_screen2.py`) |
| Data dictionary names | `PriorityQueue.insertionCounter` starts at 0 and goes up by one each push, and entries hold it as `insertionOrder`; Dijkstra's and A* keep g in `costArray` (and have no `cost`); every algorithm returns `finalPath` and keeps `steps` and `parent`; the visualiser has `finalPath` and no `path`; `expanded`, `heuristicMap` and `costArray` exist before the first run |
| Tidy code | No `print` calls in any program file, and a docstring for every file, class and function (`__init__` is covered by its class) |

**Letting go of the button (8 tests, part 7, in `tests/test_drag.py`).** Letting go further along paints up to that cell, with or without motion events first; letting go on the pressed cell or the last painted cell changes nothing more; letting go outside the grid paints up to the edge; nothing is painted after a turned-down click, on screen 2, or in Set Start mode.

**Checking the tests against broken versions.** Every one was caught, all 18. The full suite was run against the first 15, and `tests/test_drag.py` against the last 3.

| Broken version | Tests that failed |
|---|---|
| Run enabled with only the start or only the end (`or` instead of `and`) | 4 |
| Run never greyed out | 12 |
| Run greyed out the wrong way round | 69 |
| `showPrompt` doesn't update Run | 12 |
| Random Maze doesn't enable Run | 1 |
| Run not greyed out when the program opens | 2 |
| "Only the start" and "only the end" prompts swapped | 4 |
| "Ready" never shown | 5 |
| A one-step run says "Press Play" | 2 |
| "Paused" after Run, as before | 3 |
| "Finished" on screen 3, as before | 1 |
| A click doesn't update the prompt | 56 |
| Resize doesn't update the prompt | 2 |
| `insertionCounter` never goes up | 504 |
| The safety net in `runAlgorithm` removed | 5 |
| Letting go doesn't paint (the old `endDrag`) | 3 |
| Letting go paints only the cell let go on, not the line | 3 |
| The drag ended before the line is painted | 3 |

**With the real mouse again.** The drag script from part 6 was run with the screen unlocked. At first, fast drags on 100 × 100 still lost their last few cells (problem 30). After the fix, it passed all 21 checks three times in a row: every fast drag painted 90 of 90 cells at 2, 6, 12 and 24 pixels per event, nothing was painted on the rows either side, and the fast diagonal made a connected line with no gaps (problem 31). Its other checks are the ones listed above.

**The earlier real-window checks, run again.** Part 7 changed the controller, so every earlier real-window check was run again, each on its own (problems 32 and 33):

| Check | Result |
|---|---|
| Iteration 2 end to end (now also checks that Run is greyed out with no start or end, "Press Play…" after Run, and "Ready" after Stop) | 36 of 36 |
| Algorithm dropdown | 10 of 10 |
| Internal state panel | 8 of 8 |
| Iteration 3 (T5, T6, T9, T13, T14) | 7 of 7 |
| A* in the window | 16 of 16 |
| Iteration 4 (T7, T8, T9) | 3 of 4: T8 fails as it always has, as explained in iteration 4 |
| Screen 3 | 21 of 21 |
| Export Metrics, with the real save dialog | 25 of 25 |
| Random Maze | 33 of 33 |
| Click-and-drag with the real mouse | 21 of 21, three times |
| `py main.py` | Opens with no errors |

### 5.5 Evidence

All screenshots are in `screenshots/iteration 5/`. The code screenshots for every part are in 5.2 and the test-run screenshots in 5.4; this section has the program's output: the metrics in the terminal (part 1), screen 3 (parts 3 and 4), the exported CSV file and the error message (part 4), and the random mazes and T20 in the terminal (part 5). There are none for part 2, as nothing on screen showed `comparisonResults` until part 3; the tests in 5.4 are the evidence.

**Metrics in the terminal (part 1).** Every row matches the expected values.
- **The hand-worked grid:** all three cross both weighted cells, with a path of 5 nodes costing 12. A* visits 13 nodes, against 14 for the other two.
- **With no path:** the length and cost are 0, and all three visit 10 nodes.
- **The paper grid:** Dijkstra's and A* find the same path costing 5, but A* visits 7 nodes against 11. BFS's path is shorter (4 nodes) but costs 11, because it goes through the weights.
- **Times:** fractions of a millisecond, changing a little from run to run.

This screenshot replaces an earlier one that only showed the paper grid. That one was never committed.

<img src="screenshots/iteration%205/metrics_terminal_hand_grid_and_paper_grid.png" width="550">

**View Results on the last step (part 3).** Dijkstra's on the paper grid at step 11 of 11. View Results has appeared next to Stop, but the program is still on screen 2, so Step Back can still be used.

<img src="screenshots/iteration%205/view_results_button_on_last_step.png" width="550">

**Screen 3 after one run (part 3).** The summary line and the final grid with the path. Only Dijkstra's has been run, so BFS and A* show dashes. The grid was clicked, and the status bar shows the new rule 1 message.

<img src="screenshots/iteration%205/screen3_one_run_click_blocked.png" width="650">

**All three compared (part 3).** After Back to Editor twice, A* and then BFS were run on the same grid, so every row is filled. The summary and grid are for BFS, the last one run, whose path goes through the two weights. Dijkstra's and A* find the same cheaper path, with A* visiting 7 nodes against 11.

<img src="screenshots/iteration%205/screen3_all_three_compared.png" width="650">

**No path (part 3).** The end was walled in from screen 1. That edit emptied the table, so only BFS, run afterwards, is filled. The summary says "No path found", and the path length and cost are 0.

<img src="screenshots/iteration%205/screen3_no_path.png" width="650">

**Screen 3 laid out as in Figure 3, after T17 (part 4).** BFS, Dijkstra's and A* have been run on the paper grid, and the table shows all three. The summary line runs across the top, the grid is on the left, and on the right the button panel is under the table: Export Metrics at the top, straight under the table it exports, then Try Another Grid and Back to Editor. The part 3 screenshots above were taken before this change, so they show the old layout. A*'s time in this run, 3.347 ms, is much higher than usual (it is normally under half a millisecond). Times vary from run to run because other programs are sharing the computer, which is why no test checks an exact time.

<img src="screenshots/iteration%205/screen3_export_metrics_button.png" width="650">

**T18: the exported file (part 4).** The file saved from that screen, shown in a console with `type`. It has the header row from Section 10, then one row per algorithm, in the same order and with the same values as the table above, times included.

<img src="screenshots/iteration%205/t18_exported_csv_file.png" width="700">

**File open in another program (part 4).** The same file was locked the way Excel locks a file it has open, then exported to again. The status bar shows the message instead of the program crashing, and it stays on screen 3. The message is longer than the status bar, so it wraps onto a second line under the grid. The window is the same width as in the screenshot above.

<img src="screenshots/iteration%205/export_file_open_elsewhere_message.png" width="700">

**A random maze on the default 20 × 20 grid (part 5).** Just after Random Maze was clicked. 20 is even, so the last row and column are walls and the end is in the last room, (18, 18). The start and end are already placed, and the status bar says the maze is ready.

<img src="screenshots/iteration%205/maze_20x20_even_size.png" width="650">

**BFS on that maze (part 5).** The last step of the replay: BFS found the one route from the start to the end (yellow), after visiting 91 nodes. The blue cells are the dead ends it tried on the way.

<img src="screenshots/iteration%205/maze_bfs_path_found.png" width="550">

**An odd size, 25 × 25 (part 5).** The maze fills the whole grid, and the end is in the very corner, (24, 24).

<img src="screenshots/iteration%205/maze_25x25_odd_size.png" width="650">

**T20 in the terminal (part 5).** Ten mazes on 20 × 20 with BFS: a path is found every time. Maze 1 is drawn, with BFS's path as `*`.

<img src="screenshots/iteration%205/t20_terminal.png" width="550">

**Click-and-drag (part 6).** Drawn with the real mouse on 20 × 20. Each long wall was one drag. The wall along the top starts at x = 3 because a later drag down column 2 started on its first cell, (2, 2), so it removed that one wall. In the middle row, a click without moving removed the wall at (8, 8). The three weights are what is left of seven painted by one drag in Weight mode, after a drag starting on a weight removed four. On the bottom row, a wall drag went over the start (green) and end (red) without changing them and carried on. This was taken before the line was added, but a slow drag like these is the same either way.

<img src="screenshots/iteration%205/drag_walls_weights_start_end_20x20.png" width="650">

**The gaps that fast drags left (part 6, before the fix).** On 100 × 100, each row was one drag from x = 5 to x = 94, faster on each row down: 2, 6, 12 and 24 pixels per mouse event. Most cells were jumped over (problem 22). The same drags after the fixes are shown under part 7 below.

<img src="screenshots/iteration%205/drag_gaps_before_line_fix_100x100.png" width="650">

**The same fast drags after the fixes (parts 6 and 7).** The same four drags as above, 2, 6, 12 and 24 pixels per mouse event, now each paint every cell from x = 5 to x = 94, and the fast diagonal at the bottom has no gaps. Its steps show the line being drawn in pieces between the positions Windows reported (problem 31). Nothing is placed yet, so Run is greyed out and the status bar says what to do first.

<img src="screenshots/iteration%205/drag_no_gaps_after_fix_100x100.png" width="650">

**Only the start placed (part 7).** Run, at the top right, is greyed out, and the status bar asks only for what is missing: the end.

<img src="screenshots/iteration%205/prompt_start_only_run_greyed_out.png" width="650">

**Both placed (part 7).** The same grid after the end and a wall were placed. Run is enabled, and the status bar says it is ready.

<img src="screenshots/iteration%205/prompt_ready_run_enabled.png" width="650">

**Screen 3's prompt (part 7).** After BFS on that grid. The status bar says what screen 3's buttons do, instead of the "Finished" left over from screen 2. It wraps onto a second line, as in part 4.

<img src="screenshots/iteration%205/prompt_screen3.png" width="650">

### 5.6 Still to do

- **Update Figure 5** (the class diagram): add `exportCSV()` and `csvRows()` to the `Metrics` class.
- **Update Figure 7** (the data flow diagram): add the "exported metrics (CSV)" flow from the Metrics Calculator to the User.
- **Click-and-drag in the design:** add filling in the cells the mouse jumps over, with Bresenham's line algorithm, and painting up to where the button is let go (problem 30), as neither was in the plan.
- **Run greyed out (part 7):** this isn't in the design. Add it to screen 1's description (Section 2.3): Run is greyed out until both the start and end are placed. It helps SC1.
- **Status messages (part 7):** if the design lists the status bar's messages, change them to the "after" column of the table in 5.2.
- **Random maze in the design** (the text is ready in 5.2):
  - add the pseudocode and the sentence on why recursive backtracking was chosen to Section 4.2;
  - add `MazeGenerator` to Figure 5's notes;
  - add the `stack`, `visited` and `rng` rows to the data dictionary;
  - change T20's expected outcome to "a path is always found";
  - in Section 2.1, say that the start and end are placed in opposite corners and that on an even size the last row and column stay walls.
- **Update the table in Section 2.3** so Try Another Grid and Back to Editor have a row each: Try Another Grid clears the grid and the stored results and returns to the editor; Back to Editor keeps both (see 5.2).
