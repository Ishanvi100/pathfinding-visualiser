import pytest

from grid import Grid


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


@pytest.mark.parametrize("size", [4, 101])
def test_width_outside_limits_is_rejected(size):
    with pytest.raises(ValueError):
        Grid(size, 10)


@pytest.mark.parametrize("size", [5, 100])
def test_height_at_limits_is_accepted(size):
    assert Grid(10, size).height == size


@pytest.mark.parametrize("size", [4, 101])
def test_height_outside_limits_is_rejected(size):
    with pytest.raises(ValueError):
        Grid(10, size)


def test_start_and_end_are_none():
    grid = Grid(10, 10)
    assert grid.startNode is None
    assert grid.endNode is None
