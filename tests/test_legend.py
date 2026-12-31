import pytest

from controller import Controller
from grid import Grid
from visualiser import COLOURS, LEGEND, Visualiser


@pytest.fixture
def app(root):
    grid = Grid(10, 10)
    visualiser = Visualiser(root, grid)
    controller = Controller(grid, visualiser)
    yield grid, visualiser, controller
    controller.pause()


def fillOf(visualiser, x, y):
    return visualiser.canvas.itemcget(visualiser.rectangles[(x, y)], "fill")


def test_legend_has_the_seven_colours_in_order(app):
    _, visualiser, _ = app
    assert list(visualiser.legendSwatches) == [
        "Start", "End", "Wall", "Weighted (5)", "Frontier", "Visited", "Path",
    ]


@pytest.mark.parametrize("text, key", LEGEND)
def test_each_swatch_uses_the_colour_from_table_9_2(app, text, key):
    _, visualiser, _ = app
    assert visualiser.legendColour(text) == COLOURS[key]


def test_legend_sits_between_the_grid_and_the_status_line(app):
    _, visualiser, _ = app
    order = visualiser.root.pack_slaves()
    assert (order.index(visualiser.canvas)
            < order.index(visualiser.legend)
            < order.index(visualiser.statusLabel))


def test_legend_shows_on_the_editor_and_while_visualising(app):
    grid, visualiser, controller = app
    assert visualiser.legend.winfo_manager() == "pack"
    grid.setStart(0, 0)
    grid.setEnd(9, 9)
    controller.updateRunButton()  # set straight on the grid, so Run is enabled as a click would
    visualiser.runButton.invoke()
    assert visualiser.playbackControls.winfo_manager() == "pack"  # really on screen 2
    assert visualiser.legend.winfo_manager() == "pack"
    visualiser.stopButton.invoke()
    assert visualiser.legend.winfo_manager() == "pack"


def test_legend_matches_the_colours_actually_drawn_on_the_grid(app):
    grid, visualiser, controller = app
    grid.setStart(0, 0)
    grid.setEnd(4, 0)
    grid.setObstacle(9, 9)
    grid.setWeight(9, 0)
    controller.updateRunButton()  # set straight on the grid, so Run is enabled as a click would
    visualiser.runButton.invoke()
    while visualiser.stepForward():
        pass
    # Last step: (0,0) start, (4,0) end, (1,0)-(3,0) path, (0,1) visited,
    # and somewhere on the edge of the search is still frontier.
    drawn = {fillOf(visualiser, x, y) for x in range(10) for y in range(10)}
    assert visualiser.legendColour("Start") == fillOf(visualiser, 0, 0)
    assert visualiser.legendColour("End") == fillOf(visualiser, 4, 0)
    assert visualiser.legendColour("Path") == fillOf(visualiser, 2, 0)
    assert visualiser.legendColour("Visited") == fillOf(visualiser, 0, 1)
    assert visualiser.legendColour("Wall") == fillOf(visualiser, 9, 9)
    assert visualiser.legendColour("Weighted (5)") == fillOf(visualiser, 9, 0)
    assert visualiser.legendColour("Frontier") in drawn
