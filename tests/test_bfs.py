import time

import pytest

from algorithms import BFS, MAX_SNAPSHOT
from grid import Grid


def positions(nodes):
    return [(node.x, node.y) for node in nodes]


def makeGrid(width, height, start, end, walls=(), weights=()):
    grid = Grid(width, height)
    for x, y in walls:
        grid.setObstacle(x, y)
    for x, y in weights:
        grid.setWeight(x, y)
    grid.setStart(*start)
    grid.setEnd(*end)
    return grid


def isConnected(path):
    return all(abs(a.x - b.x) + abs(a.y - b.y) == 1 for a, b in zip(path, path[1:]))


# Finding the path

def test_path_on_an_empty_grid_is_a_shortest_path():
    grid = makeGrid(10, 8, start=(1, 1), end=(6, 4))
    steps, path = BFS().run(grid)
    assert path[0] is grid.startNode
    assert path[-1] is grid.endNode
    assert len(path) == 9
    assert isConnected(path)


def test_start_next_to_end():
    grid = makeGrid(10, 8, start=(3, 3), end=(4, 3))
    steps, path = BFS().run(grid)
    assert positions(path) == [(3, 3), (4, 3)]


def test_path_goes_around_a_wall():
    walls = [(5, y) for y in range(0, 7)]
    grid = makeGrid(10, 8, start=(2, 2), end=(8, 2), walls=walls)
    steps, path = BFS().run(grid)
    assert positions(path)[0] == (2, 2) and positions(path)[-1] == (8, 2)
    assert isConnected(path)
    assert all(node.cellType != "wall" for node in path)
    assert (5, 7) in positions(path)
    assert len(path) == 17


def test_bfs_ignores_weights_and_counts_cells_only():
    weights = [(x, 3) for x in range(2, 8)]
    grid = makeGrid(10, 8, start=(1, 3), end=(8, 3), weights=weights)
    steps, path = BFS().run(grid)
    assert positions(path) == [(x, 3) for x in range(1, 9)]


def test_no_path_when_the_end_is_walled_off():
    walls = [(7, 2), (9, 2), (8, 1), (8, 3)]
    grid = makeGrid(10, 8, start=(1, 1), end=(8, 2), walls=walls)
    algorithm = BFS()
    steps, path = algorithm.run(grid)
    assert path == []
    assert algorithm.finalPath == []
    assert grid.endNode not in [step.currentNode for step in steps]


def test_no_path_explores_every_reachable_cell_once():
    walls = [(7, 2), (9, 2), (8, 1), (8, 3)]
    grid = makeGrid(10, 8, start=(1, 1), end=(8, 2), walls=walls)
    steps, _ = BFS().run(grid)
    expanded = [step.currentNode for step in steps]
    assert len(expanded) == len(set(expanded))
    assert len(expanded) == 10 * 8 - len(walls) - 1


# The steps

def test_first_step_expands_the_start_and_finds_its_neighbours():
    grid = makeGrid(10, 8, start=(4, 4), end=(9, 7))
    steps, _ = BFS().run(grid)
    first = steps[0]
    assert first.stepNumber == 1
    assert first.currentNode is grid.startNode
    assert positions(first.newFrontier) == [(4, 3), (5, 4), (4, 5), (3, 4)]
    assert positions(entry[0] for entry in first.queueSnapshot) == [(4, 3), (5, 4), (4, 5), (3, 4)]
    assert first.queueSize == 4


def test_last_step_expands_the_end_with_an_empty_frontier():
    grid = makeGrid(10, 8, start=(1, 1), end=(6, 4))
    steps, _ = BFS().run(grid)
    last = steps[-1]
    assert last.currentNode is grid.endNode
    assert last.newFrontier == []
    assert last.stepNumber == len(steps)


def test_steps_are_numbered_in_order():
    grid = makeGrid(10, 8, start=(1, 1), end=(6, 4))
    steps, _ = BFS().run(grid)
    assert [step.stepNumber for step in steps] == list(range(1, len(steps) + 1))


def test_nodes_are_expanded_in_order_of_distance_from_the_start():
    grid = makeGrid(10, 8, start=(4, 4), end=(9, 7))
    steps, _ = BFS().run(grid)
    distances = [abs(s.currentNode.x - 4) + abs(s.currentNode.y - 4) for s in steps]
    assert distances == sorted(distances)


def test_each_node_is_expanded_at_most_once_and_never_a_wall():
    walls = [(5, y) for y in range(0, 7)]
    grid = makeGrid(10, 8, start=(2, 2), end=(8, 2), walls=walls)
    steps, _ = BFS().run(grid)
    expanded = [step.currentNode for step in steps]
    assert len(expanded) == len(set(expanded))
    assert all(node.cellType != "wall" for node in expanded)


def test_a_node_only_joins_the_frontier_once():
    grid = makeGrid(10, 8, start=(4, 4), end=(9, 7))
    steps, _ = BFS().run(grid)
    found = [node for step in steps for node in step.newFrontier]
    assert len(found) == len(set(found))
    assert grid.startNode not in found


def test_snapshot_entries_have_blank_g_h_and_f():
    grid = makeGrid(10, 8, start=(4, 4), end=(9, 7))
    steps, _ = BFS().run(grid)
    for step in steps:
        for node, g, h, f in step.queueSnapshot:
            assert (g, h, f) == (None, None, None)


def test_snapshot_is_capped_at_twenty_but_queue_size_is_not():
    grid = makeGrid(60, 60, start=(30, 30), end=(59, 59))
    steps, _ = BFS().run(grid)
    assert max(step.queueSize for step in steps) > MAX_SNAPSHOT
    for step in steps:
        assert len(step.queueSnapshot) == min(step.queueSize, MAX_SNAPSHOT)


def test_snapshot_shows_the_queue_in_the_order_nodes_come_out():
    grid = makeGrid(10, 8, start=(4, 4), end=(9, 7))
    steps, _ = BFS().run(grid)
    for this, following in zip(steps, steps[1:]):
        if this.queueSnapshot:
            assert this.queueSnapshot[0][0] is following.currentNode


def test_parent_of_the_start_is_none():
    grid = makeGrid(10, 8, start=(1, 1), end=(6, 4))
    algorithm = BFS()
    algorithm.run(grid)
    assert algorithm.parent[grid.startNode] is None


# Running

def test_running_twice_starts_fresh():
    grid = makeGrid(10, 8, start=(1, 1), end=(6, 4))
    algorithm = BFS()
    firstSteps, firstPath = algorithm.run(grid)
    count = len(firstSteps)
    secondSteps, secondPath = algorithm.run(grid)
    assert len(secondSteps) == count
    assert secondSteps[0].stepNumber == 1
    assert positions(secondPath) == positions(firstPath)


@pytest.mark.parametrize("missing", ["start", "end"])
def test_running_without_a_start_or_end_is_rejected(missing):
    grid = Grid(10, 8)
    if missing == "start":
        grid.setEnd(5, 5)
    else:
        grid.setStart(1, 1)
    with pytest.raises(ValueError):
        BFS().run(grid)


def test_running_does_not_change_the_grid():
    walls = [(5, y) for y in range(0, 7)]
    grid = makeGrid(10, 8, start=(2, 2), end=(8, 2), walls=walls, weights=[(3, 3)])
    before = [[node.cellType for node in column] for column in grid.nodes]
    BFS().run(grid)
    after = [[node.cellType for node in column] for column in grid.nodes]
    assert after == before


def test_largest_grid_finishes_quickly():
    grid = makeGrid(100, 100, start=(0, 0), end=(99, 99))
    began = time.perf_counter()
    steps, path = BFS().run(grid)
    assert time.perf_counter() - began < 2
    assert len(path) == 199
