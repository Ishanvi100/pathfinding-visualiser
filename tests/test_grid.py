import pytest

from grid import Grid
from node import WEIGHTED_COST


def test_setting_one_wall_changes_only_one_cell():
    grid = Grid(10, 8)
    grid.nodes[2][3].setCellType("wall")

    walls = [
        (x, y)
        for x in range(grid.width)
        for y in range(grid.height)
        if grid.nodes[x][y].cellType == "wall"
    ]
    assert walls == [(2, 3)]


@pytest.mark.parametrize("size", [5, 100])
def test_width_at_limits_is_accepted(size):
    assert Grid(size, 10).width == size


@pytest.mark.parametrize("size", [0, 4, 101, 500])
def test_width_outside_limits_is_rejected(size):
    with pytest.raises(ValueError):
        Grid(size, 10)


@pytest.mark.parametrize("size", [5, 100])
def test_height_at_limits_is_accepted(size):
    assert Grid(10, size).height == size


@pytest.mark.parametrize("size", [0, 4, 101, 500])
def test_height_outside_limits_is_rejected(size):
    with pytest.raises(ValueError):
        Grid(10, size)


def test_start_and_end_are_none():
    grid = Grid(10, 10)
    assert grid.startNode is None
    assert grid.endNode is None


@pytest.mark.parametrize("x, y", [(0, 0), (9, 7), (0, 7), (9, 0), (4, 3)])
def test_positions_inside_grid_are_valid(x, y):
    assert Grid(10, 8).isValidPosition(x, y) is True


@pytest.mark.parametrize("x, y", [(10, 0), (0, 8), (10, 8), (-1, 0), (0, -1)])
def test_positions_outside_grid_are_invalid(x, y):
    assert Grid(10, 8).isValidPosition(x, y) is False


def neighbourPositions(grid, x, y):
    return sorted((n.x, n.y) for n in grid.getNeighbours(grid.nodes[x][y]))


def test_middle_cell_has_four_neighbours_and_no_diagonals():
    grid = Grid(10, 8)
    assert neighbourPositions(grid, 4, 3) == [(3, 3), (4, 2), (4, 4), (5, 3)]


@pytest.mark.parametrize(
    "x, y, expected",
    [
        (0, 0, [(0, 1), (1, 0)]),
        (9, 0, [(8, 0), (9, 1)]),
        (0, 7, [(0, 6), (1, 7)]),
        (9, 7, [(8, 7), (9, 6)]),
    ],
)
def test_corner_cells_have_two_neighbours(x, y, expected):
    assert neighbourPositions(Grid(10, 8), x, y) == expected


def test_edge_cell_has_three_neighbours():
    assert neighbourPositions(Grid(10, 8), 0, 3) == [(0, 2), (0, 4), (1, 3)]


def test_walls_are_not_neighbours():
    grid = Grid(10, 8)
    grid.nodes[5][3].setCellType("wall")
    grid.nodes[4][2].setCellType("wall")
    assert neighbourPositions(grid, 4, 3) == [(3, 3), (4, 4)]


def test_weighted_cells_are_still_neighbours():
    grid = Grid(10, 8)
    grid.nodes[5][3].setCellType("weighted")
    assert (5, 3) in neighbourPositions(grid, 4, 3)


def cellTypes(grid):
    return {
        (x, y): grid.nodes[x][y].cellType
        for x in range(grid.width)
        for y in range(grid.height)
        if grid.nodes[x][y].cellType != "empty"
    }


# setObstacle

def test_set_obstacle_makes_only_that_cell_a_wall():
    grid = Grid(10, 8)
    grid.setObstacle(2, 3)
    assert cellTypes(grid) == {(2, 3): "wall"}


@pytest.mark.parametrize("method", ["setObstacle", "setWeight", "setStart", "setEnd"])
@pytest.mark.parametrize("x, y", [(10, 0), (0, 8), (-1, 0), (0, -1)])
def test_setters_reject_positions_outside_grid(method, x, y):
    grid = Grid(10, 8)
    with pytest.raises(ValueError):
        getattr(grid, method)(x, y)
    assert cellTypes(grid) == {}
    assert grid.startNode is None and grid.endNode is None


@pytest.mark.parametrize("method", ["setObstacle", "setWeight"])
def test_start_and_end_cannot_be_walls_or_weighted(method):
    grid = Grid(10, 8)
    grid.setStart(1, 1)
    grid.setEnd(8, 6)
    for x, y in [(1, 1), (8, 6)]:
        with pytest.raises(ValueError):
            getattr(grid, method)(x, y)
    assert cellTypes(grid) == {}


# setWeight

def test_set_weight_makes_only_that_cell_weighted():
    grid = Grid(10, 8)
    grid.setWeight(4, 5)
    assert cellTypes(grid) == {(4, 5): "weighted"}
    assert grid.nodes[4][5].weight == WEIGHTED_COST


def test_set_weight_replaces_a_wall():
    grid = Grid(10, 8)
    grid.setObstacle(4, 5)
    grid.setWeight(4, 5)
    assert cellTypes(grid) == {(4, 5): "weighted"}


# setStart and setEnd

def test_set_start_and_end():
    grid = Grid(10, 8)
    grid.setStart(1, 2)
    grid.setEnd(7, 6)
    assert (grid.startNode.x, grid.startNode.y) == (1, 2)
    assert (grid.endNode.x, grid.endNode.y) == (7, 6)


def test_moving_start_and_end_keeps_only_one_of_each():
    grid = Grid(10, 8)
    grid.setStart(1, 2)
    grid.setStart(3, 4)
    grid.setEnd(5, 5)
    grid.setEnd(6, 6)
    assert grid.startNode is grid.nodes[3][4]
    assert grid.endNode is grid.nodes[6][6]


def test_start_on_a_wall_turns_it_back_to_empty():
    grid = Grid(10, 8)
    grid.setObstacle(3, 3)
    grid.setWeight(4, 4)
    grid.setStart(3, 3)
    grid.setEnd(4, 4)
    assert cellTypes(grid) == {}
    assert grid.startNode.weight == 1 and grid.endNode.weight == 1


def test_start_and_end_cannot_be_the_same_cell():
    grid = Grid(10, 8)
    grid.setStart(2, 2)
    with pytest.raises(ValueError):
        grid.setEnd(2, 2)
    assert grid.endNode is None

    grid.setEnd(5, 5)
    with pytest.raises(ValueError):
        grid.setStart(5, 5)
    assert grid.startNode is grid.nodes[2][2]


# clear

def test_clear_resets_every_cell_and_start_and_end():
    grid = Grid(10, 8)
    grid.setObstacle(1, 1)
    grid.setWeight(2, 2)
    grid.setStart(0, 0)
    grid.setEnd(9, 7)
    grid.clear()
    assert cellTypes(grid) == {}
    assert all(node.weight == 1 for column in grid.nodes for node in column)
    assert grid.startNode is None and grid.endNode is None


def test_clear_keeps_the_same_size():
    grid = Grid(10, 8)
    grid.clear()
    assert len(grid.nodes) == 10
    assert all(len(column) == 8 for column in grid.nodes)
