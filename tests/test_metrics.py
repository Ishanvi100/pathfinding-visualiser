import pytest

import metrics
from algorithms import BFS, AStar, Dijkstra
from grid import Grid
from metrics import Metrics
from node import Node
from test_dijkstra import makeGrid, paperGrid
from test_t8_maze import corridorMaze


def fakeClock(monkeypatch, times):
    """Make perf_counter return these times, in seconds, one per call."""
    times = list(times)
    monkeypatch.setattr(metrics, "perf_counter", lambda: times.pop(0))
    return times


# --- Working out the values ---

@pytest.mark.parametrize("algorithmClass, visited, length, cost", [
    (BFS, 10, 4, 11),       # straight through the weights
    (Dijkstra, 11, 6, 5),   # round the top
    (AStar, 7, 6, 5),       # round the top, fewer nodes visited
])
def test_paper_grid_values(algorithmClass, visited, length, cost):
    steps, path, result = Metrics.measure(algorithmClass(), paperGrid())
    assert result.nodesVisited == visited == len(steps)
    assert result.pathLength == length == len(path)
    assert result.pathCost == cost


def test_nodes_visited_is_the_number_of_steps():
    steps, path = AStar().run(paperGrid())
    assert Metrics.fromRun(steps, path, 0).nodesVisited == len(steps)


def test_path_length_counts_nodes_not_moves():
    # Start next to the end: 2 nodes in the path, 1 move.
    grid = makeGrid(5, 5, (2, 2), (3, 2))
    steps, path, result = Metrics.measure(BFS(), grid)
    assert result.pathLength == 2
    assert result.pathCost == 1


def test_path_cost_leaves_out_the_start():
    # A hand-made path whose first node is weighted: only the nodes after it count.
    path = [Node(0, 0), Node(1, 0), Node(2, 0), Node(3, 0)]
    path[0].setCellType("weighted")
    path[2].setCellType("weighted")
    result = Metrics.fromRun([], path, 0)
    assert result.pathLength == 4
    assert result.pathCost == 1 + 5 + 1


def test_path_cost_counts_every_weighted_cell_on_the_path():
    # A row of weights with no way round: 2 moves onto weights, 1 onto the end.
    grid = makeGrid(5, 5, (0, 2), (3, 2), walls=[(x, y) for x in range(5) for y in (1, 3)],
                    weights=[(1, 2), (2, 2)])
    steps, path, result = Metrics.measure(Dijkstra(), grid)
    assert result.pathLength == 4
    assert result.pathCost == 5 + 5 + 1


def test_no_path_gives_zero_length_and_cost():
    grid = makeGrid(9, 9, (4, 4), (8, 8), walls=[(4, 3), (5, 4), (4, 5), (3, 4)])
    for algorithmClass in (BFS, Dijkstra, AStar):
        steps, path, result = Metrics.measure(algorithmClass(), grid)
        assert path == []
        assert result.nodesVisited == 1
        assert result.pathLength == 0
        assert result.pathCost == 0


def test_corridor_maze_values():
    steps, path, result = Metrics.measure(AStar(), corridorMaze())
    assert (result.nodesVisited, result.pathLength, result.pathCost) == (127, 127, 126)


def test_values_match_on_random_grids():
    from test_heuristic import randomGrid
    for seed in range(20):
        grid = randomGrid(seed)
        for algorithmClass in (BFS, Dijkstra, AStar):
            steps, path, result = Metrics.measure(algorithmClass(), grid)
            assert result.nodesVisited == len(steps)
            assert result.pathLength == len(path)
            assert result.pathCost == sum(node.weight for node in path[1:])


# --- Timing ---

def test_time_is_converted_from_seconds_to_milliseconds(monkeypatch):
    fakeClock(monkeypatch, [10.0, 10.25])
    steps, path, result = Metrics.measure(AStar(), paperGrid())
    assert result.timeElapsed == pytest.approx(250.0)


def test_only_run_is_timed(monkeypatch):
    # perf_counter must be read straight before and straight after run().
    calls = []

    class RecordingAStar(AStar):
        def run(self, grid):
            calls.append("run")
            return super().run(grid)

    times = iter([1.0, 1.002])

    def clock():
        calls.append("clock")
        return next(times)

    monkeypatch.setattr(metrics, "perf_counter", clock)
    steps, path, result = Metrics.measure(RecordingAStar(), paperGrid())
    assert calls == ["clock", "run", "clock"]
    assert result.timeElapsed == pytest.approx(2.0)


def test_real_time_is_in_milliseconds():
    steps, path, result = Metrics.measure(Dijkstra(), makeGrid(100, 100, (0, 0), (99, 99)))
    assert isinstance(result.timeElapsed, float)
    # The time varies between runs, so only a range is checked: 0 or more, and
    # far less than 10 seconds (it would be under 10 if left in seconds).
    assert 0 <= result.timeElapsed < 10_000


def test_a_bigger_run_takes_longer():
    small = Metrics.measure(Dijkstra(), makeGrid(5, 5, (0, 0), (4, 4)))[2]
    big = Metrics.measure(Dijkstra(), makeGrid(100, 100, (0, 0), (99, 99)))[2]
    assert big.timeElapsed > small.timeElapsed


# --- Other ---

def test_measure_returns_the_same_steps_and_path_as_run():
    grid = paperGrid()
    steps, path, result = Metrics.measure(AStar(), grid)
    plainSteps, plainPath = AStar().run(grid)
    assert [(s.currentNode.x, s.currentNode.y) for s in steps] == [(s.currentNode.x, s.currentNode.y) for s in plainSteps]
    assert [(n.x, n.y) for n in path] == [(n.x, n.y) for n in plainPath]


def test_a_missing_start_or_end_is_still_rejected():
    grid = Grid(5, 5)
    grid.setStart(0, 0)
    with pytest.raises(ValueError):
        Metrics.measure(AStar(), grid)


def test_metrics_can_be_made_directly():
    result = Metrics(7, 6, 5, 1.5)
    assert (result.nodesVisited, result.pathLength, result.pathCost, result.timeElapsed) == (7, 6, 5, 1.5)


# --- A small grid worked out by hand ---
#
#       x=0  1  2  3  4
#   y=0   .  .  #  .  .
#   y=1   .  .  #  .  .
#   y=2   S  5  5  .  E
#   y=3   .  .  #  .  .
#   y=4   .  .  #  .  .
#
# The only way through the wall is the weighted cell (2, 2), and the only way
# into that is the weighted cell (1, 2). So every algorithm's path is
# (0,2) (1,2) (2,2) (3,2) (4,2): 5 nodes, costing 5 + 5 + 1 + 1 = 12.
#
# Nodes visited, worked out by hand (neighbours are taken up, right, down, left):
# - BFS, in the order they join the queue, until the end comes out: 14.
# - Dijkstra's, in order of cost: the 9 cells left of the wall that cost 1 to 3,
#   then (1,2) at 5, (2,2) at 10, (3,2) at 11, then (3,1) and the end at 12. (3,1)
#   comes out before the end because it was pushed first: 14.
# - A*, in order of f = g + h with h = |x - 4| + |y - 2|: (0,2) f 4; (0,1), (0,3),
#   (1,1), (1,3) f 6; (1,2), (0,0), (0,4), (1,0), (1,4) f 8; (2,2) and (3,2) f 12;
#   then the end f 12, while (3,1) and (3,3) have f 14 and are never expanded: 13.
#
# With (2, 2) made into a wall there is no path, and all three visit the
# 10 cells left of the wall.

HAND_WALLS = [(2, 0), (2, 1), (2, 3), (2, 4)]
HAND_ORDER = {
    BFS: [(0, 2), (0, 1), (1, 2), (0, 3), (0, 0), (1, 1), (2, 2), (1, 3), (0, 4), (1, 0),
          (3, 2), (1, 4), (3, 1), (4, 2)],
    Dijkstra: [(0, 2), (0, 1), (0, 3), (0, 0), (1, 1), (1, 3), (0, 4), (1, 0), (1, 4), (1, 2),
               (2, 2), (3, 2), (3, 1), (4, 2)],
    AStar: [(0, 2), (0, 1), (0, 3), (1, 1), (1, 3), (1, 2), (0, 0), (0, 4), (1, 0), (1, 4),
            (2, 2), (3, 2), (4, 2)],
}
HAND_PATH = [(0, 2), (1, 2), (2, 2), (3, 2), (4, 2)]


def handGrid(blocked=False):
    if blocked:
        return makeGrid(5, 5, (0, 2), (4, 2), walls=HAND_WALLS + [(2, 2)], weights=[(1, 2)])
    return makeGrid(5, 5, (0, 2), (4, 2), walls=HAND_WALLS, weights=[(1, 2), (2, 2)])


@pytest.mark.parametrize("algorithmClass", [BFS, Dijkstra, AStar])
def test_hand_grid_path_cost_with_weighted_cells_on_the_path(algorithmClass):
    steps, path, result = Metrics.measure(algorithmClass(), handGrid())
    assert [(n.x, n.y) for n in path] == HAND_PATH
    assert [n.cellType for n in path].count("weighted") == 2
    assert result.pathLength == 5
    assert result.pathCost == 12  # 5 + 5 + 1 + 1


@pytest.mark.parametrize("algorithmClass, visited", [(BFS, 14), (Dijkstra, 14), (AStar, 13)])
def test_hand_grid_nodes_visited_equals_the_number_of_steps(algorithmClass, visited):
    steps, path, result = Metrics.measure(algorithmClass(), handGrid())
    assert [(s.currentNode.x, s.currentNode.y) for s in steps] == HAND_ORDER[algorithmClass]
    assert result.nodesVisited == len(steps) == visited


@pytest.mark.parametrize("algorithmClass", [BFS, Dijkstra, AStar])
def test_hand_grid_with_no_path_gives_length_and_cost_0(algorithmClass):
    steps, path, result = Metrics.measure(algorithmClass(), handGrid(blocked=True))
    assert path == []
    assert result.pathLength == 0
    assert result.pathCost == 0
    assert result.nodesVisited == len(steps) == 10


@pytest.mark.parametrize("algorithmClass", [BFS, Dijkstra, AStar])
def test_hand_grid_time_is_0_or_more_every_run(algorithmClass):
    # The time varies slightly between runs, so no exact value is tested.
    for _ in range(20):
        steps, path, result = Metrics.measure(algorithmClass(), handGrid())
        assert result.timeElapsed >= 0
