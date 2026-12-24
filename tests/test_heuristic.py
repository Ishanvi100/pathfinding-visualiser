import pytest

import algorithms
from algorithms import Algorithm, AStar, manhattanDistance
from grid import Grid


@pytest.fixture
def grid():
    return Grid(10, 10)


def countCalls(monkeypatch):
    """Swap manhattanDistance for a version that counts how often it runs."""
    calls = []
    real = algorithms.manhattanDistance

    def counting(a, b):
        calls.append((a, b))
        return real(a, b)

    monkeypatch.setattr(algorithms, "manhattanDistance", counting)
    return calls


def test_astar_is_an_algorithm_named_a_star():
    assert issubclass(AStar, Algorithm)
    assert AStar.name == "A*"


def test_heuristic_map_starts_empty():
    assert AStar().heuristicMap == {}


# The three tests asked for in the plan.

def test_h_of_the_end_node_is_0(grid):
    end = grid.getNode(4, 6)
    assert AStar().heuristic(end, end) == 0


def test_3_across_and_2_down_from_the_end_is_5(grid):
    end = grid.getNode(2, 2)
    node = grid.getNode(5, 4)
    assert AStar().heuristic(node, end) == 5


def test_same_node_twice_gives_same_value_without_recalculating(grid, monkeypatch):
    calls = countCalls(monkeypatch)
    astar = AStar()
    end = grid.getNode(2, 2)
    node = grid.getNode(5, 4)

    first = astar.heuristic(node, end)
    assert node in astar.heuristicMap
    assert astar.heuristicMap[node] == 5
    assert len(calls) == 1

    second = astar.heuristic(node, end)
    assert second == first == 5
    assert len(calls) == 1  # worked out once only


# Extra checks.

@pytest.mark.parametrize("x, y", [(8, 7), (2, 7), (8, 3), (2, 3)])
def test_3_across_and_2_down_in_every_direction_is_5(grid, x, y):
    # End at (5, 5): right/left by 3 and down/up by 2. The left and up cases
    # need abs(), or the differences come out negative.
    end = grid.getNode(5, 5)
    assert AStar().heuristic(grid.getNode(x, y), end) == 5


def test_order_of_the_two_nodes_does_not_matter(grid):
    a = grid.getNode(1, 8)
    b = grid.getNode(7, 3)
    assert manhattanDistance(a, b) == manhattanDistance(b, a) == 11


def test_walls_are_ignored(grid):
    # h is an estimate: it never looks at the cells in between.
    for y in range(10):
        grid.setObstacle(5, y)
    assert manhattanDistance(grid.getNode(0, 0), grid.getNode(9, 0)) == 9


def test_h_is_a_whole_number(grid):
    h = AStar().heuristic(grid.getNode(0, 0), grid.getNode(9, 9))
    assert h == 18
    assert type(h) is int


def test_the_stored_value_is_what_comes_back(grid):
    # If the node is already in heuristicMap, its stored value is returned
    # as it is, without looking at the positions again.
    astar = AStar()
    node = grid.getNode(3, 3)
    astar.heuristicMap[node] = 99
    assert astar.heuristic(node, grid.getNode(0, 0)) == 99


def test_every_node_on_the_grid_is_worked_out_once(grid, monkeypatch):
    calls = countCalls(monkeypatch)
    astar = AStar()
    end = grid.getNode(6, 2)
    allNodes = [node for column in grid.nodes for node in column]

    for repeat in range(3):
        for node in allNodes:
            assert astar.heuristic(node, end) == abs(node.x - 6) + abs(node.y - 2)

    assert len(calls) == 100
    assert len(astar.heuristicMap) == 100


def test_each_astar_has_its_own_map(grid):
    first = AStar()
    first.heuristic(grid.getNode(0, 0), grid.getNode(9, 9))
    assert AStar().heuristicMap == {}
