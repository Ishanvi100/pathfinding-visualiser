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

| Part | Mistake | What went wrong | How it was caught | Fix |
|---|---|---|---|---|
| Node | Constructor took `row, col` but stored them as `x, y` | Every node mirrored diagonally | Code review; tests now check `x` and `y` are stored correctly | Constructor takes `x, y` |
| Node | Attribute named `cell_type` | Didn't match the data dictionary (`cellType`) | Code review | Renamed to `cellType` |
| Node | New type stored before it was checked | `"lava"` stayed in the node even though a `ValueError` was raised | New test: node unchanged after an invalid type | Check first, then store |
| Node | Typed 5 directly; wall weight 9999; no branch for "empty" | Switching weighted back to empty kept weight 5; walls were "expensive" instead of impassable | New tests: back to empty resets the weight; walls | Weights come from the `CELL_COSTS` table |
| Node | Tests only tried values that work | Every bug above got through and the tests still passed | Comparing the tests with the spec | Added tests for `"lava"`, `""`, `"Wall"`, `None`, `5` |
| Grid | `[[None] * height] * width` (list multiplication) | One column list shared `width` times: setting a wall at (2, 3) turned the whole of row 3 into walls | "Set one wall, only one cell changes" test failed | Nested loop, so every column and node is separate |
| Grid | `width < 5 and width > 100` | Never true, so 4 and 101 were accepted | Tests for 4 and 101 failed | `or` |
| Grid | `height <= 5 or height >= 100` | Rejected the limits 5 and 100 as well | Tests for 5 and 100 failed | `<` and `>` |
| `isValidPosition` | `<=` instead of `<` for the upper limit (off-by-one) | (10, 0), (0, 8), (10, 8) counted as valid on a 10 × 8 grid | 3 tests failed | `0 <= x < width` |
| `getNeighbours` | Never called `isValidPosition` | Right and bottom edges crashed with `IndexError`; left and top edges silently wrapped round (`nodes[-1]` is the last column), so (0, 0) had (9, 0) as a neighbour | 5 tests failed | Skip positions off the grid |
| Visualiser | `create_rectangle(x1, y1, cellWidth, cellHeight)` | Takes two corners, not a size, so every rectangle stretched back to (30, 30) and the last white cell covered almost everything | Whole window showed white | `x1 + cellWidth, y1 + cellHeight` |
| Visualiser | Colour taken only from `cellType` | Start and end drawn white, because they are stored as `grid.startNode`/`endNode`, not as cell types | Start and end cells showed white | `getColour` checks start and end first |
| Visualiser | Rectangles stored under `(y, x)` | Recolouring (10, 5) would change (5, 10); `KeyError` on non-square grids | Code review; tests now recolour cells by position | Key is `(x, y)`, matching `nodes[x][y]` |
| Controller | `x` and `y` swapped when working out the clicked cell | Every click landed on the mirrored cell; on a 10 × 8 grid some clicks did nothing | 8 controller tests failed | `x` from `event.x`, `y` from `event.y` |
| Controller | Weight mode always called `setWeight` | Clicking a weighted cell again didn't remove it (T2) | Weight toggle test failed | Toggle weighted ↔ empty |
| Controller | Old start cell not added to the cells to recolour | Moving the start left two green cells on screen (T3 "move the start") | Move-start test failed | Save the old start and recolour it |

**Note:** the swapped x and y hid the other two controller mistakes, because most clicks went to the wrong cell anyway. Clicking cells where `x == y`, where swapping makes no difference, showed them up.

### Other problems found and how they were fixed

1. **Git line-ending warnings (LF/CRLF).** Added `.gitattributes` (`* text=auto`) and kept all files with Windows (CRLF) line endings.
2. **pytest deprecation warning from the `anyio` plugin.** Fixed by upgrading `anyio`.
3. **GUI tests sometimes skipped.** Creating a new Tk window for every test occasionally failed with a `TclError`, which skipped tests. The fix was one hidden Tk window shared by all tests (`tests/conftest.py`); the widgets are cleared after each test.
4. **Two tests were wrong, not the code.**
   - A mode button test compared a Tk variable object with a string. It now compares the names.
   - A Rule 3 test checked colours without redrawing the cells first. It now calls `updateCell`.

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

1. **Double-speed playback (the most common bug here).** Pressing Play twice could start two timers.
   - **Fix:** `play()` returns straight away if `afterId` already holds a timer.
   - **Checking the test:** the test was run against a copy of the code with that check removed, and it failed: two timer IDs, and 18 steps in 200 ms at 20 ms per step, where one timer can manage at most 10. With the check in place it passes.
2. **Rule 1 message disappeared while playing (found during T16).** Every timer tick rewrote the status as "Running…", so a blocked click's message was replaced within one step. At 50 ms it would only flash.
   - **Fix:** the status is now only written when it actually changes: on Play, Pause, a step button, and the last step.
   - Two tests were added. The message now stays until the next button press or the end of the run.
3. **The Stop button moved as the step number grew.** "Step 9" and "Step 150" are different widths.
   - **Fix:** the label has a fixed width.
   - The first test for this passed even without the fix, because the hidden test window never gives widgets real positions. It was rewritten to compare the label's own width, and was checked to fail without the fix (61 px against 85 px).
4. **Text encoding.** One edit saved `controller.py` in the Windows default encoding instead of UTF-8, which broke the "…" and "–" characters. The tests failed straight away. The file was re-saved as UTF-8, and every file was checked.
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

#### How the main parts work

- **PriorityQueue.** Three methods: `push(node, priority)`, `pop()`, which returns the node, and `isEmpty()`.
  - **Inside:** a plain list kept in heap order by Python's `heapq` module, plus an insertion counter. Each entry is stored as `(priority, counter, node)`, as in the design.
  - **Why the counter is needed.** When two entries have the same priority, Python compares the next item in the tuple to decide which comes first.
    - Without the counter, that next item would be the node itself. `Node` objects can't be compared, so the program would crash with a `TypeError`.
    - With the counter, the entry pushed first always wins a tie, and two nodes are never compared.
  - **Same node more than once.** The queue allows the same node to be pushed more than once with different priorities. Dijkstra's needs this when it finds a cheaper route to a node it has already queued; the cheaper copy comes out first.

### Problems found and how they were fixed

1. **Two tests passed when they should have failed.** To check that the tests really depend on the counter, they were run against a copy of `PriorityQueue` with the counter taken out, storing `(priority, node)` instead.
   - **First result:** only 2 of the 11 tests failed:
     - "same priority comes out in the order it went in"
     - "nodes with the same priority never get compared"
   - **Why the other two passed:**
     - "Ties mixed with other priorities" used names "a5", "c5" and "e5" for the tied items. These were pushed in alphabetical order, so comparing the names gave the same order as the counter.
     - "1,000 random items" used item numbers 0, 1, 2… pushed in increasing order, so comparing the numbers again gave the same order as the counter.
   - Both tests were checking tie order by luck, not because of the counter.
   - **Fix:** the tied items now go in the opposite order to how they sort ("z5", "x5", "v5", and negative numbers counting down). Without the counter they would come out in the wrong order.
   - **Second result:** without the counter, 4 tests fail: the two above plus the two rewritten tests. With the counter, all 11 pass.

### Testing

#### Automated tests

**360 tests, all passing** (`py -m pytest`), including 11 new ones in `tests/test_priority_queue.py`.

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

### Still to do

- **Queue size and contents.** Dijkstra's `Step` records need the queue size (`queueSize`) and the first 20 entries in order (`queueSnapshot`). `PriorityQueue` has no way to give either yet, because the plan lists only three methods.
- Dijkstra's algorithm itself.
