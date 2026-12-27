"""Part 3 of iteration 5: screen 3, Results and Comparison.

The View Results button only shows on the last step of the replay, so the
user can still step back before moving on. Screen 3 shows a summary line,
the final grid with the path, and a comparison table with one row per
algorithm (dashes for algorithms not run on this grid yet). Back to Editor
keeps the grid and comparisonResults.
"""
import pytest

from controller import (EDITING_SCREEN, RESULTS_EDIT_BLOCKED_MESSAGE, RESULTS_SCREEN,
                        VISUALISATION_SCREEN, Controller)
from grid import Grid
from metrics import Metrics
from visualiser import COLOURS, NO_VALUE, NOT_RUN_NOTE, Visualiser, comparisonRow, summaryText
from test_comparison import choose, click, paperGrid, runThenStop

DASHES = (NO_VALUE,) * 4
# The paper grid's Dijkstra's path, not counting the start and end.
PATH_CELLS = [(0, 0), (1, 0), (2, 0), (3, 0)]


@pytest.fixture
def app(root):
    grid = Grid(5, 5)
    visualiser = Visualiser(root, grid)
    controller = Controller(grid, visualiser)
    paperGrid(controller)
    yield controller.grid, visualiser, controller
    controller.pause()


def shown(widget):
    return widget.winfo_manager() == "pack"


def colour(visualiser, x, y):
    return visualiser.canvas.itemcget(visualiser.rectangles[(x, y)], "fill")


def runToEnd(controller, name):
    choose(controller.visualiser, name)
    controller.runAlgorithm()
    while controller.visualiser.stepForward():
        pass
    controller.updateStatus()


def openResults(controller, name):
    runToEnd(controller, name)
    controller.visualiser.viewResultsButton.invoke()


def blockOff(controller):
    # Walls on all four sides of the end (3, 1), so there is no path.
    for x, y in [(3, 0), (2, 1), (4, 1), (3, 2)]:
        controller.grid.setObstacle(x, y)
    controller.visualiser.redrawAll()


# --- The summary line and table rows (no window needed) ---

def test_summary_with_a_path():
    assert summaryText("Dijkstra's", Metrics(11, 6, 5, 0.3)) == \
        "Dijkstra's: 11 steps taken · Path length 6 · Path cost 5"


def test_summary_with_no_path():
    assert summaryText("BFS", Metrics(9, 0, 0, 0.1)) == "BFS: 9 steps taken · No path found"


def test_row_for_an_algorithm_that_ran():
    assert comparisonRow("A*", Metrics(7, 6, 5, 0.12345)) == ("A*", "7", "6", "5", "0.123")


def test_row_for_an_algorithm_not_run_is_dashes():
    assert comparisonRow("BFS", None) == ("BFS",) + DASHES


# --- The View Results button ---

def test_view_results_hidden_until_the_last_step(app):
    _, visualiser, controller = app
    choose(visualiser, "Dijkstra's")
    controller.runAlgorithm()
    assert not shown(visualiser.viewResultsButton)
    while not visualiser.isLastStep():
        assert not shown(visualiser.viewResultsButton)
        controller.stepForward()
    assert shown(visualiser.viewResultsButton)


def test_view_results_does_not_switch_screen_by_itself(app):
    _, visualiser, controller = app
    runToEnd(controller, "Dijkstra's")
    assert controller.currentScreen == VISUALISATION_SCREEN
    assert shown(visualiser.playbackControls)
    assert not shown(visualiser.resultsControls)


def test_stepping_back_from_the_last_step_hides_view_results(app):
    _, visualiser, controller = app
    runToEnd(controller, "Dijkstra's")
    controller.stepBack()
    assert not shown(visualiser.viewResultsButton)
    controller.stepForward()
    assert shown(visualiser.viewResultsButton)


def test_view_results_hidden_on_a_one_step_run_until_it_is_the_last(app):
    # Start next to the end: the run is short, and step 0 can be the last step.
    grid, visualiser, controller = app
    grid.setEnd(1, 0)
    grid.setStart(0, 0)
    choose(visualiser, "BFS")
    controller.runAlgorithm()
    assert shown(visualiser.viewResultsButton) == visualiser.isLastStep()


def test_view_results_ignored_before_the_last_step(app):
    _, visualiser, controller = app
    choose(visualiser, "Dijkstra's")
    controller.runAlgorithm()
    controller.viewResults()
    assert controller.currentScreen == VISUALISATION_SCREEN
    assert not shown(visualiser.resultsControls)


def test_view_results_ignored_on_the_editing_screen(app):
    _, visualiser, controller = app
    controller.viewResults()
    assert controller.currentScreen == EDITING_SCREEN
    assert not shown(visualiser.resultsControls)


def test_view_results_ignored_while_replaying(app):
    # Play from the last step starts again at step 0, so View Results is gone
    # and the replay carries on.
    _, visualiser, controller = app
    runToEnd(controller, "Dijkstra's")
    controller.play()
    assert not shown(visualiser.viewResultsButton)
    controller.viewResults()
    assert controller.currentScreen == VISUALISATION_SCREEN
    assert controller.isPlaying()


# --- Screen 3 ---

def test_view_results_opens_screen_3(app):
    _, visualiser, controller = app
    openResults(controller, "Dijkstra's")
    assert controller.currentScreen == RESULTS_SCREEN
    assert shown(visualiser.resultsControls)
    assert shown(visualiser.comparisonPanel)
    assert not shown(visualiser.playbackControls)
    assert not shown(visualiser.metricsPanel)
    assert not shown(visualiser.statePanel)
    assert not shown(visualiser.editingControls)


def test_summary_line_on_screen_3(app):
    _, visualiser, controller = app
    openResults(controller, "Dijkstra's")
    assert visualiser.summaryLabel.cget("text") == \
        "Dijkstra's: 11 steps taken · Path length 6 · Path cost 5"


def test_summary_line_with_no_path(app):
    _, visualiser, controller = app
    blockOff(controller)
    openResults(controller, "BFS")
    assert visualiser.summaryLabel.cget("text").endswith("· No path found")
    assert "Path length" not in visualiser.summaryLabel.cget("text")


def test_final_grid_shows_the_path(app):
    _, visualiser, controller = app
    openResults(controller, "Dijkstra's")
    for x, y in PATH_CELLS:
        assert colour(visualiser, x, y) == COLOURS["path"]
    assert colour(visualiser, 0, 1) == COLOURS["start"]
    assert colour(visualiser, 3, 1) == COLOURS["end"]


def test_one_row_per_algorithm_with_dashes_for_the_others(app):
    _, visualiser, controller = app
    openResults(controller, "Dijkstra's")
    rows = visualiser.comparisonRows()
    assert [row[0] for row in rows] == ["BFS", "Dijkstra's", "A*"]
    assert rows[0][1:] == DASHES
    assert rows[1][1:4] == ("11", "6", "5")
    assert rows[2][1:] == DASHES
    assert visualiser.comparisonTable.cget("height") == 3


def test_time_column_matches_the_stored_metrics(app):
    _, visualiser, controller = app
    openResults(controller, "Dijkstra's")
    stored = controller.comparisonResults["Dijkstra's"].timeElapsed
    assert visualiser.comparisonRows()[1][4] == f"{stored:.3f}"


def test_not_run_note_is_shown(app):
    _, visualiser, controller = app
    openResults(controller, "Dijkstra's")
    assert visualiser.notRunLabel.cget("text") == NOT_RUN_NOTE


def test_clicks_on_screen_3_are_blocked(app):
    grid, visualiser, controller = app
    openResults(controller, "Dijkstra's")
    click(controller, 4, 4)
    assert grid.getNode(4, 4).cellType == "empty"
    assert visualiser.statusLabel.cget("text") == RESULTS_EDIT_BLOCKED_MESSAGE
    assert "Dijkstra's" in controller.comparisonResults


# --- Back to Editor ---

def test_back_to_editor_returns_to_screen_1(app):
    _, visualiser, controller = app
    openResults(controller, "Dijkstra's")
    visualiser.backToEditorButton.invoke()
    assert controller.currentScreen == EDITING_SCREEN
    assert shown(visualiser.editingControls)
    assert not shown(visualiser.resultsControls)
    assert not shown(visualiser.comparisonPanel)


def test_back_to_editor_keeps_the_grid_and_results(app):
    grid, visualiser, controller = app
    openResults(controller, "Dijkstra's")
    visualiser.backToEditorButton.invoke()
    assert controller.grid is grid
    assert grid.getNode(4, 0).cellType == "wall" and grid.getNode(1, 3).cellType == "wall"
    assert grid.getNode(1, 1).cellType == "weighted"
    assert (grid.startNode.x, grid.startNode.y) == (0, 1)
    assert (grid.endNode.x, grid.endNode.y) == (3, 1)
    assert list(controller.comparisonResults) == ["Dijkstra's"]


def test_second_algorithm_fills_a_second_row(app):
    _, visualiser, controller = app
    openResults(controller, "Dijkstra's")
    visualiser.backToEditorButton.invoke()
    openResults(controller, "A*")
    rows = visualiser.comparisonRows()
    assert rows[0][1:] == DASHES
    assert rows[1][1:4] == ("11", "6", "5")
    assert rows[2][1:4] == ("7", "6", "5")
    assert visualiser.summaryLabel.cget("text").startswith("A*: 7 steps taken")


def test_all_three_rows_filled(app):
    _, visualiser, controller = app
    runThenStop(controller, "BFS")
    runThenStop(controller, "Dijkstra's")
    openResults(controller, "A*")
    rows = visualiser.comparisonRows()
    assert [row[1:4] for row in rows] == [("10", "4", "11"), ("11", "6", "5"), ("7", "6", "5")]
    assert all(NO_VALUE not in row for row in rows)


def test_editing_after_back_to_editor_clears_the_table(app):
    _, visualiser, controller = app
    openResults(controller, "Dijkstra's")
    visualiser.backToEditorButton.invoke()
    click(controller, 4, 4)
    openResults(controller, "A*")
    rows = visualiser.comparisonRows()
    assert rows[0][1:] == DASHES and rows[1][1:] == DASHES
    assert rows[2][1:] != DASHES


def test_running_again_after_screen_3_shows_screen_2(app):
    _, visualiser, controller = app
    openResults(controller, "Dijkstra's")
    visualiser.backToEditorButton.invoke()
    choose(visualiser, "BFS")
    controller.runAlgorithm()
    assert controller.currentScreen == VISUALISATION_SCREEN
    assert shown(visualiser.playbackControls)
    assert not shown(visualiser.resultsControls)
    assert not shown(visualiser.comparisonPanel)
