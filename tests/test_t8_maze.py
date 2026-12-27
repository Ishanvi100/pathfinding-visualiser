"""T8: A* on a maze with a single narrow corridor, and on mazes with dead ends.

The test plan expects A* to visit fewer nodes than BFS and Dijkstra's on a maze
with a single narrow corridor. With only one way through, every algorithm has to
visit every cell between the start and the end, so all three visit the same
number. These tests record that finding, and show where A* does save work: on
mazes with dead ends.
"""
import random

import pytest

from algorithms import BFS, AStar, Dijkstra
from grid import Grid

ALL = [BFS, Dijkstra, AStar]
MAZE_SIZE = 15


def corridorWalls(n=MAZE_SIZE):
    """One corridor, one cell wide, winding left and right down the grid.
    Every odd row is a wall with a single gap, at the right end and the left end in turn."""
    walls = []
    for y in range(1, n, 2):
        gap = n - 1 if (y // 2) % 2 == 0 else 0
        walls += [(x, y) for x in range(n) if x != gap]
    return walls


def deadEndMazeWalls(seed, n=MAZE_SIZE):
    """A maze with one route between any two cells but many dead ends, made by a
    random depth-first search from (0, 0). Cells are at even (x, y); a wall
    between two cells is knocked down when the search moves between them."""
    rng = random.Random(seed)
    walls = {(x, y) for x in range(n) for y in range(n)}
    walls.discard((0, 0))
    seen = {(0, 0)}
    stack = [(0, 0)]
    while stack:
        x, y = stack[-1]
        options = [(x + dx, y + dy, x + dx // 2, y + dy // 2)
                   for dx, dy in [(2, 0), (-2, 0), (0, 2), (0, -2)]
                   if 0 <= x + dx < n and 0 <= y + dy < n and (x + dx, y + dy) not in seen]
        if not options:
            stack.pop()
            continue
        nx, ny, between_x, between_y = rng.choice(options)
        seen.add((nx, ny))
        walls.discard((nx, ny))
        walls.discard((between_x, between_y))
        stack.append((nx, ny))
    return sorted(walls)


def buildMaze(walls, start, end, n=MAZE_SIZE):
    grid = Grid(n, n)
    for x, y in walls:
        grid.setObstacle(x, y)
    grid.setStart(*start)
    grid.setEnd(*end)
    return grid


def corridorMaze():
    return buildMaze(corridorWalls(), (0, 0), (0, MAZE_SIZE - 1))


def visited(algorithmClass, grid):
    steps, path = algorithmClass().run(grid)
    return len(steps), path


# --- The corridor maze used for T8 ---

def test_corridor_maze_is_a_single_corridor_one_cell_wide():
    grid = corridorMaze()
    openCells = [node for column in grid.nodes for node in column if node.cellType != "wall"]
    assert len(openCells) == 127
    for node in openCells:
        ways = [n for n in grid.getNeighbours(node) if n.cellType != "wall"]
        # Two ways in or out, or one at the two ends: no branches, no dead ends.
        assert len(ways) in (1, 2)
    ends = [node for node in openCells
            if len([n for n in grid.getNeighbours(node) if n.cellType != "wall"]) == 1]
    assert {(n.x, n.y) for n in ends} == {(0, 0), (0, MAZE_SIZE - 1)}


def test_t8_all_three_visit_the_same_number_of_nodes_in_the_corridor():
    # This is the T8 finding: A* does not visit fewer nodes here.
    counts = [visited(algorithm, corridorMaze())[0] for algorithm in ALL]
    assert counts == [127, 127, 127]


def test_t8_all_three_find_the_same_path_through_every_cell():
    paths = [visited(algorithm, corridorMaze())[1] for algorithm in ALL]
    for path in paths:
        assert len(path) - 1 == 126
    assert [(n.x, n.y) for n in paths[0]] == [(n.x, n.y) for n in paths[1]] == [(n.x, n.y) for n in paths[2]]


@pytest.mark.parametrize("end", [(14, 2), (7, 8), (0, 14)])
def test_in_a_corridor_every_cell_up_to_the_end_is_visited(end):
    # With one way through, all three visit exactly the cells from the start to the end.
    grid = buildMaze(corridorWalls(), (0, 0), end)
    counts = []
    for algorithm in ALL:
        count, path = visited(algorithm, grid)
        assert count == len(path)
        counts.append(count)
    assert counts[0] == counts[1] == counts[2]


# --- Mazes with dead ends: where A* does save work ---

def test_dead_end_mazes_have_a_path_from_corner_to_corner():
    for seed in range(20):
        steps, path = AStar().run(buildMaze(deadEndMazeWalls(seed), (0, 0), (14, 14)))
        assert path


def test_on_dead_end_mazes_a_star_never_visits_more_and_usually_fewer():
    totals = {algorithm: 0 for algorithm in ALL}
    fewer = 0
    for seed in range(20):
        grid = buildMaze(deadEndMazeWalls(seed), (0, 0), (14, 14))
        counts = {algorithm: visited(algorithm, grid)[0] for algorithm in ALL}
        assert counts[AStar] <= counts[Dijkstra] == counts[BFS]
        fewer += counts[AStar] < counts[Dijkstra]
        for algorithm in ALL:
            totals[algorithm] += counts[algorithm]
    assert totals[BFS] == totals[Dijkstra] == 1730
    assert totals[AStar] == 1532
    assert fewer == 19  # maze 18 is the only one with no saving


def test_maze_5_shows_the_biggest_saving():
    grid = buildMaze(deadEndMazeWalls(5), (0, 0), (14, 14))
    counts = [visited(algorithm, grid)[0] for algorithm in ALL]
    assert counts == [96, 96, 71]
