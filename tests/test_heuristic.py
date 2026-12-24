import random

import pytest

import algorithms
from algorithms import Algorithm, AStar, Dijkstra, manhattanDistance
from grid import Grid
from test_dijkstra import checkValidPath, makeGrid, pathCost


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


# --- AStar is a subclass of Dijkstra's ---

def test_astar_inherits_from_dijkstra():
    assert AStar.__mro__ == (AStar, Dijkstra, Algorithm, object)


def test_astar_only_overrides_heuristic():
    # Apart from its name, the only thing AStar defines is heuristic.
    methods = {name for name, value in vars(AStar).items() if callable(value)}
    assert methods == {"heuristic"}
    assert AStar.run is Dijkstra.run


def test_dijkstras_heuristic_is_always_0(grid):
    dijkstra = Dijkstra()
    end = grid.getNode(0, 0)
    for node in [grid.getNode(0, 0), grid.getNode(5, 4), grid.getNode(9, 9)]:
        assert dijkstra.heuristic(node, end) == 0
    assert dijkstra.heuristicMap == {}


def test_same_call_gives_each_class_its_own_answer(grid):
    # Polymorphism: the same method call, a different answer for each class.
    end = grid.getNode(2, 2)
    node = grid.getNode(5, 4)
    answers = [algorithm.heuristic(node, end) for algorithm in (Dijkstra(), AStar())]
    assert answers == [0, 5]


def randomGrid(seed):
    rng = random.Random(seed)
    width, height = 12, 10
    cells = [(x, y) for x in range(width) for y in range(height)]
    start, end = rng.sample(cells, 2)
    others = [c for c in cells if c not in (start, end)]
    rng.shuffle(others)
    walls = others[: len(others) // 5]
    weights = others[len(others) // 5: len(others) // 2]
    return makeGrid(width, height, start, end, walls=walls, weights=weights)


@pytest.mark.parametrize("seed", range(30))
def test_astar_finds_a_path_as_cheap_as_dijkstras(seed):
    # Dijkstra's is already checked against Bellman-Ford in test_dijkstra.py.
    grid = randomGrid(seed)
    dijkstraSteps, dijkstraPath = Dijkstra().run(grid)
    astarSteps, astarPath = AStar().run(grid)
    if not dijkstraPath:
        assert astarPath == []
    else:
        checkValidPath(grid, astarPath)
        assert pathCost(astarPath) == pathCost(dijkstraPath)


def test_astar_expands_far_fewer_nodes_on_an_open_grid():
    grid = makeGrid(20, 20, (2, 10), (17, 10))
    dijkstraSteps, dijkstraPath = Dijkstra().run(grid)
    astarSteps, astarPath = AStar().run(grid)
    assert pathCost(astarPath) == pathCost(dijkstraPath) == 15
    assert len(astarSteps) < len(dijkstraSteps) / 4


@pytest.mark.parametrize("seed", range(30))
def test_astar_snapshot_is_g_h_f_in_pop_order(seed):
    grid = randomGrid(seed)
    astar = AStar()
    steps, path = astar.run(grid)
    end = grid.endNode
    for step in steps:
        fs = []
        for node, g, h, f in step.queueSnapshot:
            assert h == manhattanDistance(node, end)
            assert f == g + h
            fs.append(f)
        assert fs == sorted(fs)
    for this, following in zip(steps, steps[1:]):
        # The first entry shown is always the node expanded next, so
        # out-of-date entries are never shown and valid ones never hidden.
        assert this.queueSnapshot
        assert this.queueSnapshot[0][0] is following.currentNode


def test_dijkstras_snapshot_still_has_h_0_and_heuristic_map_stays_empty():
    grid = makeGrid(8, 8, (0, 0), (7, 7), weights=[(3, 3), (4, 4)])
    dijkstra = Dijkstra()
    steps, path = dijkstra.run(grid)
    for step in steps:
        for node, g, h, f in step.queueSnapshot:
            assert h == 0
            assert f == g
    assert dijkstra.heuristicMap == {}


def test_heuristic_map_is_emptied_when_the_end_moves(grid):
    grid.setStart(0, 0)
    grid.setEnd(9, 9)
    astar = AStar()
    astar.run(grid)
    assert astar.heuristicMap[grid.getNode(0, 0)] == 18

    grid.setEnd(0, 9)
    steps, path = astar.run(grid)
    newEnd = grid.endNode
    assert astar.heuristicMap[grid.getNode(0, 0)] == 9
    for node, h in astar.heuristicMap.items():
        assert h == manhattanDistance(node, newEnd)
    assert pathCost(path) == 9
