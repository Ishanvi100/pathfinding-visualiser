"""Part 6: A* in the GUI, and the key explaining g, h and f above the panel."""
from tkinter import font as tkfont

import pytest

from algorithms import AStar, Dijkstra
from controller import EDITING_SCREEN, Controller
from grid import Grid
from test_astar import HAND_TRACE
from visualiser import STATE_KEY, Visualiser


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
    # The A* hand trace's queue for a step, as the table should show it.
    queue = HAND_TRACE[stepNumber - 1][3]
    return [(f"({x}, {y})", str(g), str(h), str(f)) for (x, y), g, h, f in queue]


def cost(path):
    return sum(node.weight for node in path[1:])


def positions(nodes):
    return [(node.x, node.y) for node in nodes]


def weightedGrid(grid, visualiser):
    # The same grid as the dropdown tests: a band of weights with a gap at the top.
    grid.setStart(0, 1)
    grid.setEnd(9, 1)
    for y in range(1, 10):
        grid.setWeight(5, y)
    visualiser.redrawAll()


# --- A* in the dropdown ---

def test_a_star_is_last_in_the_dropdown(app):
    _, visualiser, _ = app
    assert list(visualiser.algorithmMenu.cget("values"))[-1] == "A*"


def test_dropdown_is_wide_enough_for_every_name(app):
    _, visualiser, _ = app
    widest = max(len(name) for name in visualiser.algorithmMenu.cget("values"))
    assert int(visualiser.algorithmMenu.cget("width")) >= widest


def test_choosing_a_star_runs_a_star(app):
    grid, visualiser, controller = app
    weightedGrid(grid, visualiser)
    choose(visualiser, "A*")
    controller.runAlgorithm()
    expectedSteps, expectedPath = AStar().run(grid)
    assert positions(step.currentNode for step in visualiser.steps) == \
        positions(step.currentNode for step in expectedSteps)
    assert positions(visualiser.finalPath) == positions(expectedPath)
    assert visualiser.algorithmLabel.cget("text") == "Algorithm: A*"


def test_a_star_costs_the_same_as_dijkstras_but_expands_fewer_nodes(app):
    grid, visualiser, controller = app
    weightedGrid(grid, visualiser)
    choose(visualiser, "Dijkstra's")
    controller.runAlgorithm()
    dijkstraSteps, dijkstraPath = len(visualiser.steps), list(visualiser.finalPath)
    controller.stop()
    choose(visualiser, "A*")
    controller.runAlgorithm()
    assert cost(visualiser.finalPath) == cost(dijkstraPath) == 11
    assert len(visualiser.steps) < dijkstraSteps


def test_a_star_stays_selected_after_stop(app):
    grid, visualiser, controller = app
    grid.setStart(0, 0)
    grid.setEnd(9, 9)
    choose(visualiser, "A*")
    controller.runAlgorithm()
    controller.stop()
    assert controller.currentScreen == EDITING_SCREEN
    assert visualiser.getAlgorithmName() == "A*"


# --- h and f fill in by themselves ---

def test_paper_grid_panel_matches_the_a_star_hand_trace_at_every_step(app):
    grid, visualiser, controller = app
    setPaperGrid(controller, visualiser)
    choose(visualiser, "A*")
    controller.runAlgorithm()
    assert len(visualiser.steps) == len(HAND_TRACE) == 7
    for stepNumber in range(1, len(HAND_TRACE) + 1):
        assert visualiser.stateRows() == handRows(stepNumber)
        controller.stepForward()


def test_step_1_shows_g_h_and_f_filled_in(app):
    grid, visualiser, controller = app
    setPaperGrid(controller, visualiser)
    choose(visualiser, "A*")
    controller.runAlgorithm()
    assert visualiser.stateRows() == [
        ("(0, 0)", "1", "4", "5"),
        ("(0, 2)", "1", "4", "5"),
        ("(1, 1)", "5", "2", "7"),
    ]


def test_stepping_back_shows_the_earlier_a_star_queue(app):
    grid, visualiser, controller = app
    setPaperGrid(controller, visualiser)
    choose(visualiser, "A*")
    controller.runAlgorithm()
    for _ in range(5):
        controller.stepForward()
    assert visualiser.stateRows() == handRows(6)
    controller.stepBack()
    controller.stepBack()
    assert visualiser.stateRows() == handRows(4)


def test_every_a_star_row_has_f_equal_to_g_plus_h(app):
    grid, visualiser, controller = app
    weightedGrid(grid, visualiser)
    choose(visualiser, "A*")
    controller.runAlgorithm()
    while True:
        for node, g, h, f in visualiser.stateRows():
            assert int(f) == int(g) + int(h)
        if not visualiser.stepForward():
            break


# --- The key above the panel ---

def test_key_explains_g_h_and_f(app):
    _, visualiser, _ = app
    assert STATE_KEY == ["g = cost so far", "h = estimate to end", "f = g + h"]
    assert visualiser.stateKeyLabel.cget("text").splitlines() == STATE_KEY


def test_key_is_inside_the_panel_just_above_the_table(app):
    _, visualiser, _ = app
    packed = visualiser.statePanel.pack_slaves()
    assert visualiser.stateKeyLabel in packed
    assert packed.index(visualiser.stateKeyLabel) + 1 == packed.index(visualiser.stateTable)


def test_key_is_left_aligned(app):
    _, visualiser, _ = app
    assert visualiser.stateKeyLabel.cget("justify") == "left"
    assert visualiser.stateKeyLabel.cget("anchor") == "w"


@pytest.mark.parametrize("scaling", [1.0, 2.0])
def test_key_is_no_wider_than_the_table(root, scaling):
    # So the key doesn't make the panel wider, at normal or double scaling.
    oldScaling = root.tk.call("tk", "scaling")
    root.tk.call("tk", "scaling", scaling)
    try:
        visualiser = Visualiser(root, Grid(10, 10))
        font = tkfont.nametofont("TkDefaultFont")
        tableWidth = sum(int(visualiser.stateTable.column(key, "width"))
                         for key in visualiser.stateTable.cget("columns"))
        for line in STATE_KEY:
            assert font.measure(line) < tableWidth
    finally:
        root.tk.call("tk", "scaling", oldScaling)


@pytest.mark.parametrize("algorithmName", ["BFS", "Dijkstra's", "A*"])
def test_key_shows_on_screen_2_for_every_algorithm_and_hides_on_screen_1(app, algorithmName):
    grid, visualiser, controller = app
    grid.setStart(0, 0)
    grid.setEnd(9, 9)
    assert not shown(visualiser.statePanel)
    choose(visualiser, algorithmName)
    controller.runAlgorithm()
    assert shown(visualiser.statePanel)
    assert shown(visualiser.stateKeyLabel)
    assert visualiser.stateKeyLabel.cget("text").splitlines() == STATE_KEY
    controller.stop()
    assert not shown(visualiser.statePanel)
