import random
import threading
from collections import deque

import pytest

from algorithms import BFS, MAX_SNAPSHOT, Algorithm, Step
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


# BFS tests from the test plan

def checkValidPath(grid, path):
    assert path[0] is grid.startNode
    assert path[-1] is grid.endNode
    assert all(node.cellType != "wall" for node in path)
    for previous, node in zip(path, path[1:]):
        assert abs(previous.x - node.x) + abs(previous.y - node.y) == 1


def runWithTimeLimit(algorithm, grid, seconds=2):
    result = {}
    thread = threading.Thread(target=lambda: result.update(answer=algorithm.run(grid)), daemon=True)
    thread.start()
    thread.join(seconds)
    assert not thread.is_alive(), "the algorithm didn't finish, so it may be stuck in a loop"
    return result["answer"]


# The 5x5 paper trace. Cells are written (row, column) as in the trace,
# so (row, column) is nodes[column][row] in the code.

PAPER_START = (0, 0)
PAPER_END = (2, 2)
PAPER_WALLS = [(1, 1), (1, 3), (2, 1)]

PAPER_TRACE = [
    # (node expanded, joined the queue, queue afterwards front -> back)
    ((0, 0), [(0, 1), (1, 0)], [(0, 1), (1, 0)]),
    ((0, 1), [(0, 2)], [(1, 0), (0, 2)]),
    ((1, 0), [(2, 0)], [(0, 2), (2, 0)]),
    ((0, 2), [(0, 3), (1, 2)], [(2, 0), (0, 3), (1, 2)]),
    ((2, 0), [(3, 0)], [(0, 3), (1, 2), (3, 0)]),
    ((0, 3), [(0, 4)], [(1, 2), (3, 0), (0, 4)]),
    ((1, 2), [(2, 2)], [(3, 0), (0, 4), (2, 2)]),
    ((3, 0), [(3, 1), (4, 0)], [(0, 4), (2, 2), (3, 1), (4, 0)]),
    ((0, 4), [(1, 4)], [(2, 2), (3, 1), (4, 0), (1, 4)]),
    ((2, 2), [], [(3, 1), (4, 0), (1, 4)]),
]

PAPER_PATH = [(0, 0), (0, 1), (0, 2), (1, 2), (2, 2)]


def rowColumn(nodes):
    return [(node.y, node.x) for node in nodes]


def paperGrid():
    grid = Grid(5, 5)
    for row, column in PAPER_WALLS:
        grid.setObstacle(column, row)
    grid.setStart(PAPER_START[1], PAPER_START[0])
    grid.setEnd(PAPER_END[1], PAPER_END[0])
    return grid


def test_paper_trace_has_the_same_number_of_steps():
    steps, _ = BFS().run(paperGrid())
    assert len(steps) == len(PAPER_TRACE) == 10


@pytest.mark.parametrize("stepNumber", range(1, len(PAPER_TRACE) + 1))
def test_paper_trace_step_matches(stepNumber):
    steps, _ = BFS().run(paperGrid())
    step = steps[stepNumber - 1]
    expanded, joined, queueAfter = PAPER_TRACE[stepNumber - 1]

    assert step.stepNumber == stepNumber
    assert rowColumn([step.currentNode]) == [expanded]
    assert rowColumn(step.newFrontier) == joined
    assert rowColumn(entry[0] for entry in step.queueSnapshot) == queueAfter
    assert step.queueSize == len(queueAfter)


def test_paper_trace_gives_the_same_path():
    grid = paperGrid()
    steps, path = BFS().run(grid)
    assert rowColumn(path) == PAPER_PATH
    assert len(path) - 1 == 4
    checkValidPath(grid, path)


def test_paper_trace_finds_the_end_at_step_7_but_stops_at_step_10():
    steps, _ = BFS().run(paperGrid())
    firstQueued = next(s.stepNumber for s in steps if (2, 2) in rowColumn(s.newFrontier))
    expandedAt = next(s.stepNumber for s in steps if rowColumn([s.currentNode]) == [(2, 2)])
    assert (firstQueued, expandedAt) == (7, 10)


def test_paper_trace_parents_lead_back_to_the_start():
    grid = paperGrid()
    algorithm = BFS()
    algorithm.run(grid)
    chain = []
    node = grid.endNode
    while node is not None:
        chain.append((node.y, node.x))
        node = algorithm.parent[node]
    assert chain == [(2, 2), (1, 2), (0, 2), (0, 1), (0, 0)]


def test_T4_open_10x10_grid_corner_to_corner_gives_19_nodes():
    grid = Grid(10, 10)
    grid.setStart(0, 0)
    grid.setEnd(9, 9)
    steps, path = BFS().run(grid)
    assert len(path) == 19
    checkValidPath(grid, path)


@pytest.mark.parametrize(
    "start, walls",
    [
        ((4, 4), [(4, 3), (5, 4), (4, 5), (3, 4)]),
        ((0, 0), [(1, 0), (0, 1)]),
        ((9, 0), [(8, 0), (9, 1)]),
        ((0, 4), [(0, 3), (1, 4), (0, 5)]),
    ],
    ids=["middle", "top-left corner", "top-right corner", "left edge"],
)
def test_T9_walled_in_start_returns_empty_path_without_crashing_or_hanging(start, walls):
    grid = Grid(10, 10)
    for x, y in walls:
        grid.setObstacle(x, y)
    grid.setStart(*start)
    grid.setEnd(9, 9)

    algorithm = BFS()
    steps, path = runWithTimeLimit(algorithm, grid)

    assert path == []
    assert algorithm.finalPath == []
    assert len(steps) == 1
    assert steps[0].currentNode is grid.startNode
    assert steps[0].newFrontier == []
    assert steps[0].queueSize == 0


@pytest.mark.parametrize(
    "name, walls, weights, start, end",
    [
        ("open grid", [], [], (0, 0), (9, 9)),
        ("start next to end", [], [], (4, 4), (5, 4)),
        ("wall with a gap", [(5, y) for y in range(9)], [], (1, 4), (8, 4)),
        ("two walls", [(3, y) for y in range(8)] + [(6, y) for y in range(2, 10)], [], (0, 0), (9, 9)),
        ("weighted cells", [], [(x, 5) for x in range(10)], (5, 0), (5, 9)),
        ("spiral", [(x, 2) for x in range(1, 9)] + [(8, y) for y in range(2, 8)]
                   + [(x, 7) for x in range(2, 9)], [], (0, 0), (5, 5)),
    ],
)
def test_every_path_is_valid(name, walls, weights, start, end):
    grid = Grid(10, 10)
    for x, y in walls:
        grid.setObstacle(x, y)
    for x, y in weights:
        grid.setWeight(x, y)
    grid.setStart(*start)
    grid.setEnd(*end)
    steps, path = BFS().run(grid)
    checkValidPath(grid, path)


@pytest.mark.parametrize("seed", range(50))
def test_every_path_is_valid_on_random_grids(seed):
    rng = random.Random(seed)
    grid = Grid(15, 12)
    cells = [(x, y) for x in range(15) for y in range(12)]
    start, end = rng.sample(cells, 2)
    for x, y in cells:
        if (x, y) not in (start, end) and rng.random() < 0.3:
            grid.setObstacle(x, y)
    grid.setStart(*start)
    grid.setEnd(*end)

    steps, path = runWithTimeLimit(BFS(), grid)

    if path:
        checkValidPath(grid, path)
    else:
        assert grid.endNode not in [step.currentNode for step in steps]
