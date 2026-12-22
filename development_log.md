# Development Log

Iteration 1 (grid, editing and controls) is logged separately. This log starts at Iteration 2.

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
