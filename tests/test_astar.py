"""Part 5: A* tested before the GUI.

Positions are (x, y), the same as the code and the A* hand trace:
x goes across and y goes down, both from 0.
"""
import random

import pytest

from algorithms import AStar, Dijkstra, PriorityQueue
from grid import Grid
from test_dijkstra import (SlightlyStalePushQueue, StalePushQueue, checkValidPath,
                           makeGrid, paperGrid, pathCost, positions)
from test_heuristic import randomGrid


# --- The paper grid against the hand trace ---
#
#         x=0  1  2  3  4
#   y=0    1   1  1  1  #
#   y=1    S   5  5  E  1
#   y=2    1   5  5  1  1
#   y=3    1   #  1  1  1
#   y=4    1   1  1  1  1

def entry(x, y, g, h):
    return ((x, y), g, h, g + h)


# Step, expanded node (x, y) g h f, pushed (newFrontier), queue afterwards (front to back).
HAND_TRACE = [
    (1, entry(0, 1, 0, 3), [(0, 0), (1, 1), (0, 2)],
     [entry(0, 0, 1, 4), entry(0, 2, 1, 4), entry(1, 1, 5, 2)]),
    (2, entry(0, 0, 1, 4), [(1, 0)],
     [entry(0, 2, 1, 4), entry(1, 0, 2, 3), entry(1, 1, 5, 2)]),
    (3, entry(0, 2, 1, 4), [(1, 2), (0, 3)],
     [entry(1, 0, 2, 3), entry(1, 1, 5, 2), entry(0, 3, 2, 5), entry(1, 2, 6, 3)]),
    (4, entry(1, 0, 2, 3), [(2, 0)],
     [entry(2, 0, 3, 2), entry(1, 1, 5, 2), entry(0, 3, 2, 5), entry(1, 2, 6, 3)]),
    (5, entry(2, 0, 3, 2), [(3, 0), (2, 1)],
     [entry(3, 0, 4, 1), entry(1, 1, 5, 2), entry(0, 3, 2, 5), entry(1, 2, 6, 3), entry(2, 1, 8, 1)]),
    (6, entry(3, 0, 4, 1), [(3, 1)],
     [entry(3, 1, 5, 0), entry(1, 1, 5, 2), entry(0, 3, 2, 5), entry(1, 2, 6, 3), entry(2, 1, 8, 1)]),
    (7, entry(3, 1, 5, 0), [],
     [entry(1, 1, 5, 2), entry(0, 3, 2, 5), entry(1, 2, 6, 3), entry(2, 1, 8, 1)]),
]
HAND_PATH = [(0, 1), (0, 0), (1, 0), (2, 0), (3, 0), (3, 1)]


def traceOf(astar, steps):
    trace = []
    for step in steps:
        node = step.currentNode
        g = astar.costArray[node]
        h = astar.heuristic(node, astar.end)
        trace.append((step.stepNumber,
                      ((node.x, node.y), g, h, g + h),
                      positions(step.newFrontier),
                      [((n.x, n.y), g, h, f) for n, g, h, f in step.queueSnapshot]))
    return trace


def test_paper_grid_gives_the_same_steps_and_queues_as_the_hand_trace():
    astar = AStar()
    steps, path = astar.run(paperGrid())
    assert traceOf(astar, steps) == HAND_TRACE
    assert [step.queueSize for step in steps] == [len(queue) for *rest, queue in HAND_TRACE]


def test_paper_grid_gives_the_same_path_as_the_hand_trace():
    steps, path = AStar().run(paperGrid())
    assert positions(path) == HAND_PATH
    assert pathCost(path) == 5


def test_paper_grid_expands_7_nodes_against_11_for_dijkstras():
    astarSteps, astarPath = AStar().run(paperGrid())
    dijkstraSteps, dijkstraPath = Dijkstra().run(paperGrid())
    assert len(astarSteps) == 7
    assert len(dijkstraSteps) == 11
    assert pathCost(astarPath) == pathCost(dijkstraPath) == 5


def test_paper_grid_step_3_tie_goes_to_the_node_pushed_first():
    # After step 3, (1, 1) and (0, 3) both have f = 7. (1, 1) was pushed in
    # step 1 and (0, 3) in step 3, so (1, 1) is ahead in the queue.
    steps, path = AStar().run(paperGrid())
    queue = [((n.x, n.y), f) for n, g, h, f in steps[2].queueSnapshot]
    assert queue.index(((1, 1), 7)) < queue.index(((0, 3), 7))


class RecordingQueue(PriorityQueue):
    """Records every push, so a test can see what was and wasn't pushed."""
    pushes = []

    def push(self, node, priority):
        RecordingQueue.pushes.append(((node.x, node.y), priority))
        super().push(node, priority)


def test_paper_grid_step_4_rejected_update(monkeypatch):
    # Expanding (1, 0) at step 4 checks (1, 1) below it. The new cost would be
    # 2 + 5 = 7, but (1, 1) already costs 5, so nothing is pushed.
    RecordingQueue.pushes = []
    monkeypatch.setattr("algorithms.PriorityQueue", RecordingQueue)
    grid = paperGrid()
    astar = AStar()
    steps, path = astar.run(grid)
    assert positions([steps[3].currentNode]) == [(1, 0)]
    assert (1, 1) not in positions(steps[3].newFrontier)
    # (1, 1) was only ever pushed once, in step 1, with f = 5 + 2 = 7.
    assert [p for p in RecordingQueue.pushes if p[0] == (1, 1)] == [((1, 1), 7)]
    assert astar.costArray[grid.getNode(1, 1)] == 5



def test_a_route_that_costs_the_same_is_not_pushed_again(monkeypatch):
    # On an open grid, (1, 1) can be reached from (1, 0) or from (0, 1), both
    # with g = 2. Only the first is pushed: an equal cost is not an improvement.
    RecordingQueue.pushes = []
    monkeypatch.setattr("algorithms.PriorityQueue", RecordingQueue)
    grid = makeGrid(6, 6, (0, 0), (5, 5))
    astar = AStar()
    steps, path = astar.run(grid)
    pushed = [position for position, priority in RecordingQueue.pushes]
    assert len(pushed) == len(set(pushed))
    for step in steps:
        shown = [(n.x, n.y) for n, g, h, f in step.queueSnapshot]
        assert len(shown) == len(set(shown))

# --- T7: A*'s path costs the same as Dijkstra's ---
# Five grids with walls (#) and weighted cells (5). S is the start, E the end.

T7_GRIDS = {
    "A": """
S.5.....
.5#.5#..
.5#.5#..
..#.....
.5555#..
.....#.E""",
    "B": """
....#...
.S5.#.5.
..5.#.5.
..5...5.
..5.#.5E
....#...""",
    "C": """
S...5...
###.5.#.
....5.#.
.####.#.
......#.
.55555.E""",
    "D": """
..5..5..
S#5##5#.
.#5..5#.
.#.#5.#.
...#.5.E
.5...5..""",
    "E": """
S.......
.555555.
.5....5.
.5.##.5.
.5.#E.5.
...#....""",
}


def buildGrid(text):
    rows = text.strip("\n").splitlines()
    grid = Grid(len(rows[0]), len(rows))
    for y, row in enumerate(rows):
        for x, cell in enumerate(row):
            if cell == "#":
                grid.setObstacle(x, y)
            elif cell == "5":
                grid.setWeight(x, y)
            elif cell == "S":
                grid.setStart(x, y)
            elif cell == "E":
                grid.setEnd(x, y)
    return grid


@pytest.mark.parametrize("name", list(T7_GRIDS))
def test_t7_astar_costs_the_same_as_dijkstras(name):
    grid = buildGrid(T7_GRIDS[name])
    dijkstraSteps, dijkstraPath = Dijkstra().run(grid)
    astarSteps, astarPath = AStar().run(grid)
    assert dijkstraPath, "every T7 grid has a path"
    checkValidPath(grid, astarPath)
    assert pathCost(astarPath) == pathCost(dijkstraPath)


def test_t7_grids_have_walls_and_weights():
    for text in T7_GRIDS.values():
        assert "#" in text and "5" in text


def test_t7_route_can_differ_where_there_are_ties():
    # On grid E the two routes are different but cost the same.
    grid = buildGrid(T7_GRIDS["E"])
    dijkstraSteps, dijkstraPath = Dijkstra().run(grid)
    astarSteps, astarPath = AStar().run(grid)
    assert positions(astarPath) != positions(dijkstraPath)
    assert pathCost(astarPath) == pathCost(dijkstraPath) == 14


@pytest.mark.parametrize("seed", range(100))
def test_astar_costs_the_same_as_dijkstras_on_random_grids(seed):
    grid = randomGrid(seed)
    dijkstraSteps, dijkstraPath = Dijkstra().run(grid)
    astarSteps, astarPath = AStar().run(grid)
    assert pathCost(astarPath) == pathCost(dijkstraPath)
    assert bool(astarPath) == bool(dijkstraPath)


# --- Fewer or the same ---

def allTestGrids():
    grids = [paperGrid()] + [buildGrid(text) for text in T7_GRIDS.values()]
    grids += [randomGrid(seed) for seed in range(100)]
    grids.append(makeGrid(30, 30, (3, 4), (26, 25), weights=[(x, 15) for x in range(5, 25)]))
    return grids


def test_astar_never_expands_more_nodes_than_dijkstras():
    for grid in allTestGrids():
        astarSteps, astarPath = AStar().run(grid)
        dijkstraSteps, dijkstraPath = Dijkstra().run(grid)
        assert len(astarSteps) <= len(dijkstraSteps)


def test_every_node_astar_expands_is_also_expanded_by_dijkstras():
    # A stronger check: not just fewer, but the same nodes or a subset of them.
    for grid in allTestGrids():
        astar = AStar()
        astar.run(grid)
        dijkstra = Dijkstra()
        dijkstra.run(grid)
        assert astar.expanded <= dijkstra.expanded


def test_with_no_path_both_expand_every_reachable_node():
    grid = makeGrid(10, 10, (1, 1), (8, 8), walls=[(5, y) for y in range(10)])
    astarSteps, astarPath = AStar().run(grid)
    dijkstraSteps, dijkstraPath = Dijkstra().run(grid)
    assert astarPath == dijkstraPath == []
    assert len(astarSteps) == len(dijkstraSteps) == 50


# --- At the end node, f equals g ---

@pytest.mark.parametrize("seed", range(30))
def test_at_the_end_node_f_equals_g(seed):
    grid = randomGrid(seed)
    astar = AStar()
    steps, path = astar.run(grid)
    if not path:
        return
    end = grid.endNode
    assert steps[-1].currentNode is end
    assert astar.heuristic(end, end) == 0
    # The step before shows the end at the front of the queue, with h = 0 and f = g.
    node, g, h, f = steps[-2].queueSnapshot[0]
    assert node is end
    assert h == 0
    assert f == g == astar.costArray[end] == pathCost(path)


def test_at_the_end_node_on_the_paper_grid():
    steps, path = AStar().run(paperGrid())
    node, g, h, f = steps[5].queueSnapshot[0]
    assert ((node.x, node.y), g, h, f) == ((3, 1), 5, 0, 5)


# --- No path ---

def test_walled_in_start_returns_an_empty_path():
    grid = makeGrid(9, 9, (4, 4), (8, 8), walls=[(4, 3), (5, 4), (4, 5), (3, 4)])
    astar = AStar()
    steps, path = astar.run(grid)
    assert path == []
    assert astar.finalPath == []
    assert len(steps) == 1
    assert steps[0].newFrontier == []
    assert steps[0].queueSnapshot == []
    assert steps[0].queueSize == 0


def test_walled_in_end_returns_an_empty_path():
    grid = makeGrid(9, 9, (0, 0), (4, 4), walls=[(4, 3), (5, 4), (4, 5), (3, 4)])
    steps, path = AStar().run(grid)
    assert path == []
    assert len(steps) == 81 - 5  # every cell except the 4 walls and the end


# --- No duplicates ---

def checkNoDuplicates(steps):
    expanded = [(step.currentNode.x, step.currentNode.y) for step in steps]
    assert len(expanded) == len(set(expanded))


def test_no_node_is_expanded_twice_on_the_test_grids():
    for grid in allTestGrids():
        steps, path = AStar().run(grid)
        checkNoDuplicates(steps)


@pytest.mark.parametrize("queueClass", [StalePushQueue, SlightlyStalePushQueue])
def test_no_node_is_expanded_twice_with_out_of_date_entries(monkeypatch, queueClass):
    monkeypatch.setattr("algorithms.PriorityQueue", queueClass)
    for seed in range(20):
        steps, path = AStar().run(randomGrid(seed))
        checkNoDuplicates(steps)


# --- Other ---

def test_running_twice_starts_fresh():
    astar = AStar()
    first = traceOf(astar, astar.run(paperGrid())[0])
    second = traceOf(astar, astar.run(paperGrid())[0])
    assert first == second == HAND_TRACE


def test_running_does_not_change_the_grid():
    grid = paperGrid()
    before = [(n.x, n.y, n.cellType, n.weight) for column in grid.nodes for n in column]
    AStar().run(grid)
    after = [(n.x, n.y, n.cellType, n.weight) for column in grid.nodes for n in column]
    assert before == after
