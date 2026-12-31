from types import SimpleNamespace

import pytest

from controller import (
    EDIT_BLOCKED_MESSAGE,
    SIZE_NOT_A_NUMBER_MESSAGE,
    PLACE_BOTH_PROMPT,
    Controller,
)
from grid import Grid
from visualiser import CANVAS_SIZE, COLOURS, Visualiser


@pytest.fixture
def app(root):
    grid = Grid(20, 20)
    visualiser = Visualiser(root, grid)
    controller = Controller(grid, visualiser)
    return grid, visualiser, controller


def click(controller, x, y):
    visualiser = controller.visualiser
    controller.handleGridClick(
        SimpleNamespace(x=(x + 0.5) * visualiser.cellWidth, y=(y + 0.5) * visualiser.cellHeight)
    )


def status(visualiser):
    return visualiser.statusLabel.cget("text")


def resize(controller, width, height):
    visualiser = controller.visualiser
    visualiser.widthEntry.delete(0, "end")
    visualiser.widthEntry.insert(0, str(width))
    visualiser.heightEntry.delete(0, "end")
    visualiser.heightEntry.insert(0, str(height))
    visualiser.resizeButton.invoke()


# Mode buttons

def test_there_are_four_mode_buttons_sharing_one_variable(app):
    _, visualiser, _ = app
    assert [b.cget("text") for b in visualiser.modeButtons.values()] == [
        "Wall", "Weight", "Set Start", "Set End",
    ]
    for button in visualiser.modeButtons.values():
        assert str(button.cget("variable")) == str(visualiser.modeVar)


def test_wall_mode_is_selected_at_start(app):
    _, visualiser, controller = app
    assert visualiser.modeVar.get() == "wall"
    assert controller.mode == "wall"


@pytest.mark.parametrize("mode", ["wall", "weight", "start", "end"])
def test_clicking_a_mode_button_changes_the_mode(app, mode):
    _, visualiser, controller = app
    visualiser.modeButtons[mode].invoke()
    assert controller.mode == mode
    assert visualiser.modeVar.get() == mode


def test_set_mode_in_code_also_selects_the_button(app):
    _, visualiser, controller = app
    controller.setMode("end")
    assert visualiser.modeVar.get() == "end"


def test_mode_buttons_change_what_a_click_does(app):
    grid, visualiser, controller = app
    visualiser.modeButtons["weight"].invoke()
    click(controller, 4, 4)
    visualiser.modeButtons["start"].invoke()
    click(controller, 1, 1)
    visualiser.modeButtons["end"].invoke()
    click(controller, 18, 18)
    assert grid.nodes[4][4].cellType == "weighted"
    assert grid.startNode is grid.nodes[1][1]
    assert grid.endNode is grid.nodes[18][18]


# Clear Grid

def test_clear_grid_empties_everything_on_screen_and_in_the_grid(app):
    grid, visualiser, controller = app
    click(controller, 3, 3)
    controller.setMode("weight")
    click(controller, 5, 5)
    controller.setMode("start")
    click(controller, 1, 1)
    controller.setMode("end")
    click(controller, 9, 9)

    visualiser.clearButton.invoke()

    assert grid.startNode is None and grid.endNode is None
    assert all(node.cellType == "empty" for column in grid.nodes for node in column)
    for (x, y), rectangle in visualiser.rectangles.items():
        assert visualiser.canvas.itemcget(rectangle, "fill") == COLOURS["empty"]
    assert visualiser.labels == {}
    assert status(visualiser) == PLACE_BOTH_PROMPT


# Grid size

def test_size_boxes_start_with_the_current_size(app):
    _, visualiser, _ = app
    assert visualiser.widthEntry.get() == "20"
    assert visualiser.heightEntry.get() == "20"


def test_resize_makes_a_new_grid_of_that_size(app):
    _, visualiser, controller = app
    resize(controller, 15, 10)
    assert (controller.grid.width, controller.grid.height) == (15, 10)
    assert visualiser.grid is controller.grid
    assert len(visualiser.rectangles) == 150
    assert len(visualiser.canvas.find_all()) == 150
    assert visualiser.cellWidth == CANVAS_SIZE / 15
    assert visualiser.cellHeight == CANVAS_SIZE / 10
    assert status(visualiser) == PLACE_BOTH_PROMPT


def test_clicks_after_resize_use_the_new_grid(app):
    _, visualiser, controller = app
    resize(controller, 15, 10)
    click(controller, 14, 9)
    assert controller.grid.nodes[14][9].cellType == "wall"
    assert visualiser.canvas.itemcget(visualiser.rectangles[(14, 9)], "fill") == COLOURS["wall"]


def test_resize_starts_with_an_empty_grid(app):
    grid, visualiser, controller = app
    click(controller, 3, 3)
    controller.setMode("weight")
    click(controller, 4, 4)
    resize(controller, 10, 10)
    assert all(n.cellType == "empty" for column in controller.grid.nodes for n in column)
    assert visualiser.labels == {}


@pytest.mark.parametrize("size", [5, 100])
def test_resize_accepts_the_limits(app, size):
    _, _, controller = app
    resize(controller, size, size)
    assert (controller.grid.width, controller.grid.height) == (size, size)


@pytest.mark.parametrize(
    "width, height, message",
    [
        (0, 20, "Width must be between 5 and 100"),
        (500, 20, "Width must be between 5 and 100"),
        (4, 20, "Width must be between 5 and 100"),
        (101, 20, "Width must be between 5 and 100"),
        (20, 0, "Height must be between 5 and 100"),
        (20, 500, "Height must be between 5 and 100"),
        (20, 4, "Height must be between 5 and 100"),
        (20, 101, "Height must be between 5 and 100"),
    ],
)
def test_resize_rejects_sizes_outside_the_limits_with_a_message(app, width, height, message):
    grid, visualiser, controller = app
    click(controller, 3, 3)
    resize(controller, width, height)
    assert controller.grid is grid
    assert visualiser.grid is grid
    assert grid.nodes[3][3].cellType == "wall"
    assert status(visualiser) == message


@pytest.mark.parametrize("width, height", [("abc", "20"), ("", "20"), ("20", "7.5"), ("20", "")])
def test_resize_rejects_values_that_are_not_whole_numbers(app, width, height):
    grid, visualiser, controller = app
    resize(controller, width, height)
    assert controller.grid is grid
    assert status(visualiser) == SIZE_NOT_A_NUMBER_MESSAGE


# Status label

def test_status_label_starts_with_the_prompt(app):
    _, visualiser, _ = app
    assert status(visualiser) == PLACE_BOTH_PROMPT


def test_rule1_message_shows_in_the_status_label(app):
    _, visualiser, controller = app
    controller.currentScreen = 2
    click(controller, 3, 3)
    assert status(visualiser) == EDIT_BLOCKED_MESSAGE


def test_a_successful_click_replaces_an_old_error_with_the_prompt(app):
    _, visualiser, controller = app
    resize(controller, 0, 20)
    click(controller, 3, 3)
    assert status(visualiser) == PLACE_BOTH_PROMPT
