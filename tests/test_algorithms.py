from collections import deque

import pytest

from algorithms import MAX_SNAPSHOT, Algorithm, Step
from grid import Grid


def bfsEntries(queue):
    return ((node, None, None, None) for node in queue)


def positions(nodes):
    return [(node.x, node.y) for node in nodes]


# Step

def test_step_stores_the_five_attributes():
    grid = Grid(10, 8)
    current = grid.nodes[2][3]
    frontier = [grid.nodes[3][3]]
    snapshot = [(grid.nodes[3][3], None, None, None)]
    step = Step(1, current, frontier, snapshot, 1)
    assert step.stepNumber == 1
    assert step.currentNode is current
    assert step.newFrontier == frontier
    assert step.queueSnapshot == snapshot
    assert step.queueSize == 1


@pytest.mark.parametrize("stepNumber", [0, -1])
def test_step_number_must_be_at_least_one(stepNumber):
    grid = Grid(10, 8)
    with pytest.raises(ValueError):
        Step(stepNumber, grid.nodes[0][0], [], [], 0)


def test_current_node_can_never_be_a_wall():
    grid = Grid(10, 8)
    grid.setObstacle(2, 3)
    with pytest.raises(ValueError):
        Step(1, grid.nodes[2][3], [], [], 0)


@pytest.mark.parametrize("cellType", ["empty", "weighted"])
def test_current_node_can_be_empty_or_weighted(cellType):
    grid = Grid(10, 8)
    grid.nodes[2][3].setCellType(cellType)
    assert Step(1, grid.nodes[2][3], [], [], 0).currentNode is grid.nodes[2][3]


def test_new_frontier_may_be_empty():
    grid = Grid(10, 8)
    assert Step(1, grid.nodes[0][0], [], [], 0).newFrontier == []


def test_snapshot_can_hold_twenty_entries_but_not_twenty_one():
    grid = Grid(30, 8)
    entries = [(grid.nodes[x][0], None, None, None) for x in range(21)]
    assert len(Step(1, grid.nodes[0][1], [], entries[:20], 20).queueSnapshot) == 20
    with pytest.raises(ValueError):
        Step(1, grid.nodes[0][1], [], entries, 21)


def test_queue_size_cannot_be_negative():
    grid = Grid(10, 8)
    assert Step(1, grid.nodes[0][0], [], [], 0).queueSize == 0
    with pytest.raises(ValueError):
        Step(1, grid.nodes[0][0], [], [], -1)


# Algorithm

def test_algorithm_starts_with_no_steps_parents_or_path():
    algorithm = Algorithm()
    assert algorithm.steps == []
    assert algorithm.parent == {}
    assert algorithm.finalPath == []


def test_run_must_be_filled_in_by_each_algorithm():
    with pytest.raises(NotImplementedError):
        Algorithm().run(Grid(10, 8))


# recordStep

def test_record_step_numbers_steps_from_one():
    grid = Grid(10, 8)
    algorithm = Algorithm()
    for x in range(5):
        algorithm.recordStep(grid.nodes[x][0], [], [], 0)
    assert [step.stepNumber for step in algorithm.steps] == [1, 2, 3, 4, 5]


def test_record_step_returns_the_step_it_added():
    grid = Grid(10, 8)
    algorithm = Algorithm()
    step = algorithm.recordStep(grid.nodes[1][1], [], [], 0)
    assert algorithm.steps == [step]
    assert step.currentNode is grid.nodes[1][1]


def test_bfs_snapshot_takes_first_twenty_of_the_deque_in_order():
    grid = Grid(40, 8)
    queue = deque(grid.nodes[x][0] for x in range(34))
    algorithm = Algorithm()
    step = algorithm.recordStep(grid.nodes[0][1], [], bfsEntries(queue), len(queue))

    assert len(step.queueSnapshot) == MAX_SNAPSHOT
    assert [entry[0] for entry in step.queueSnapshot] == list(queue)[:20]
    assert step.queueSize == 34
    assert len(queue) == 34


def test_bfs_snapshot_entries_have_blank_g_h_and_f():
    grid = Grid(10, 8)
    queue = deque([grid.nodes[1][0], grid.nodes[0][1]])
    step = Algorithm().recordStep(grid.nodes[0][0], list(queue), bfsEntries(queue), len(queue))
    assert step.queueSnapshot == [
        (grid.nodes[1][0], None, None, None),
        (grid.nodes[0][1], None, None, None),
    ]


def test_short_queue_gives_a_short_snapshot():
    grid = Grid(10, 8)
    queue = deque([grid.nodes[1][0]])
    step = Algorithm().recordStep(grid.nodes[0][0], [], bfsEntries(queue), len(queue))
    assert len(step.queueSnapshot) == 1
    assert step.queueSize == 1


def test_steps_keep_their_own_copy_of_the_frontier_and_queue():
    grid = Grid(10, 8)
    frontier = [grid.nodes[1][0]]
    queue = deque(frontier)
    step = Algorithm().recordStep(grid.nodes[0][0], frontier, bfsEntries(queue), len(queue))

    frontier.append(grid.nodes[5][5])
    queue.clear()

    assert positions(step.newFrontier) == [(1, 0)]
    assert len(step.queueSnapshot) == 1


# reconstructPath

def test_reconstruct_path_follows_parents_back_from_the_end():
    grid = Grid(10, 8)
    a, b, c, d = grid.nodes[0][0], grid.nodes[1][0], grid.nodes[1][1], grid.nodes[1][2]
    algorithm = Algorithm()
    algorithm.parent = {a: None, b: a, c: b, d: c}
    path = algorithm.reconstructPath(d)
    assert positions(path) == [(0, 0), (1, 0), (1, 1), (1, 2)]
    assert algorithm.finalPath == path


def test_path_from_start_to_itself_is_just_the_start():
    grid = Grid(10, 8)
    start = grid.nodes[3][3]
    algorithm = Algorithm()
    algorithm.parent = {start: None}
    assert algorithm.reconstructPath(start) == [start]


def test_unreachable_end_gives_an_empty_path():
    grid = Grid(10, 8)
    start = grid.nodes[0][0]
    algorithm = Algorithm()
    algorithm.parent = {start: None}
    assert algorithm.reconstructPath(grid.nodes[9][7]) == []
    assert algorithm.finalPath == []
