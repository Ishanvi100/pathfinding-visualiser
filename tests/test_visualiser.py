import tkinter as tk

import pytest

from grid import Grid
from node import WEIGHTED_COST
from visualiser import CANVAS_SIZE, COLOURS, Visualiser


@pytest.fixture(scope="module")
def window():
    try:
        window = tk.Tk()
    except tk.TclError as error:
        pytest.skip(f"Tk could not start: {error}")
    window.withdraw()
    yield window
    window.destroy()


@pytest.fixture
def root(window):
    yield window
    for child in window.winfo_children():
        child.destroy()


def fillOf(visualiser, x, y):
    return visualiser.canvas.itemcget(visualiser.rectangles[(x, y)], "fill")


def test_update_cell_recolours_only_that_rectangle(root):
    grid = Grid(10, 8)
    visualiser = Visualiser(root, grid)
    itemsBefore = len(visualiser.canvas.find_all())

    grid.setObstacle(3, 4)
    visualiser.updateCell(grid.nodes[3][4])

    assert fillOf(visualiser, 3, 4) == COLOURS["wall"]
    changed = [
        (x, y)
        for x in range(grid.width)
        for y in range(grid.height)
        if fillOf(visualiser, x, y) != COLOURS["empty"]
    ]
    assert changed == [(3, 4)]
    assert len(visualiser.canvas.find_all()) == itemsBefore


def test_update_cell_shows_start_and_end_colours(root):
    grid = Grid(10, 8)
    visualiser = Visualiser(root, grid)
    grid.setStart(1, 1)
    grid.setEnd(8, 6)
    visualiser.updateCell(grid.startNode)
    visualiser.updateCell(grid.endNode)
    assert fillOf(visualiser, 1, 1) == COLOURS["start"]
    assert fillOf(visualiser, 8, 6) == COLOURS["end"]


def test_weighted_cell_gets_a_label_in_its_centre(root):
    grid = Grid(10, 8)
    visualiser = Visualiser(root, grid)
    grid.setWeight(4, 5)
    visualiser.updateCell(grid.nodes[4][5])

    label = visualiser.labels[(4, 5)]
    assert visualiser.canvas.itemcget(label, "text") == str(WEIGHTED_COST)
    cellSize = CANVAS_SIZE / 10, CANVAS_SIZE / 8
    assert visualiser.canvas.coords(label) == [4.5 * cellSize[0], 5.5 * cellSize[1]]
    assert list(visualiser.labels) == [(4, 5)]


def test_label_is_drawn_on_top_of_the_rectangle(root):
    grid = Grid(10, 8)
    visualiser = Visualiser(root, grid)
    grid.setWeight(4, 5)
    visualiser.updateCell(grid.nodes[4][5])
    x, y = visualiser.canvas.coords(visualiser.labels[(4, 5)])
    topItem = visualiser.canvas.find_overlapping(x, y, x, y)[-1]
    assert topItem == visualiser.labels[(4, 5)]


def test_updating_a_weighted_cell_twice_keeps_one_label(root):
    grid = Grid(10, 8)
    visualiser = Visualiser(root, grid)
    grid.setWeight(4, 5)
    visualiser.updateCell(grid.nodes[4][5])
    itemsAfterFirst = len(visualiser.canvas.find_all())
    visualiser.updateCell(grid.nodes[4][5])
    assert len(visualiser.canvas.find_all()) == itemsAfterFirst


def test_label_is_removed_when_cell_is_no_longer_weighted(root):
    grid = Grid(10, 8)
    visualiser = Visualiser(root, grid)
    grid.setWeight(4, 5)
    visualiser.updateCell(grid.nodes[4][5])
    label = visualiser.labels[(4, 5)]

    grid.setObstacle(4, 5)
    visualiser.updateCell(grid.nodes[4][5])

    assert (4, 5) not in visualiser.labels
    assert label not in visualiser.canvas.find_all()
    assert fillOf(visualiser, 4, 5) == COLOURS["wall"]


def test_draw_grid_labels_cells_that_are_already_weighted(root):
    grid = Grid(10, 8)
    grid.setWeight(2, 2)
    grid.setWeight(7, 3)
    visualiser = Visualiser(root, grid)
    assert sorted(visualiser.labels) == [(2, 2), (7, 3)]
    assert fillOf(visualiser, 2, 2) == COLOURS["weighted"]
