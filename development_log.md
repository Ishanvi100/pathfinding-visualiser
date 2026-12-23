# Development Log

---

## Iteration 1: the grid, drawing it and editing it

**Date:** Monday 21 December 2026
**Aim:** Build the data model (`Node` and `Grid`), draw the grid in a Tkinter window, and let the user edit it by clicking: walls, weights, start and end, Clear and Resize. No algorithms yet.
**Success criteria covered:** SC1 and SC11 (placing start and end), SC2 (editing the grid with validation).

### What was built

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

#### How the main parts work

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

### Design decisions and changes from the design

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

### Mistakes found and fixed

These mistakes were in the code at some point while each part was being written. Each one was found by a failing test or by checking the code against the design, and fixed before that part was committed.

| # | Part | Mistake | What went wrong | How it was caught |
|---|---|---|---|---|
| 1 | Node | Constructor took `row, col` but stored them as `x, y` | Every node mirrored diagonally | Code review; tests now check `x` and `y` are stored correctly |
| 2 | Node | Attribute named `cell_type` | Didn't match the data dictionary (`cellType`) | Code review |
| 3 | Node | New type stored before it was checked | `"lava"` stayed in the node even though a `ValueError` was raised | New test: node unchanged after an invalid type |
| 4 | Node | Typed 5 directly; wall weight 9999; no branch for "empty" | Switching weighted back to empty kept weight 5; walls were "expensive" instead of impassable | New tests: back to empty resets the weight; walls |
| 5 | Node | Tests only tried values that work | Every bug above got through and the tests still passed | Comparing the tests with the spec |
| 6 | Grid | `[[None] * height] * width` (list multiplication) | One column list shared `width` times: setting a wall at (2, 3) turned the whole of row 3 into walls | "Set one wall, only one cell changes" test failed |
| 7 | Grid | `width < 5 and width > 100` | Never true, so 4 and 101 were accepted | Tests for 4 and 101 failed |
| 8 | Grid | `height <= 5 or height >= 100` | Rejected the limits 5 and 100 as well | Tests for 5 and 100 failed |
| 9 | `isValidPosition` | `<=` instead of `<` for the upper limit (off-by-one) | (10, 0), (0, 8), (10, 8) counted as valid on a 10 × 8 grid | 3 tests failed |
| 10 | `getNeighbours` | Never called `isValidPosition` | Right and bottom edges crashed with `IndexError`; left and top edges silently wrapped round (`nodes[-1]` is the last column), so (0, 0) had (9, 0) as a neighbour | 5 tests failed |
| 11 | Visualiser | `create_rectangle(x1, y1, cellWidth, cellHeight)` | Takes two corners, not a size, so every rectangle stretched back to (30, 30) and the last white cell covered almost everything | Whole window showed white |
| 12 | Visualiser | Colour taken only from `cellType` | Start and end drawn white, because they are stored as `grid.startNode`/`endNode`, not as cell types | Start and end cells showed white |
| 13 | Visualiser | Rectangles stored under `(y, x)` | Recolouring (10, 5) would change (5, 10); `KeyError` on non-square grids | Code review; tests now recolour cells by position |
| 14 | Controller | `x` and `y` swapped when working out the clicked cell | Every click landed on the mirrored cell; on a 10 × 8 grid some clicks did nothing | 8 controller tests failed |
| 15 | Controller | Weight mode always called `setWeight` | Clicking a weighted cell again didn't remove it (T2) | Weight toggle test failed |
| 16 | Controller | Old start cell not added to the cells to recolour | Moving the start left two green cells on screen (T3 "move the start") | Move-start test failed |

#### The code changes

**1. Node: `x` and `y` (`node.py`).** The constructor took `row, col` and stored `self.x = row`, `self.y = col`. A row is really the y position, so every node was mirrored diagonally. It now takes the coordinates by their real names:
```python
def __init__(self, x, y):
    self.x = x
    self.y = y
```

**2. Node: attribute name.** `self.cell_type` was renamed `self.cellType` everywhere, so the code matches data dictionary 8.1.

**3. Node: check before storing.** `setCellType` used to set `self.cellType = cellType` first and check it afterwards, so a bad value was kept even though an error was raised. The check now comes first, and nothing changes unless the value is valid:
```python
def setCellType(self, cellType):
    if cellType not in CELL_COSTS:
        raise ValueError(...)
    self.cellType = cellType
    self.weight = CELL_COSTS[cellType]
```

**4. Node: weights.** The `if`/`elif` chain typed `5` directly, gave walls `9999`, and had no branch for "empty". It was replaced by one table at the top of `node.py`, which every type is looked up in:
```python
EMPTY_COST = 1
WEIGHTED_COST = 5
CELL_COSTS = {
    "empty": EMPTY_COST,
    "wall": EMPTY_COST,
    "weighted": WEIGHTED_COST,
}
```
- Every type gets its weight from the table, so switching back to empty resets the weight to 1.
- Walls keep weight 1 because `getNeighbours` skips them; they are never entered.
- The same table is used for the validity check in change 3, so the list of valid types and their weights can't disagree.

**5. Node tests (`tests/test_node.py`).** Three tests were added:
- weighted → empty resets the weight to 1
- a cell can be set to "wall"
- a test run once each for `"lava"`, `""`, `"Wall"`, `None` and `5`, checking each raises a `ValueError` and leaves the node unchanged

**6. Grid: separate columns (`grid.py`).** `self.nodes = [[None] * height] * width` puts the same column list into the outer list `width` times. It was replaced by a nested loop that makes a new list for every column and a new `Node` for every cell:
```python
self.nodes = []
for x in range(width):
    column = []
    for y in range(height):
        column.append(Node(x, y))
    self.nodes.append(column)
```

**7. Grid: width check.** `and` was changed to `or`, because a width is invalid if it is too small *or* too big:
```python
if width < MIN_SIZE or width > MAX_SIZE:
```

**8. Grid: height check.** `<=` and `>=` were changed to `<` and `>`, so the limits 5 and 100 themselves are allowed:
```python
if height < MIN_SIZE or height > MAX_SIZE:
```

**9. `isValidPosition`.** The upper limits were changed from `<=` to `<`. A grid 10 wide has columns 0 to 9, so `x == width` is already off the edge:
```python
return 0 <= x < self.width and 0 <= y < self.height
```

**10. `getNeighbours`.** A bounds check was added before the cell is read, so off-grid positions are skipped instead of crashing or wrapping round:
```python
if not self.isValidPosition(x, y):
    continue
neighbour = self.nodes[x][y]
```

**11. Visualiser: rectangle corners (`visualiser.py`).** `create_rectangle` takes two corners, so the second corner is now the first corner plus one cell's size:
```python
rectangleId = self.canvas.create_rectangle(
    x1, y1, x1 + self.cellWidth, y1 + self.cellHeight,
    outline="grey",
)
```

**12. Visualiser: start and end colours.** A new `getColour` method checks for the start and end nodes before falling back to `cellType`. It uses `is` because it is checking for the very same `Node` object:
```python
def getColour(self, node):
    if node is self.grid.startNode:
        return COLOURS["start"]
    if node is self.grid.endNode:
        return COLOURS["end"]
    return COLOURS[node.cellType]
```

**13. Visualiser: dictionary key.** `self.rectangles[(y, x)]` was changed to `self.rectangles[(x, y)] = rectangleId`, the same order as `nodes[x][y]`.

**14. Controller: clicked cell (`controller.py`).** `event.x` is how far across the mouse is, so it gives the column `x`; `event.y` gives the row `y`. They were the wrong way round:
```python
x = int(event.x // self.visualiser.cellWidth)
y = int(event.y // self.visualiser.cellHeight)
```

**15. Controller: Weight mode toggles.** A check for an already-weighted cell was added, in the same shape as Wall mode:
```python
elif self.mode == "weight":
    if node.cellType == "weighted":
        node.setCellType("empty")
    else:
        self.grid.setWeight(node.x, node.y)
```

**16. Controller: old start recoloured.** Before the start moves, the old start is added to the list of changed cells, so `updateCell` redraws it white. This has to happen *before* `setStart`, because afterwards `startNode` already points at the new cell. The End branch does the same.
```python
elif self.mode == "start":
    if self.grid.startNode is not None:
        changed.append(self.grid.startNode)
    self.grid.setStart(node.x, node.y)
```

**Note:** the swapped x and y hid the other two controller mistakes, because most clicks went to the wrong cell anyway. Clicking cells where `x == y`, where swapping makes no difference, showed them up.

### Other problems found and how they were fixed

1. **Git line-ending warnings (LF/CRLF).** Added `.gitattributes` (`* text=auto`) and kept all files with Windows (CRLF) line endings.
2. **pytest deprecation warning from the `anyio` plugin.** Fixed by upgrading `anyio`.
3. **GUI tests sometimes skipped.** Creating a new Tk window for every test occasionally failed with a `TclError`, which skipped tests.
   - **Change:** `tests/conftest.py` now has two pytest fixtures.
     - `window` is created once for the whole test run (`scope="session"`). It makes one `tk.Tk()` and hides it with `withdraw()`.
     - `root` is used by each test. It hands over that same window, then destroys every widget in it afterwards, so each test starts with an empty window.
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
4. **Two tests were wrong, not the code.**
   - **Mode button test.** `button.cget("variable")` returns a Tk object, not a string, so comparing it with `modeVar` always failed. The test now compares both as names: `str(button.cget("variable")) == str(visualiser.modeVar)`.
   - **Rule 3 test.** It set the start and end in the grid but checked the colours without redrawing those cells. It now calls `visualiser.updateCell(...)` on them before checking.

### Testing

#### Automated tests

**142 tests, all passing** by the end of the day (`py -m pytest`).

| File | Tests | Covers |
|---|---|---|
| `test_node.py` | 9 | Default values, weights for each type, invalid types rejected and node unchanged |
| `test_grid.py` | 59 | Size limits (0, 4, 5, 100, 101, 500), one wall changes one cell, valid positions, neighbours (middle, corners, edges, walls, weights), setters, start/end rules, `clear()` |
| `test_visualiser.py` | 7 | `updateCell` changes only one rectangle, start/end colours, weight label placed, kept once, removed |
| `test_controller.py` | 37 | Pixel → cell on both sides of a cell boundary, decision table 9.1 rules 1–4 in every mode, moving start/end recolours the old cell |
| `test_controls.py` | 30 | Mode buttons, Clear Grid, Resize at 5 and 100, rejected at 0, 4, 101, 500 and non-numbers, status messages |

#### Test plan results

All tests were run in the real window using real mouse clicks and button presses.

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

**Notes on the tests:**
- **T19 tested width only, as the plan says.** The same limits for height, and non-number input like "abc", are covered by the automated tests in `tests/test_controls.py`.
- **At 100 columns each cell is only 6 pixels wide** (`T19c_width_100.png`), because the canvas stays 600 × 600. It works, but it is hard to click: a point for the evaluation.

#### Evidence (`screenshots/iteration 1/`)

| Test | Screenshots |
|---|---|
| T1 | `T1_before.png`, `T1_after.png` |
| T2 | `T2_before.png`, `T2_after_first_click.png`, `T2_after_second_click.png` |
| T3 | `T3_start_and_end.png`, `T3_start_moved.png` |
| T19 | `T19_width_0.png`, `T19_width_500.png`, `T19a_width_4.png`, `T19b_width_5.png`, `T19c_width_100.png`, `T19d_width_101.png` |

### Carried forward to Iteration 2

- Recheck T1 ("can't be walked through") once BFS exists. **Done in Iteration 2: passed.**
- Rule 1 of decision table 9.1 can't happen yet, because there is only one screen. **Done in Iteration 2: T16 passed.**

---

## Iteration 2: BFS and the replay screen

**Date:** 22 December 2026
**Aim:** Add the first pathfinding algorithm (Breadth-First Search) and a second screen that replays its search one step at a time, with Play/Pause, Step Forward/Back, a speed slider, Stop, a live metrics panel, a status line and a colour legend.
**Success criteria covered:** SC2 (editing is blocked during a visualisation), SC6 (playback controls), SC9 (live metrics).

### What was built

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
| 7 | Wrap-up testing; Rule 1 message fix (see Problems) | `controller.py`, `tests/test_screen2.py` | not yet committed |

#### How the main parts work

- **Step record (8.6).** Each `Step` stores only what changed: the step number, the node expanded, the nodes added to the frontier, a snapshot of up to 20 queue entries, and the queue size. A 100×100 grid can produce 10,000 steps, so storing a full copy of the grid at every step would waste memory.
- **BFS.** A `deque` queue, a `visited` set and a `parent` dictionary. It records one `Step` per node expanded, stops when the end node is expanded, and rebuilds the path by following `parent` back from the end. BFS ignores weights and counts cells only.
- **Replay (4.2).** `displayStateAt(grid, steps, i, path)` works out each node's state at step `i` ("untouched", "frontier", "visited" or "path"). Colours then come from decision table 9.2, which checks start/end first so the start stays green even though it is "visited".
  - **Step Forward** applies one more step and recolours only the cells that changed.
  - **Step Back** rebuilds from step 0 and redraws once.
- **Play / Pause.** Play schedules the next step with `root.after(speed, playTick)` and saves the ID. Pause cancels it with `after_cancel`. If a timer is already running, Play does nothing, which stops a second press from starting a second timer and doubling the speed.
- **Speed slider.** It is read every time the timer fires, so moving it takes effect from the next step without restarting.
- **Stop.** Cancels the timer, throws away the steps, and goes back to the editor. Rule 1 of decision table 9.1 now switches on and off with the screen.
- **Live metrics panel (SC9).**
  - Algorithm name.
  - Nodes visited so far: `i + 1`.
  - Frontier size: `steps[i].queueSize`.
  - "Step (i + 1) of len(steps)".
- **Status line (SC6).** "Running…" while playing. "Paused" after Run, Pause, Step Forward or Step Back. "Finished" on the last step, or "Finished – no path found" when there is no path (T9).
- **Legend.** Seven swatches (Start, End, Wall, Weighted (5), Frontier, Visited, Path), taken from the same colour table as the grid so they cannot disagree.

### Design decisions and changes from the design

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

### Problems found and how they were fixed

**Summary of the code changes:**

| # | Problem | Code before | What happened | Code after | Result after the change |
|---|---|---|---|---|---|
| 1 | Pressing Play twice | `play()` had no check for a timer already running (tested by taking the check out) | Two timers ran at once: two timer IDs, and 18 steps in 200 ms at 20 ms per step, where one timer can manage at most 10 | `play()` starts with `if self.isPlaying(): return`, where `isPlaying()` is `self.afterId is not None` | One timer only; the double-timer tests pass |
| 2 | Rule 1 message wiped while playing (T16) | `self.updateStatus()` at the end of `playTick`, so it ran on every tick | The T16 screenshot showed "Running…" instead of the message, which was overwritten within 200 ms | `self.updateStatus()` moved inside the `else` branch, so it only runs on the last step | Message still showing 1 s (5 steps) after the click; T16 passes; 2 tests added |
| 3 | Stop button moved sideways | `tk.Label(controls, text="")`, so the label grew with its text | "Step 1 of 9" was 61 px wide and "Step 10000 of 10000" was 85 px, pushing Stop along | `tk.Label(panel, text="", width=19, anchor="w")` | Same width for every step number |
| 3 | The test for problem 3 | Compared the Stop button's `winfo_x()` before and after | Passed even without the fix, because the hidden test window never gives widgets real positions | Compares `label.winfo_reqwidth()` for three different texts | Fails without the fix (61 px against 85 px), passes with it |
| 4 | Text encoding | `controller.py` saved as cp1252 | Python couldn't load the file, so every test that imports it failed | Same code, saved as UTF-8 | All tests pass |
| 5 | Misleading screenshot | Screenshot script jumped to the last step in code | Screenshot showed "Paused" on the last step | Retaken by pressing Step Forward to the end (no app code changed) | Screenshot shows "Finished" |

**Details:**

1. **Double-speed playback (the most common bug here).** Pressing Play twice could start two timers.
   - **Code (`controller.py`):** the ID returned by `root.after` is kept in `self.afterId`, which is `None` when nothing is scheduled. `play()` checks it first and returns straight away if a timer is already waiting:
     ```python
     def isPlaying(self):
         return self.afterId is not None

     def play(self):
         if self.isPlaying():
             return
         ...
         self.afterId = visualiser.root.after(visualiser.getSpeed(), self.playTick)
     ```
   - **Keeping the ID up to date:**
     - `playTick` sets `self.afterId = None` as soon as it runs, because that timer has now fired, and then saves the ID of the next one.
     - `pause()` calls `root.after_cancel(self.afterId)` and sets it back to `None`.
   - **Checking the test:** the test was run against a copy of the code without the `if self.isPlaying(): return` check, and it failed: two timer IDs, and 18 steps in 200 ms at 20 ms per step, where one timer can manage at most 10. With the check in place it passes.
2. **Rule 1 message disappeared while playing (found during T16).** Every timer tick rewrote the status as "Running…", so a blocked click's message was replaced within one step. At 50 ms it would only flash.
   - **Change (`controller.py`):** `playTick` used to call `self.updateStatus()` at the end of every tick. That call was moved inside the `else` branch, so it only runs on the last step, when the status really changes to "Finished".
     ```python
     if visualiser.currentStep < len(visualiser.steps) - 1:
         self.afterId = visualiser.root.after(visualiser.getSpeed(), self.playTick)
     else:
         visualiser.setPlaying(False)
         self.updateStatus()   # was outside the if/else, so it ran every tick
     ```
   - "Running…" is still shown, because `play()` sets it once when Play is pressed.
   - The status is still updated on Play, Pause, a step button and the last step. The message now stays until the next button press or the end of the run.
   - Two tests were added. One checks that the message is still there after three ticks; the other checks that it changes to "Finished" when the run ends.
3. **The Stop button moved as the step number grew.** "Step 9" and "Step 150" are different widths.
   - **Change (`visualiser.py`):** the label was given a fixed width of 19 characters, enough for "Step 10000 of 10000" (the most a 100×100 grid can produce), with the text lined up on the left:
     ```python
     self.stepLabel = tk.Label(panel, text="", width=19, anchor="w")
     ```
     The other metrics labels were later given fixed widths the same way.
   - **The test was changed too.** The first version compared the Stop button's position before and after, but it passed even without the fix, because the hidden test window never gives widgets real positions. It now sets the label to "Step 1 of 9", "Step 150 of 375" and "Step 10000 of 10000", and checks `label.winfo_reqwidth()` (the width the label asks for) is the same each time. Without the fix it fails (61 px against 85 px).
4. **Text encoding.** One edit saved `controller.py` in the Windows default encoding (cp1252) instead of UTF-8, which broke the "…" in `RUNNING = "Running…"` and the "–" in `FINISHED_NO_PATH`. Python refused to load the file, so the tests failed straight away. The file was read back as cp1252 and saved again as UTF-8; no code changed. Every `.py` file was then checked to open as UTF-8.
5. **A misleading screenshot.** One screenshot showed "Paused" on the last step, because the screenshot script jumped there in code, which skips the status update. No button in the app does that. It was retaken by pressing Step Forward to the end, and showed "Finished".

### Testing

#### Automated tests

**349 tests, all passing** (`py -m pytest`).

| File | Tests | Covers |
|---|---|---|
| `test_algorithms.py` | 95 | Step and Algorithm classes; the 5×5 paper trace step by step; T4; T9; path validity on 6 hand-made and 50 random grids |
| `test_bfs.py` | 21 | Shortest paths, walls, weights ignored, no path, step order, snapshot limit, 100×100 grid under 2 s |
| `test_replay.py` | 19 | `displayStateAt`, table 9.2 colours, Step Forward equal to a full rebuild at every step, Step Back |
| `test_screen2.py` | 61 | Run, Play / Pause, the double-timer bug, Step buttons, speed slider, Stop, metrics, status line, Rule 1 |
| `test_legend.py` | 11 | Legend entries, colours, position, matches what is drawn |
| Iteration 1 files | 142 | Node, Grid, Visualiser, Controller, Controls (still passing) |

**5×5 paper trace.** BFS produced exactly the same 10 steps as the hand trace: the same node expanded, the same nodes joining the queue in the same order, the same queue afterwards and the same queue size. It also gave the same path, (0,0) → (0,1) → (0,2) → (1,2) → (2,2). The end joined the queue at step 7 but was not expanded until step 10, as noted on the trace.

#### Test plan results

All of these were run in the real window, using real mouse clicks on the canvas and the actual buttons.

| No. | Test description / purpose | Test data (input) | Expected outcome | SC | Actual outcome | Pass / Fail |
|---|---|---|---|---|---|---|
| T1 (recheck) | Wall can't be walked through | 20×20; start (2,10), end (17,10); wall clicked in column 9 from row 3 to 17; Run, step to the end | BFS path goes around the wall | SC2 | Path of 32 cells goes over the top of the wall (crosses column 9 at row 2) and never enters a wall cell. A straight line would be 16 cells. | Pass |
| T4 | Shortest path on an open grid | Open 10×10, start (0,0), end (9,9) | Path of 19 nodes | – | Path of 19 nodes; status "Finished" | Pass |
| T9 | Walled-in start | Start (5,10) with walls on all four sides; end (15,10) | Empty path, a "no path found" message, no crash or hang | – | Status "Finished – no path found", "Step 1 of 1", empty path; Play does nothing; no crash or hang | Pass |
| T12 | Pause and resume mid-run | Run, Play at 100 ms, Pause after about 10 steps, wait, Play | Freezes exactly where paused, then continues from the same step | SC6 | Paused on Step 11. After 1.5 s it was still Step 11, with all 400 cell colours and the metrics unchanged, status "Paused". Play went on to Steps 12 then 13, status "Running…". | Pass |
| T13 | Step forward | Step Forward clicked 15 times instead of Play | One node expanded and coloured per click; panel and metrics update each time | SC6 | Every click moved exactly one step and turned exactly one new node blue (the node recorded for that step). Nodes visited, frontier size and step number updated every click; ended at "Nodes visited: 16, Step 16 of 257". | Pass |
| T14 | Step back | Step Forward 10 times, then Step Back 3 times | Grid, panel and metrics exactly match step 7 from the way forward | SC6 | Ended on step index 7 ("Step 8 of 257"). All 400 cell colours, the metrics and the status were identical to step 7 on the way forward, and the two screenshots match pixel for pixel. | Pass |
| T15 | Change speed mid-run | Play at 500 ms, then move the slider to 50 ms while it plays | Speed changes immediately without restarting | SC6 | 2.0 steps/s at 500 ms, then 20.0 steps/s after the change. The step number kept rising (Step 1 → 5 → 53), so the run did not restart. | Pass |
| T16 | Edit grid while a visualisation is open | Click cell (14,4) while playing, then while paused | Click rejected; message says to stop the visualisation first (table 9.1, Rule 1) | SC2 | Both times the cell stayed empty and the status showed "Stop the visualisation to edit the grid". While playing, the message was still showing 1 s (5 steps) later and playback carried on. The first run of this test found the message being wiped by the next tick (Problem 2); it passed after the fix. | Pass |

**Notes on the tests:**
- **T14 numbering.** "Step 7" in the test is step index 7. The app labels steps from 1, so the label reads "Step 8 of 257". Ten presses forward from Step 1 reach Step 11, and three back reach Step 8. The screenshot on the way forward was taken at the same point (after 7 presses), and the two match exactly.
- **T13 and T14 "internal state panel".** That panel (the queue snapshot) is not built yet, so these tests checked the grid colours, the metrics panel and the status line. They should be rerun once the panel exists.
- **T15 slider.** The slider was moved by setting its value, which is what dragging does. The step rate was measured over 2 seconds before and after the change.

#### Evidence (`screenshots/iteration 2/`)

| Test | Screenshots |
|---|---|
| T1 recheck | `T1_recheck_wall_placed.png`, `T1_recheck_path_around_wall.png` |
| T4 | `T4_open_10x10_path.png` |
| T9 | `T9_walled_in_start.png` |
| T12 | `T12_paused.png`, `T12_resumed.png` |
| T13 | `T13_after_5_clicks.png`, `T13_after_15_clicks.png` |
| T14 | `T14_step7_on_the_way_forward.png`, `T14_after_10_forward.png`, `T14_step7_after_3_step_backs.png` |
| T15 | `T15_slow_500ms.png`, `T15_fast_50ms.png` |
| T16 | `T16_click_while_playing.png`, `T16_click_while_paused.png` |

**How screen 2 developed.** The same views were saved at each stage:

| Stage | Suffix | Added |
|---|---|---|
| 1 | `_stage1_run_button` | Run, Step Back, Step Forward, step label |
| 2 | `_stage2_play_slider_stop` | Play / Pause, speed slider, Stop |
| 3 | `_stage3_metrics_status` | Live metrics panel and status line |
| 4 | `_stage4_legend` | Colour legend |

The editing screen did not change until the legend, so its first three stages share one screenshot (`_stages1to3`).

### Still to do / carried forward

- **Internal state panel** (queue snapshot). It is needed to fully check T13 and T14.
- **T14 wording.** Consider changing "step 7" to "Step 8" (as shown on screen), or to "forward 9 times, back 3 times", so the label matches the test.
- **A blocked click's message** stays until the next button press or the end of the run. If it should clear after a few seconds instead, that would be a small change.

---

## Iteration 3: Dijkstra's algorithm (in progress)

**Started:** Wednesday 23 December 2026
**Aim:** Add Dijkstra's algorithm, which takes cell weights into account, starting with the priority queue it needs.

### What was built

| # | Part | Files | Commit |
|---|---|---|---|
| 2 | `PriorityQueue` class | `algorithms.py`, `tests/test_priority_queue.py` | not yet committed |
| 3 | Dijkstra's algorithm, plus `size()` and `firstEntries()` on `PriorityQueue` for the `Step` record | `algorithms.py`, `tests/test_dijkstra.py` | not yet committed |

#### How the main parts work

- **PriorityQueue.** Three methods: `push(node, priority)`, `pop()`, which returns the node, and `isEmpty()`.
  - **Inside:** a plain list kept in heap order by Python's `heapq` module, plus an insertion counter. Each entry is stored as `(priority, counter, node)`, as in the design.
  - **Why the counter is needed.** When two entries have the same priority, Python compares the next item in the tuple to decide which comes first.
    - Without the counter, that next item would be the node itself. `Node` objects can't be compared, so the program would crash with a `TypeError`.
    - With the counter, the entry pushed first always wins a tie, and two nodes are never compared.
  - **Same node more than once.** The queue allows the same node to be pushed more than once with different priorities. Dijkstra's needs this when it finds a cheaper route to a node it has already queued; the cheaper copy comes out first.
  - **Two helper methods were added for Dijkstra's `Step` records:**
    - `size()` gives `queueSize`.
    - `firstEntries(limit)` gives the first entries in the order `pop()` would return them, for `queueSnapshot`. It uses `heapq.nsmallest`, because the heap list is only partly sorted and can't simply be read from the front.
- **Dijkstra's.** A subclass of `Algorithm` that follows the pseudocode line by line.
  - **Setup:** every node starts with cost `float('inf')`, and the start has cost 0. Python can compare a whole number with infinity directly.
  - **Main loop:** the cheapest node is popped from the priority queue.
    - If it is already in the `expanded` set, it is an out-of-date entry and is skipped, with no step recorded.
    - Otherwise it is added to `expanded`.
    - For each neighbour that is not a wall and not yet expanded, `newCost = cost[current] + neighbour.weight`. If this is cheaper than the neighbour's cost, the cost and parent are updated, the neighbour is pushed, and it is added to `newFrontier`.
  - **Stopping:** it stops when the end node is expanded. If the queue runs out first, there is no path.
  - **Snapshot:** each queue entry is recorded as `(node, g, None, g)`. Dijkstra's has no heuristic, so `h` is `None` and `f = g`.
  - **Weights:** the cost of a move is the weight of the cell stepped onto: 1 for empty, 5 for weighted.

### Problems found and how they were fixed

**Summary of the changes:**

| # | Test | Original version | What happened | Why | What changed | Result after the change |
|---|---|---|---|---|---|---|
| 1 | PriorityQueue: ties mixed with other priorities | Tied items named "a5", "c5", "e5", pushed in that order | **Passed** even with the counter taken out | The names were pushed in alphabetical order, so comparing names gave the same order as the counter | Tied items renamed "z5", "x5", "v5" (reverse alphabetical) | Fails without the counter, passes with it |
| 1 | PriorityQueue: 1,000 random items | Item values 0, 1, 2… pushed in increasing order | **Passed** even with the counter taken out | Comparing the numbers gave the same order as the counter | Values pushed as `-i` (counting down) | Fails without the counter, passes with it |
| 2 | Dijkstra's: start next to end | `assert len(steps) == 2` | **Failed**: `3 == 2` | (2, 1), above the start, also costs 1 and is found first, so it is expanded before the end. The algorithm was right; the test was wrong. | `assert positions(step.currentNode for step in steps) == [(2, 2), (2, 1), (3, 2)]` | Passes |
| 2 | Dijkstra's: out-of-date entries really happen | Grid with a weighted cell at (1, 0); `assert pushes > len(algorithm.expanded)` | **Failed**: `36 > 36` (no node pushed twice) | With cell weights, out-of-date entries can't happen. None appeared on 2,000 random grids (see below). | Replaced by 3 tests: two use `DoublePushQueue` to force out-of-date entries, and one checks that normal weights never create them | All 3 pass |

**No change was made to `algorithms.py` for any of these.** In every case the test was wrong, not the code, so the test was corrected. The original versions of the two Dijkstra's tests were rerun against the final `algorithms.py`: they still fail the same way (`3 == 2` and `36 > 36`), and the replacement tests pass against that same code.

**Details:**

1. **Two tests passed when they should have failed.** To check that the tests really depend on the counter, they were run against a copy of `PriorityQueue` with the counter taken out, storing `(priority, node)` instead.
   - **First result:** only 2 of the 11 tests failed:
     - "same priority comes out in the order it went in"
     - "nodes with the same priority never get compared"
   - **Why the other two passed:**
     - "Ties mixed with other priorities" used names "a5", "c5" and "e5" for the tied items. These were pushed in alphabetical order, so comparing the names gave the same order as the counter.
     - "1,000 random items" used item numbers 0, 1, 2… pushed in increasing order, so comparing the numbers again gave the same order as the counter.
   - Both tests were checking tie order by luck, not because of the counter.
   - **Fix:** the tied items now go in the opposite order to how they sort ("z5", "x5", "v5", and negative numbers counting down). Without the counter they would come out in the wrong order.
   - **Second result:** without the counter, 4 tests fail: the two above plus the two rewritten tests.
   - **Change that makes them pass:** `push` stores `(priority, self.counter, node)` and then adds 1 to `self.counter`, and `pop` unpacks all three. When two priorities are equal, the lower counter (the item pushed first) wins, and the nodes are never compared. With this in place, all 11 pass.

2. **Two Dijkstra's tests failed the first time. Both were mistakes in the tests, not in the algorithm.**
   - **"Start next to end" expected 2 steps but got 3.**
     - With the start at (2, 2) and the end at (3, 2), the cell above the start, (2, 1), is found first and also costs 1.
     - Ties come out in the order they were found, so (2, 1) is expanded before the end.
     - The algorithm was right. The test's `assert len(steps) == 2` was replaced by a check of the exact nodes expanded:
       ```python
       assert positions(step.currentNode for step in steps) == [(2, 2), (2, 1), (3, 2)]
       ```
   - **"Out-of-date entries really happen" found none.**
     - The test grid was meant to create an out-of-date entry by reaching a weighted cell first by an expensive route, then by a cheaper one. It didn't.
     - The algorithm was then run on 2,000 random grids with walls and weights, and **not one produced an out-of-date entry**.
     - **The reason:** the cost of a move is the weight of the cell being entered, so every route into a cell adds the same amount at the last step. Dijkstra's expands nodes cheapest first, so the first time a cell is found, it is found from the cheapest neighbour that can reach it. That first cost can never be beaten, so no node is ever pushed twice.
     - **Decision:** the skip line is kept. It is in the pseudocode, it costs nothing, and it keeps Dijkstra's correct if the cost rules ever change, for example to diagonal moves.
     - **How it is tested now:** the test was replaced.
       - A test-only class, `DoublePushQueue`, pushes every entry twice, which forces an out-of-date copy of every node:
         ```python
         class DoublePushQueue(PriorityQueue):
             def push(self, node, priority):
                 super().push(node, priority)
                 super().push(node, priority)
         ```
       - The test swaps it in with pytest's `monkeypatch.setattr("algorithms.PriorityQueue", DoublePushQueue)`, so Dijkstra's uses it without any change to `algorithms.py`.
       - The tests then check that each node is still expanded once, that no extra steps are recorded, and that the steps and path are the same as with the normal queue.
       - A separate test records that, with normal cell weights, no node is ever pushed twice: every push is either expanded or still in the queue at the end.

### Testing

#### Automated tests

**451 tests, all passing** (`py -m pytest`), including 11 in `tests/test_priority_queue.py` and 91 in `tests/test_dijkstra.py`.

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

The three tests asked for in the plan are "lowest priority first", "same priority, order it went in" and "`isEmpty` before and after popping".

**Dijkstra's tests (`tests/test_dijkstra.py`, 91 tests):**

| Area | Checks |
|---|---|
| Basics | Subclass of `Algorithm` named "Dijkstra"; missing start or end rejected; open 10×10 gives 19 cells (cost 18); start next to end; every cost starts at infinity and the start at 0; parent of the start is `None` |
| Weights | Goes round weights when that is cheaper (cost 6, not 16); goes through a weight when there is no other way (cost 8); a weighted end is counted once; on a row of weights BFS takes fewer cells but costs 26, while Dijkstra's costs 8 |
| Cheapest path | On 40 random grids (walls and weights), the path is valid and its cost equals the cheapest possible, worked out separately by Bellman-Ford |
| Expanded set | Each node expanded once on a hand-made grid and on 20 random weighted grids; out-of-date entries are skipped and record no step; normal cell weights never create out-of-date entries |
| Order | Nodes come out cheapest first; equal costs come out in the order found (up, right, down, left) |
| Steps | First step expands the start; last step expands the end with an empty frontier; numbered from 1; `newFrontier` never holds an expanded node or a wall |
| Snapshot | Entries are `(node, g, None, g)` in pop order; capped at 20 while `queueSize` is not; the first entry is the node expanded next |
| No path | Walled-in start gives an empty path and one step; a wall splitting the grid expands each of the 50 reachable cells once |
| Other | Running twice starts fresh; the grid is not changed; a 100×100 grid with 3,000 weights finishes in under 2 seconds |

**Checking the tests against broken versions.** The tests were run against three copies of Dijkstra's, each with one thing broken:

| Broken version | Tests that failed | Change in the code that makes them pass |
|---|---|---|
| Skip line for out-of-date entries removed | 2: `test_out_of_date_entries_are_skipped` and `test_no_step_is_recorded_for_a_skipped_entry` (the two that force out-of-date entries) | After `current = priorityQueue.pop()`, the line `if current in self.expanded: continue` skips any node already expanded, before a step is recorded |
| Every cell costs 1, so weights are ignored | 19 | `newCost = self.cost[current] + neighbour.weight`, so entering a weighted cell adds 5 instead of 1 |
| Queue pops the highest cost first | 40 | `PriorityQueue.push` stores the priority as it is, so `heapq` (which always takes the smallest first) pops the lowest cost first |

All three were caught. With these lines in place, all 91 pass. These counts were checked a second time by rerunning each broken version, and came out the same: 2, 19 and 40.

### Still to do

- Add Dijkstra's to the GUI, so it can be chosen and replayed on screen 2.
