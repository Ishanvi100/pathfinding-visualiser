from tkinter import ttk

import pytest

from algorithms import BFS, AStar, Dijkstra
from controller import ALGORITHMS, EDITING_SCREEN, VISUALISATION_SCREEN, Controller
from grid import Grid
from visualiser import Visualiser


@pytest.fixture
def app(root):
    grid = Grid(10, 10)
    visualiser = Visualiser(root, grid)
    controller = Controller(grid, visualiser)
    yield grid, visualiser, controller
    controller.pause()


def weightedGrid(grid, visualiser):
    # A band of weights between start and end, with a gap at the top. BFS goes
    # straight through (9 moves, cost 13); Dijkstra's goes round through the
    # gap (11 moves, cost 11), so the two runs can be told apart.
    grid.setStart(0, 1)
    grid.setEnd(9, 1)
    for y in range(1, 10):
        grid.setWeight(5, y)
    visualiser.redrawAll()


def choose(visualiser, name):
    visualiser.algorithmMenu.current(visualiser.algorithmMenu.cget("values").index(name))


def expandedOrder(steps):
    return [(step.currentNode.x, step.currentNode.y) for step in steps]


def cost(path):
    return sum(node.weight for node in path[1:])


def shown(frame):
    return frame.winfo_manager() == "pack"


# --- The dropdown ---

def test_dropdown_is_a_read_only_combobox_on_the_editing_screen(app):
    _, visualiser, _ = app
    menu = visualiser.algorithmMenu
    assert isinstance(menu, ttk.Combobox)
    assert str(menu.cget("state")) == "readonly"
    assert menu.master is visualiser.editingControls
    assert menu.winfo_manager() == "pack"


def test_dropdown_offers_bfs_dijkstras_and_a_star_in_that_order(app):
    _, visualiser, _ = app
    assert list(visualiser.algorithmMenu.cget("values")) == ["BFS", "Dijkstra's", "A*"]
    assert list(ALGORITHMS.values()) == [BFS, Dijkstra, AStar]


def test_bfs_is_selected_at_the_start(app):
    _, visualiser, _ = app
    assert visualiser.getAlgorithmName() == "BFS"
    assert visualiser.algorithmMenu.get() == "BFS"


def test_dropdown_sits_just_before_the_run_button(app):
    _, visualiser, _ = app
    packed = visualiser.editingControls.pack_slaves()
    assert packed.index(visualiser.algorithmMenu) + 1 == packed.index(visualiser.runButton)


def test_typing_into_the_dropdown_is_ignored(app):
    _, visualiser, _ = app
    visualiser.algorithmMenu.delete(0, "end")
    visualiser.algorithmMenu.insert(0, "A*")
    assert visualiser.getAlgorithmName() == "BFS"


def test_choosing_from_the_dropdown_changes_the_selection(app):
    _, visualiser, _ = app
    choose(visualiser, "Dijkstra's")
    assert visualiser.getAlgorithmName() == "Dijkstra's"
    choose(visualiser, "BFS")
    assert visualiser.getAlgorithmName() == "BFS"


def test_setting_the_choices_keeps_a_selection_that_is_still_offered(app):
    _, visualiser, _ = app
    choose(visualiser, "Dijkstra's")
    visualiser.setAlgorithmChoices(["BFS", "Dijkstra's"])
    assert visualiser.getAlgorithmName() == "Dijkstra's"
    visualiser.setAlgorithmChoices(["BFS"])
    assert visualiser.getAlgorithmName() == "BFS"


# --- Run uses whichever is selected ---

def test_run_with_bfs_selected_replays_bfs(app):
    grid, visualiser, controller = app
    weightedGrid(grid, visualiser)
    expectedSteps, expectedPath = BFS().run(grid)
    controller.runAlgorithm()
    assert expandedOrder(visualiser.steps) == expandedOrder(expectedSteps)
    assert visualiser.finalPath == expectedPath
    assert visualiser.algorithmLabel.cget("text") == "Algorithm: BFS"


def test_run_with_dijkstras_selected_replays_dijkstras(app):
    grid, visualiser, controller = app
    weightedGrid(grid, visualiser)
    expectedSteps, expectedPath = Dijkstra().run(grid)
    choose(visualiser, "Dijkstra's")
    controller.runAlgorithm()
    assert expandedOrder(visualiser.steps) == expandedOrder(expectedSteps)
    assert visualiser.finalPath == expectedPath
    assert visualiser.algorithmLabel.cget("text") == "Algorithm: Dijkstra's"
    assert controller.currentScreen == VISUALISATION_SCREEN


def test_the_two_choices_give_different_paths_on_a_weighted_grid(app):
    grid, visualiser, controller = app
    weightedGrid(grid, visualiser)
    controller.runAlgorithm()
    bfsPath = visualiser.finalPath
    controller.stop()
    choose(visualiser, "Dijkstra's")
    controller.runAlgorithm()
    dijkstraPath = visualiser.finalPath
    assert (len(bfsPath) - 1, cost(bfsPath)) == (9, 13)
    assert (len(dijkstraPath) - 1, cost(dijkstraPath)) == (11, 11)


def test_run_button_click_uses_the_selection(app):
    grid, visualiser, controller = app
    weightedGrid(grid, visualiser)
    controller.updateRunButton()  # set straight on the grid, so Run is enabled as a click would
    choose(visualiser, "Dijkstra's")
    visualiser.runButton.invoke()
    assert visualiser.algorithmName == "Dijkstra's"
    assert visualiser.finalPath == Dijkstra().run(grid)[1]


def test_dropdown_is_hidden_on_screen_2_and_back_after_stop(app):
    grid, visualiser, controller = app
    weightedGrid(grid, visualiser)
    choose(visualiser, "Dijkstra's")
    controller.runAlgorithm()
    # It is part of the editing controls, so it can't be changed mid-run.
    assert not shown(visualiser.editingControls)
    controller.stop()
    assert shown(visualiser.editingControls)
    assert controller.currentScreen == EDITING_SCREEN


def test_selection_is_kept_after_stop_clear_and_resize(app):
    grid, visualiser, controller = app
    weightedGrid(grid, visualiser)
    choose(visualiser, "Dijkstra's")
    controller.runAlgorithm()
    controller.stop()
    assert visualiser.getAlgorithmName() == "Dijkstra's"
    controller.clearGrid()
    assert visualiser.getAlgorithmName() == "Dijkstra's"
    visualiser.widthEntry.delete(0, "end")
    visualiser.widthEntry.insert(0, "12")
    controller.resizeGrid()
    assert visualiser.getAlgorithmName() == "Dijkstra's"


def test_switching_between_runs_uses_the_new_choice(app):
    grid, visualiser, controller = app
    weightedGrid(grid, visualiser)
    choose(visualiser, "Dijkstra's")
    controller.runAlgorithm()
    controller.stop()
    choose(visualiser, "BFS")
    controller.runAlgorithm()
    assert visualiser.algorithmName == "BFS"
    assert visualiser.finalPath == BFS().run(grid)[1]


def test_dijkstras_without_a_start_shows_the_message_and_stays_on_screen_1(app):
    grid, visualiser, controller = app
    grid.setEnd(9, 9)
    choose(visualiser, "Dijkstra's")
    controller.runAlgorithm()
    assert visualiser.statusLabel.cget("text") == "Place the start and end before running"
    assert controller.currentScreen == EDITING_SCREEN


def test_algorithm_label_is_wide_enough_for_dijkstras(app):
    _, visualiser, _ = app
    assert visualiser.algorithmLabel.cget("width") >= len("Algorithm: Dijkstra's")
