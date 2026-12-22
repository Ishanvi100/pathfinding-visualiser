from types import SimpleNamespace

import pytest

from controller import (
    EDIT_BLOCKED_MESSAGE, EDITING_SCREEN, VISUALISATION_SCREEN, Controller,
)
from grid import Grid
from visualiser import COLOURS, VISITED, Visualiser


@pytest.fixture
def app(root):
    grid = Grid(10, 10)
    visualiser = Visualiser(root, grid)
    controller = Controller(grid, visualiser)
    return grid, visualiser, controller


def placeStartAndEnd(grid, visualiser):
    grid.setStart(0, 0)
    grid.setEnd(9, 9)
    visualiser.redrawAll()


def shown(frame):
    return frame.winfo_manager() == "pack"


def status(visualiser):
    return visualiser.statusLabel.cget("text")


def fillOf(visualiser, x, y):
    return visualiser.canvas.itemcget(visualiser.rectangles[(x, y)], "fill")


def test_run_button_is_on_the_editing_screen(app):
    _, visualiser, controller = app
    assert visualiser.runButton.cget("text") == "Run"
    assert shown(visualiser.editingControls)
    assert not shown(visualiser.playbackControls)
    assert controller.currentScreen == EDITING_SCREEN


def test_run_runs_bfs_and_loads_its_steps(app):
    grid, visualiser, controller = app
    placeStartAndEnd(grid, visualiser)
    visualiser.runButton.invoke()

    assert len(visualiser.steps) > 0
    assert visualiser.path[0] is grid.startNode
    assert visualiser.path[-1] is grid.endNode
    assert len(visualiser.path) == 19
    assert visualiser.currentStep == 0
    assert visualiser.state[grid.startNode] == VISITED


def test_run_sets_screen_to_visualisation(app):
    grid, visualiser, controller = app
    placeStartAndEnd(grid, visualiser)
    visualiser.runButton.invoke()
    assert controller.currentScreen == VISUALISATION_SCREEN


def test_run_shows_playback_controls_and_hides_editing_controls(app):
    grid, visualiser, controller = app
    placeStartAndEnd(grid, visualiser)
    visualiser.runButton.invoke()
    assert shown(visualiser.playbackControls)
    assert not shown(visualiser.editingControls)


def test_playback_controls_sit_above_the_canvas(app):
    grid, visualiser, controller = app
    placeStartAndEnd(grid, visualiser)
    visualiser.runButton.invoke()
    order = visualiser.root.pack_slaves()
    assert order.index(visualiser.playbackControls) < order.index(visualiser.canvas)


def test_run_shows_step_1_on_the_grid(app):
    grid, visualiser, controller = app
    placeStartAndEnd(grid, visualiser)
    visualiser.runButton.invoke()
    assert visualiser.stepLabel.cget("text") == f"Step 1 of {len(visualiser.steps)}"
    assert fillOf(visualiser, 0, 0) == COLOURS["start"]
    assert fillOf(visualiser, 1, 0) == COLOURS["frontier"]
    assert fillOf(visualiser, 0, 1) == COLOURS["frontier"]


@pytest.mark.parametrize("place", ["nothing", "start only", "end only"])
def test_run_without_start_and_end_stays_on_editing_screen(app, place):
    grid, visualiser, controller = app
    if place == "start only":
        grid.setStart(0, 0)
    if place == "end only":
        grid.setEnd(9, 9)
    visualiser.runButton.invoke()

    assert controller.currentScreen == EDITING_SCREEN
    assert status(visualiser) == "Place the start and end before running"
    assert shown(visualiser.editingControls)
    assert not shown(visualiser.playbackControls)
    assert visualiser.state is None


def test_run_with_no_path_still_goes_to_visualisation(app):
    grid, visualiser, controller = app
    placeStartAndEnd(grid, visualiser)
    grid.setObstacle(1, 0)
    grid.setObstacle(0, 1)
    visualiser.runButton.invoke()
    assert controller.currentScreen == VISUALISATION_SCREEN
    assert visualiser.path == []
    assert visualiser.stepLabel.cget("text") == "Step 1 of 1"


def test_grid_clicks_are_blocked_after_run(app):
    grid, visualiser, controller = app
    placeStartAndEnd(grid, visualiser)
    visualiser.runButton.invoke()
    controller.handleGridClick(
        SimpleNamespace(x=5.5 * visualiser.cellWidth, y=5.5 * visualiser.cellHeight)
    )
    assert grid.nodes[5][5].cellType == "empty"
    assert status(visualiser) == EDIT_BLOCKED_MESSAGE


def test_step_buttons_move_through_the_run(app):
    grid, visualiser, controller = app
    placeStartAndEnd(grid, visualiser)
    visualiser.runButton.invoke()
    total = len(visualiser.steps)

    assert visualiser.stepBackButton.cget("state") == "disabled"
    visualiser.stepForwardButton.invoke()
    visualiser.stepForwardButton.invoke()
    assert visualiser.stepLabel.cget("text") == f"Step 3 of {total}"
    assert visualiser.stepBackButton.cget("state") == "normal"

    visualiser.stepBackButton.invoke()
    assert visualiser.stepLabel.cget("text") == f"Step 2 of {total}"


def test_step_forward_is_disabled_on_the_last_step(app):
    grid, visualiser, controller = app
    placeStartAndEnd(grid, visualiser)
    visualiser.runButton.invoke()
    while visualiser.stepForward():
        pass
    total = len(visualiser.steps)
    assert visualiser.stepLabel.cget("text") == f"Step {total} of {total}"
    assert visualiser.stepForwardButton.cget("state") == "disabled"
    assert fillOf(visualiser, 0, 1) == COLOURS["path"] or fillOf(visualiser, 1, 0) == COLOURS["path"]
