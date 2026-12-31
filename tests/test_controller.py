from types import SimpleNamespace

import pytest

from controller import (EDIT_BLOCKED_MESSAGE, EDITING_SCREEN, MODES, PLACE_BOTH_PROMPT,
                        RESULTS_EDIT_BLOCKED_MESSAGE, Controller)
from grid import Grid
from visualiser import CANVAS_SIZE, COLOURS, Visualiser


@pytest.fixture
def app(root, monkeypatch):
    grid = Grid(10, 8)
    visualiser = Visualiser(root, grid)
    controller = Controller(grid, visualiser)
    controller.messages = []
    monkeypatch.setattr(controller, "showMessage", controller.messages.append)
    return grid, visualiser, controller


def click(controller, x, y):
    cellWidth = controller.visualiser.cellWidth
    cellHeight = controller.visualiser.cellHeight
    event = SimpleNamespace(x=(x + 0.5) * cellWidth, y=(y + 0.5) * cellHeight)
    controller.handleGridClick(event)


def colourOf(visualiser, x, y):
    return visualiser.canvas.itemcget(visualiser.rectangles[(x, y)], "fill")


def nonEmptyCells(grid):
    return {
        (x, y): grid.nodes[x][y].cellType
        for x in range(grid.width)
        for y in range(grid.height)
        if grid.nodes[x][y].cellType != "empty"
    }


def test_controller_starts_in_wall_mode_on_the_editing_screen(app):
    grid, visualiser, controller = app
    assert controller.grid is grid
    assert controller.visualiser is visualiser
    assert controller.mode == "wall"
    assert controller.currentScreen == EDITING_SCREEN


def test_left_click_is_bound_to_handle_grid_click(app):
    _, visualiser, _ = app
    assert visualiser.canvas.bind("<Button-1>")


@pytest.mark.parametrize(
    "pixelX, pixelY, expected",
    [(0, 0, (0, 0)), (59, 74, (0, 0)), (60, 0, (1, 0)), (0, 75, (0, 1)), (599, 599, (9, 7))],
)
def test_click_position_maps_to_the_right_cell(app, pixelX, pixelY, expected):
    grid, _, controller = app
    controller.handleGridClick(SimpleNamespace(x=pixelX, y=pixelY))
    assert nonEmptyCells(grid) == {expected: "wall"}


def test_invalid_mode_is_rejected(app):
    _, _, controller = app
    with pytest.raises(ValueError):
        controller.setMode("lava")
    assert controller.mode == "wall"


# Rule 1: visualisation open

@pytest.mark.parametrize("screen", [2, 3])
@pytest.mark.parametrize("mode", MODES)
def test_rule1_clicks_during_visualisation_are_rejected_with_message(app, screen, mode):
    grid, _, controller = app
    controller.setMode(mode)
    controller.currentScreen = screen
    click(controller, 3, 6)
    assert nonEmptyCells(grid) == {}
    assert grid.startNode is None and grid.endNode is None
    # Screen 3 has no Stop button, so its message points to Back to Editor.
    expected = EDIT_BLOCKED_MESSAGE if screen == 2 else RESULTS_EDIT_BLOCKED_MESSAGE
    assert controller.messages == [expected]


@pytest.mark.parametrize("screen, message", [(2, EDIT_BLOCKED_MESSAGE), (3, RESULTS_EDIT_BLOCKED_MESSAGE)])
def test_rule1_applies_even_outside_the_grid(app, screen, message):
    _, _, controller = app
    controller.currentScreen = screen
    controller.handleGridClick(SimpleNamespace(x=CANVAS_SIZE + 5, y=10))
    assert controller.messages == [message]


def test_editing_screen_shows_no_error_message(app):
    _, _, controller = app
    click(controller, 3, 6)
    # Only the prompt for what is still needed, never an error.
    assert controller.messages == [PLACE_BOTH_PROMPT]


# Rule 2: outside the grid

@pytest.mark.parametrize("pixelX, pixelY", [(CANVAS_SIZE, 10), (10, CANVAS_SIZE), (-1, 10), (10, -1)])
def test_rule2_clicks_outside_the_grid_are_ignored(app, pixelX, pixelY):
    grid, _, controller = app
    controller.handleGridClick(SimpleNamespace(x=pixelX, y=pixelY))
    assert nonEmptyCells(grid) == {}
    assert controller.messages == []


# Rule 3: cell holds the start or end

@pytest.mark.parametrize("mode", MODES)
def test_rule3_clicks_on_start_or_end_are_rejected_in_every_mode(app, mode):
    grid, visualiser, controller = app
    grid.setStart(1, 1)
    grid.setEnd(8, 6)
    visualiser.updateCell(grid.startNode)
    visualiser.updateCell(grid.endNode)
    controller.setMode(mode)
    click(controller, 1, 1)
    click(controller, 8, 6)
    assert nonEmptyCells(grid) == {}
    assert grid.startNode is grid.nodes[1][1]
    assert grid.endNode is grid.nodes[8][6]
    assert colourOf(visualiser, 1, 1) == COLOURS["start"]
    assert colourOf(visualiser, 8, 6) == COLOURS["end"]
    assert controller.messages == []


# Rule 4, Wall mode (T1)

def test_wall_mode_turns_empty_cell_into_wall(app):
    grid, visualiser, controller = app
    click(controller, 3, 6)
    assert nonEmptyCells(grid) == {(3, 6): "wall"}
    assert colourOf(visualiser, 3, 6) == COLOURS["wall"]


def test_wall_mode_clicking_a_wall_makes_it_empty(app):
    grid, visualiser, controller = app
    click(controller, 3, 6)
    click(controller, 3, 6)
    assert nonEmptyCells(grid) == {}
    assert colourOf(visualiser, 3, 6) == COLOURS["empty"]


def test_wall_mode_replaces_a_weighted_cell(app):
    grid, visualiser, controller = app
    grid.setWeight(3, 6)
    click(controller, 3, 6)
    assert nonEmptyCells(grid) == {(3, 6): "wall"}
    assert (3, 6) not in visualiser.labels


# Rule 4, Weight mode (T2)

def test_weight_mode_click_twice_adds_then_removes_weight(app):
    grid, visualiser, controller = app
    controller.setMode("weight")

    click(controller, 3, 6)
    assert nonEmptyCells(grid) == {(3, 6): "weighted"}
    assert colourOf(visualiser, 3, 6) == COLOURS["weighted"]
    assert visualiser.canvas.itemcget(visualiser.labels[(3, 6)], "text") == "5"

    click(controller, 3, 6)
    assert nonEmptyCells(grid) == {}
    assert colourOf(visualiser, 3, 6) == COLOURS["empty"]
    assert (3, 6) not in visualiser.labels


def test_weight_mode_replaces_a_wall(app):
    grid, visualiser, controller = app
    grid.setObstacle(3, 6)
    controller.setMode("weight")
    click(controller, 3, 6)
    assert nonEmptyCells(grid) == {(3, 6): "weighted"}
    assert colourOf(visualiser, 3, 6) == COLOURS["weighted"]


# Rule 4, Set Start and Set End modes (T3)

def test_start_and_end_show_green_and_red(app):
    grid, visualiser, controller = app
    controller.setMode("start")
    click(controller, 1, 1)
    controller.setMode("end")
    click(controller, 8, 6)
    assert grid.startNode is grid.nodes[1][1]
    assert grid.endNode is grid.nodes[8][6]
    assert colourOf(visualiser, 1, 1) == COLOURS["start"]
    assert colourOf(visualiser, 8, 6) == COLOURS["end"]


def test_moving_the_start_turns_the_old_cell_white(app):
    grid, visualiser, controller = app
    controller.setMode("start")
    click(controller, 1, 1)
    click(controller, 4, 5)
    assert grid.startNode is grid.nodes[4][5]
    assert colourOf(visualiser, 4, 5) == COLOURS["start"]
    assert colourOf(visualiser, 1, 1) == COLOURS["empty"]


def test_moving_the_end_turns_the_old_cell_white(app):
    grid, visualiser, controller = app
    controller.setMode("end")
    click(controller, 8, 6)
    click(controller, 2, 3)
    assert grid.endNode is grid.nodes[2][3]
    assert colourOf(visualiser, 2, 3) == COLOURS["end"]
    assert colourOf(visualiser, 8, 6) == COLOURS["empty"]


def test_start_on_a_wall_clears_the_wall(app):
    grid, visualiser, controller = app
    click(controller, 4, 4)
    controller.setMode("start")
    click(controller, 4, 4)
    assert nonEmptyCells(grid) == {}
    assert colourOf(visualiser, 4, 4) == COLOURS["start"]


def test_end_on_a_weighted_cell_clears_the_weight_and_label(app):
    grid, visualiser, controller = app
    grid.setWeight(5, 2)
    visualiser.updateCell(grid.nodes[5][2])
    controller.setMode("end")
    click(controller, 5, 2)
    assert nonEmptyCells(grid) == {}
    assert grid.nodes[5][2].weight == 1
    assert (5, 2) not in visualiser.labels
    assert colourOf(visualiser, 5, 2) == COLOURS["end"]


def test_start_and_end_cannot_be_the_same_cell(app):
    grid, visualiser, controller = app
    controller.setMode("start")
    click(controller, 2, 2)
    controller.setMode("end")
    click(controller, 2, 2)
    assert grid.endNode is None
    assert colourOf(visualiser, 2, 2) == COLOURS["start"]
