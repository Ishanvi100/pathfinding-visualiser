from types import SimpleNamespace
from tkinter import font as tkfont
from tkinter import ttk

import pytest

from algorithms import MAX_SNAPSHOT
from controller import Controller
from grid import Grid
from node import Node
from test_dijkstra import HAND_TRACE
from visualiser import NO_VALUE, STATE_ROWS, Visualiser, formatValue, moreText, stateRow


@pytest.fixture
def app(root):
    grid = Grid(10, 10)
    visualiser = Visualiser(root, grid)
    controller = Controller(grid, visualiser)
    yield grid, visualiser, controller
    controller.pause()


def shown(widget):
    return widget.winfo_manager() == "pack"


def choose(visualiser, name):
    visualiser.algorithmMenu.current(visualiser.algorithmMenu.cget("values").index(name))


def setPaperGrid(controller, visualiser):
    # The paper grid from the hand trace, built through the controller.
    grid = Grid(5, 5)
    controller.grid = grid
    visualiser.setGrid(grid)
    for x, y in [(4, 0), (1, 3)]:
        grid.setObstacle(x, y)
    for x, y in [(1, 1), (2, 1), (1, 2), (2, 2)]:
        grid.setWeight(x, y)
    grid.setStart(0, 1)
    grid.setEnd(3, 1)
    visualiser.redrawAll()
    return grid


def handRows(stepNumber):
    # The hand trace's queue for a step, as the table should show it. The
    # trace is in (row, column); the table shows (x, y), the same as the code.
    queue = HAND_TRACE[stepNumber - 1][3]
    return [(f"({col}, {row})", str(g), "0", str(g)) for (row, col), g in queue]


def expectedRows(step):
    return [stateRow(entry) for entry in step.queueSnapshot]


def more(visualiser):
    return visualiser.moreLabel.cget("text")


# --- Formatting ---

def test_none_is_shown_as_a_dash():
    assert formatValue(None) == NO_VALUE == "–"


def test_numbers_are_shown_as_they_are_including_zero():
    assert formatValue(0) == "0"
    assert formatValue(5) == "5"
    assert formatValue(18) == "18"


def test_a_row_shows_the_node_as_x_comma_space_y():
    assert stateRow((Node(3, 4), 7, 0, 7)) == ("(3, 4)", "7", "0", "7")


def test_a_bfs_row_has_dashes_for_g_h_and_f():
    assert stateRow((Node(3, 4), None, None, None)) == ("(3, 4)", "–", "–", "–")


def fakeStep(snapshotLength, queueSize):
    return SimpleNamespace(queueSnapshot=[None] * snapshotLength, queueSize=queueSize)


@pytest.mark.parametrize("queueSize, text", [
    (0, ""), (1, ""), (19, ""), (20, ""), (21, "and 1 more"), (35, "and 15 more"),
])
def test_and_n_more_only_when_the_queue_has_more_than_twenty(queueSize, text):
    assert moreText(fakeStep(min(MAX_SNAPSHOT, queueSize), queueSize)) == text


# --- The panel ---

def test_panel_is_a_treeview_with_node_g_h_f_columns(app):
    _, visualiser, _ = app
    table = visualiser.stateTable
    assert isinstance(table, ttk.Treeview)
    assert list(table.cget("columns")) == ["node", "g", "h", "f"]
    assert [table.heading(key, "text") for key in table.cget("columns")] == ["Node", "g", "h", "f"]
    # Headings only: no empty tree column down the left.
    assert [str(part) for part in table.cget("show")] == ["headings"]


def test_table_has_room_for_twenty_rows(app):
    _, visualiser, _ = app
    assert int(visualiser.stateTable.cget("height")) == STATE_ROWS == MAX_SNAPSHOT


def test_rows_are_tall_enough_for_the_text(app):
    # Found in the real window: the default row height clipped the text.
    _, visualiser, _ = app
    style = visualiser.stateTable.cget("style")
    rowHeight = int(ttk.Style(visualiser.root).lookup(style, "rowheight"))
    assert rowHeight >= tkfont.nametofont("TkDefaultFont").metrics("linespace")


@pytest.mark.parametrize("scaling", [1.0, 2.0])
def test_columns_fit_the_biggest_values_at_any_screen_scaling(root, scaling):
    # A high-DPI screen makes the font more pixels wide, so the columns must
    # be measured in the font, not fixed in pixels. 2.0 is like a 200% screen.
    oldScaling = root.tk.call("tk", "scaling")
    root.tk.call("tk", "scaling", scaling)
    try:
        visualiser = Visualiser(root, Grid(10, 10))
        font = tkfont.nametofont("TkDefaultFont")
        assert int(visualiser.stateTable.column("node", "width")) > font.measure("(100, 100)")
        for key in ["g", "h", "f"]:
            assert int(visualiser.stateTable.column(key, "width")) > font.measure("49995")
    finally:
        root.tk.call("tk", "scaling", oldScaling)


def test_panel_is_hidden_on_screen_1(app):
    _, visualiser, _ = app
    assert not shown(visualiser.statePanel)


def test_panel_is_shown_on_screen_2_to_the_right_of_the_grid(app):
    grid, visualiser, controller = app
    grid.setStart(0, 0)
    grid.setEnd(9, 9)
    controller.runAlgorithm()
    assert shown(visualiser.statePanel)
    assert visualiser.statePanel.pack_info()["side"] == "right"
    packed = visualiser.root.pack_slaves()
    assert packed.index(visualiser.statePanel) < packed.index(visualiser.canvas)


def test_stop_hides_the_panel_and_empties_it(app):
    grid, visualiser, controller = app
    grid.setStart(0, 0)
    grid.setEnd(9, 9)
    controller.runAlgorithm()
    controller.stepForward()
    controller.stop()
    assert not shown(visualiser.statePanel)
    assert visualiser.stateRows() == []
    assert more(visualiser) == ""


# --- What it shows ---

def test_dijkstras_on_the_paper_grid_matches_the_hand_trace_at_every_step(app):
    grid, visualiser, controller = app
    setPaperGrid(controller, visualiser)
    choose(visualiser, "Dijkstra's")
    controller.runAlgorithm()
    for stepNumber in range(1, len(HAND_TRACE) + 1):
        assert visualiser.stateRows() == handRows(stepNumber)
        assert more(visualiser) == ""
        controller.stepForward()


def test_step_1_of_the_paper_grid_shows_the_three_pushed_nodes(app):
    grid, visualiser, controller = app
    setPaperGrid(controller, visualiser)
    choose(visualiser, "Dijkstra's")
    controller.runAlgorithm()
    assert visualiser.stateRows() == [
        ("(0, 0)", "1", "0", "1"),
        ("(0, 2)", "1", "0", "1"),
        ("(1, 1)", "5", "0", "5"),
    ]


def test_stepping_back_shows_the_earlier_queue_again(app):
    grid, visualiser, controller = app
    setPaperGrid(controller, visualiser)
    choose(visualiser, "Dijkstra's")
    controller.runAlgorithm()
    for _ in range(7):
        controller.stepForward()
    assert visualiser.stateRows() == handRows(8)
    controller.stepBack()
    controller.stepBack()
    assert visualiser.stateRows() == handRows(6)


def test_playing_updates_the_table_on_every_tick(app):
    grid, visualiser, controller = app
    setPaperGrid(controller, visualiser)
    choose(visualiser, "Dijkstra's")
    controller.runAlgorithm()
    controller.play()
    for stepNumber in range(2, 5):
        controller.playTick()
        assert visualiser.stateRows() == handRows(stepNumber)
    controller.pause()


def test_bfs_rows_show_dashes_for_g_h_and_f(app):
    grid, visualiser, controller = app
    grid.setStart(4, 4)
    grid.setEnd(9, 9)
    controller.runAlgorithm()
    rows = visualiser.stateRows()
    # From (4, 4) BFS adds up, right, down, left.
    assert rows == [("(4, 3)", "–", "–", "–"), ("(5, 4)", "–", "–", "–"),
                    ("(4, 5)", "–", "–", "–"), ("(3, 4)", "–", "–", "–")]


def test_end_step_with_an_empty_queue_shows_no_rows(app):
    grid, visualiser, controller = app
    for x, y in [(4, 3), (5, 4), (4, 5), (3, 4)]:
        grid.setObstacle(x, y)
    grid.setStart(4, 4)
    grid.setEnd(9, 9)
    choose(visualiser, "Dijkstra's")
    controller.runAlgorithm()
    assert visualiser.stateRows() == []
    assert more(visualiser) == ""


@pytest.mark.parametrize("algorithmName", ["BFS", "Dijkstra's", "A*"])
def test_big_queue_shows_twenty_rows_and_and_n_more(app, algorithmName):
    grid, visualiser, controller = app
    visualiser.widthEntry.delete(0, "end")
    visualiser.widthEntry.insert(0, "40")
    visualiser.heightEntry.delete(0, "end")
    visualiser.heightEntry.insert(0, "40")
    controller.resizeGrid()
    grid = controller.grid
    grid.setStart(20, 20)
    grid.setEnd(0, 0)
    choose(visualiser, algorithmName)
    controller.runAlgorithm()
    sawMore = sawShort = False
    while True:
        step = visualiser.steps[visualiser.currentStep]
        rows = visualiser.stateRows()
        assert rows == expectedRows(step)
        assert len(rows) <= 20
        if step.queueSize > 20:
            sawMore = True
            assert len(rows) == 20
            assert more(visualiser) == f"and {step.queueSize - 20} more"
        else:
            sawShort = True
            assert more(visualiser) == ""
        if not controller.visualiser.stepForward():
            break
    assert sawMore and sawShort


# --- Refreshed whenever the step index changes ---

def panelMatchesStep(visualiser):
    step = visualiser.steps[visualiser.currentStep]
    return visualiser.stateRows() == expectedRows(step) and more(visualiser) == moreText(step)


@pytest.mark.parametrize("algorithmName", ["BFS", "Dijkstra's", "A*"])
def test_panel_follows_every_way_the_step_changes(app, algorithmName):
    grid, visualiser, controller = app
    grid.setStart(2, 2)
    grid.setEnd(9, 9)
    grid.setWeight(4, 4)
    controller.updateRunButton()  # set straight on the grid, so Run is enabled as a click would
    choose(visualiser, algorithmName)

    visualiser.runButton.invoke()                 # Run: step 1
    assert visualiser.currentStep == 0 and panelMatchesStep(visualiser)
    for _ in range(5):
        visualiser.stepForwardButton.invoke()     # Step Forward
        assert panelMatchesStep(visualiser)
    for _ in range(3):
        visualiser.stepBackButton.invoke()        # Step Back
        assert panelMatchesStep(visualiser)
    assert visualiser.currentStep == 2

    visualiser.playButton.invoke()                # Play, then each tick
    for _ in range(4):
        controller.playTick()
        assert panelMatchesStep(visualiser)
    visualiser.playButton.invoke()                # Pause: same step, same rows
    assert visualiser.currentStep == 6 and panelMatchesStep(visualiser)

    while visualiser.stepForwardButton.cget("state") == "normal":
        visualiser.stepForwardButton.invoke()     # to the last step
    assert visualiser.isLastStep() and panelMatchesStep(visualiser)
    visualiser.playButton.invoke()                # Play at the end restarts at step 1
    assert visualiser.currentStep == 0 and panelMatchesStep(visualiser)
    controller.pause()

    visualiser.stopButton.invoke()                # Stop: emptied
    assert visualiser.stateRows() == [] and more(visualiser) == ""


@pytest.mark.parametrize("algorithmName", ["BFS", "Dijkstra's", "A*"])
def test_stepping_back_from_the_end_to_the_start_shows_each_steps_queue(app, algorithmName):
    grid, visualiser, controller = app
    grid.setStart(0, 0)
    grid.setEnd(9, 9)
    for y in range(8):
        grid.setWeight(5, y)
    choose(visualiser, algorithmName)
    controller.runAlgorithm()
    while visualiser.stepForward():
        pass
    seen = [visualiser.currentStep]
    while visualiser.stepBackButton.cget("state") == "normal":
        visualiser.stepBackButton.invoke()
        assert panelMatchesStep(visualiser)
        seen.append(visualiser.currentStep)
    assert seen == list(range(len(visualiser.steps) - 1, -1, -1))


def test_step_back_reads_the_stored_step_and_changes_nothing(app):
    # The panel only reads steps[i]: stepping back and forward again gives
    # the same rows, and the stored snapshots are left as they were.
    grid, visualiser, controller = app
    grid.setStart(0, 0)
    grid.setEnd(9, 9)
    choose(visualiser, "Dijkstra's")
    controller.runAlgorithm()
    before = [list(step.queueSnapshot) for step in visualiser.steps]
    for _ in range(10):
        controller.stepForward()
    rowsAtStep11 = visualiser.stateRows()
    for _ in range(4):
        controller.stepBack()
    for _ in range(4):
        controller.stepForward()
    assert visualiser.stateRows() == rowsAtStep11
    assert [list(step.queueSnapshot) for step in visualiser.steps] == before


# --- BFS: the queue in order, with dashes ---

def nodeOf(row):
    x, y = row[0].strip("()").split(", ")
    return int(x), int(y)


def test_bfs_panel_shows_the_queue_first_in_first_out(app):
    # Worked out from the steps alone: the queue after each step is the one
    # before it, minus the node taken from the front, plus the new frontier
    # added at the back. The table must show that order.
    grid, visualiser, controller = app
    grid.setStart(5, 5)
    grid.setEnd(0, 0)
    for x, y in [(3, 3), (3, 4), (6, 7), (7, 7)]:
        grid.setObstacle(x, y)
    visualiser.redrawAll()
    controller.runAlgorithm()
    queue = [(5, 5)]
    while True:
        step = visualiser.steps[visualiser.currentStep]
        assert queue.pop(0) == (step.currentNode.x, step.currentNode.y)
        queue += [(node.x, node.y) for node in step.newFrontier]
        rows = visualiser.stateRows()
        assert [nodeOf(row) for row in rows] == queue[:20]
        assert all(row[1:] == ("–", "–", "–") for row in rows)
        assert more(visualiser) == (f"and {len(queue) - 20} more" if len(queue) > 20 else "")
        if not visualiser.stepForward():
            break


def test_bfs_top_row_is_the_next_node_taken(app):
    grid, visualiser, controller = app
    grid.setStart(0, 0)
    grid.setEnd(9, 9)
    controller.runAlgorithm()
    steps = visualiser.steps
    for i in range(len(steps) - 1):
        visualiser.showStep(i)
        following = steps[i + 1].currentNode
        assert nodeOf(visualiser.stateRows()[0]) == (following.x, following.y)
