"""Part 2 of iteration 5: comparisonResults.

After each run, the controller stores that algorithm's Metrics in
comparisonResults, keyed by the algorithm's name. Running the same algorithm
again replaces its entry, and any edit to the grid empties the dictionary
(decision table 9.1, action A5).
"""
from types import SimpleNamespace

import pytest

from controller import EDIT_BLOCKED_MESSAGE, Controller
from grid import Grid
from metrics import Metrics
from visualiser import Visualiser


@pytest.fixture
def app(root):
    grid = Grid(5, 5)
    visualiser = Visualiser(root, grid)
    controller = Controller(grid, visualiser)
    paperGrid(controller)
    yield controller.grid, visualiser, controller
    controller.pause()


def paperGrid(controller):
    grid = controller.grid
    for x, y in [(4, 0), (1, 3)]:
        grid.setObstacle(x, y)
    for x, y in [(1, 1), (2, 1), (1, 2), (2, 2)]:
        grid.setWeight(x, y)
    grid.setStart(0, 1)
    grid.setEnd(3, 1)
    controller.visualiser.redrawAll()


def click(controller, x, y):
    visualiser = controller.visualiser
    controller.handleGridClick(SimpleNamespace(x=(x + 0.5) * visualiser.cellWidth,
                                               y=(y + 0.5) * visualiser.cellHeight))


def choose(visualiser, name):
    visualiser.algorithmMenu.current(visualiser.algorithmMenu.cget("values").index(name))


def runThenStop(controller, name):
    choose(controller.visualiser, name)
    controller.runAlgorithm()
    controller.stop()


def values(metrics):
    return (metrics.nodesVisited, metrics.pathLength, metrics.pathCost)


# --- Storing results ---

def test_comparison_results_start_empty(app):
    _, _, controller = app
    assert controller.comparisonResults == {}


def test_run_two_algorithms_gives_two_entries(app):
    # The test asked for in the plan, first half.
    _, _, controller = app
    runThenStop(controller, "BFS")
    runThenStop(controller, "A*")
    results = controller.comparisonResults
    assert list(results) == ["BFS", "A*"]
    assert all(isinstance(m, Metrics) for m in results.values())
    assert values(results["BFS"]) == (10, 4, 11)
    assert values(results["A*"]) == (7, 6, 5)


def test_run_all_three_gives_three_entries(app):
    _, _, controller = app
    for name in ["BFS", "Dijkstra's", "A*"]:
        runThenStop(controller, name)
    assert list(controller.comparisonResults) == ["BFS", "Dijkstra's", "A*"]
    assert values(controller.comparisonResults["Dijkstra's"]) == (11, 6, 5)


def test_an_entry_is_stored_straight_after_run_on_screen_2(app):
    _, visualiser, controller = app
    choose(visualiser, "Dijkstra's")
    controller.runAlgorithm()
    stored = controller.comparisonResults["Dijkstra's"]
    assert stored.nodesVisited == len(visualiser.steps)
    assert stored.pathLength == len(visualiser.finalPath)
    assert stored.timeElapsed >= 0


def test_running_the_same_algorithm_again_replaces_its_entry(app):
    _, _, controller = app
    runThenStop(controller, "BFS")
    runThenStop(controller, "A*")
    first = controller.comparisonResults["A*"]
    runThenStop(controller, "A*")
    assert list(controller.comparisonResults) == ["BFS", "A*"]
    assert controller.comparisonResults["A*"] is not first
    assert values(controller.comparisonResults["A*"]) == values(first)


def test_a_run_that_cannot_start_stores_nothing(root):
    grid = Grid(5, 5)
    controller = Controller(grid, Visualiser(root, grid))
    controller.runAlgorithm()  # no start or end
    assert controller.comparisonResults == {}


def test_stop_and_stepping_keep_the_results(app):
    _, visualiser, controller = app
    runThenStop(controller, "BFS")
    choose(visualiser, "A*")
    controller.runAlgorithm()
    controller.stepForward()
    controller.stepBack()
    controller.stop()
    assert list(controller.comparisonResults) == ["BFS", "A*"]


def test_changing_mode_or_algorithm_keeps_the_results(app):
    _, visualiser, controller = app
    runThenStop(controller, "BFS")
    visualiser.modeButtons["weight"].invoke()
    choose(visualiser, "Dijkstra's")
    assert list(controller.comparisonResults) == ["BFS"]


# --- Editing the grid empties it (A5) ---

def test_editing_the_grid_empties_the_results(app):
    # The test asked for in the plan, second half.
    _, visualiser, controller = app
    runThenStop(controller, "BFS")
    runThenStop(controller, "A*")
    assert len(controller.comparisonResults) == 2
    visualiser.modeButtons["wall"].invoke()
    click(controller, 0, 4)
    assert controller.comparisonResults == {}


@pytest.mark.parametrize("mode, x, y", [
    ("wall", 2, 3),     # a wall placed
    ("wall", 4, 0),     # a wall removed
    ("weight", 3, 3),   # a weight placed
    ("weight", 1, 1),   # a weight removed
    ("start", 0, 0),    # the start moved
    ("end", 4, 4),      # the end moved
])
def test_every_kind_of_edit_empties_the_results(app, mode, x, y):
    _, visualiser, controller = app
    runThenStop(controller, "Dijkstra's")
    visualiser.modeButtons[mode].invoke()
    click(controller, x, y)
    assert controller.comparisonResults == {}


def test_clear_grid_empties_the_results(app):
    _, visualiser, controller = app
    runThenStop(controller, "BFS")
    visualiser.clearButton.invoke()
    assert controller.comparisonResults == {}


def test_resize_empties_the_results(app):
    _, visualiser, controller = app
    runThenStop(controller, "BFS")
    visualiser.widthEntry.delete(0, "end")
    visualiser.widthEntry.insert(0, "8")
    visualiser.resizeButton.invoke()
    assert controller.comparisonResults == {}


@pytest.mark.parametrize("width", ["abc", "3", "500"])
def test_a_resize_that_is_rejected_keeps_the_results(app, width):
    # The grid isn't changed, so the results still match it.
    _, visualiser, controller = app
    runThenStop(controller, "BFS")
    visualiser.widthEntry.delete(0, "end")
    visualiser.widthEntry.insert(0, width)
    visualiser.resizeButton.invoke()
    assert list(controller.comparisonResults) == ["BFS"]


def test_clicks_that_change_nothing_keep_the_results(app):
    # Rules 1 to 3 of decision table 9.1 don't edit the grid.
    _, visualiser, controller = app
    runThenStop(controller, "BFS")
    # Rule 2: outside the grid.
    controller.handleGridClick(SimpleNamespace(x=-5, y=-5))
    # Rule 3: on the start or the end.
    visualiser.modeButtons["wall"].invoke()
    click(controller, 0, 1)
    click(controller, 3, 1)
    assert list(controller.comparisonResults) == ["BFS"]


def test_a_click_on_screen_2_keeps_the_results(app):
    # Rule 1: editing is blocked while a run is shown.
    _, visualiser, controller = app
    choose(visualiser, "BFS")
    controller.runAlgorithm()
    click(controller, 2, 3)
    assert visualiser.statusLabel.cget("text") == EDIT_BLOCKED_MESSAGE
    assert list(controller.comparisonResults) == ["BFS"]


def test_results_build_up_again_after_an_edit(app):
    _, visualiser, controller = app
    runThenStop(controller, "BFS")
    runThenStop(controller, "A*")
    visualiser.modeButtons["weight"].invoke()
    click(controller, 3, 3)
    runThenStop(controller, "Dijkstra's")
    assert list(controller.comparisonResults) == ["Dijkstra's"]
