"""The random maze generator (recursive backtracking with a stack) and the
Random Maze button.

Rooms are the cells where x and y are both even. The generator joins every room
to the maze by exactly one route, so there is always a path from the start
(top-left room) to the end (the room in the far corner). On an even grid size
the last row and column can't hold rooms, so they stay walls.

T20: click Random Maze 10 times and run BFS each time. Expected: a path is
always found.
"""
import random
import sys
from collections import deque

import pytest

from algorithms import BFS, AStar, Dijkstra
from controller import EDITING_SCREEN, FINISHED, MAZE_READY_MESSAGE, RESULTS_SCREEN, Controller
from grid import Grid
from maze import MazeGenerator, lastRoom
from visualiser import COLOURS, Visualiser
from test_results_screen import openResults, runToEnd, shown

SIZES = [5, 6, 7, 8, 10, 25, 50, 99, 100]
RECTANGLES = [(5, 100), (100, 5), (20, 31), (31, 20)]


def maze(width, height, seed=0):
    grid = Grid(width, height)
    generator = MazeGenerator(random.Random(seed))
    generator.generate(grid)
    return grid, generator


def isRoom(x, y):
    return x % 2 == 0 and y % 2 == 0


def rooms(grid):
    return [grid.getNode(x, y) for x in range(grid.width) for y in range(grid.height) if isRoom(x, y)]


def openCells(grid):
    return [node for column in grid.nodes for node in column if node.cellType != "wall"]


def reachable(grid):
    """Every open cell that can be reached from the start, without using an algorithm under test."""
    seen = {grid.startNode}
    queue = deque([grid.startNode])
    while queue:
        node = queue.popleft()
        for neighbour in grid.getNeighbours(node):
            if neighbour not in seen:
                seen.add(neighbour)
                queue.append(neighbour)
    return seen


# --- The maze itself ---

def test_last_room():
    assert [lastRoom(n) for n in (5, 6, 7, 8, 99, 100)] == [4, 4, 6, 6, 98, 98]


@pytest.mark.parametrize("size", SIZES)
def test_every_room_is_open(size):
    grid, _ = maze(size, size)
    assert all(room.cellType == "empty" for room in rooms(grid))


@pytest.mark.parametrize("size", SIZES)
def test_cells_with_both_coordinates_odd_are_walls(size):
    # The "pillars" between rooms are never knocked down.
    grid, _ = maze(size, size)
    assert all(grid.getNode(x, y).cellType == "wall"
               for x in range(1, size, 2) for y in range(1, size, 2))


@pytest.mark.parametrize("size", SIZES)
def test_every_open_cell_can_be_reached_from_the_start(size):
    grid, _ = maze(size, size)
    assert reachable(grid) == set(openCells(grid))


@pytest.mark.parametrize("size", SIZES)
def test_exactly_one_route_between_any_two_rooms(size):
    # A maze with r rooms joined by exactly one route each has r - 1 gaps
    # knocked through, so r + (r - 1) open cells. Any extra gap would make a loop.
    grid, _ = maze(size, size)
    r = len(rooms(grid))
    assert len(openCells(grid)) == 2 * r - 1


@pytest.mark.parametrize("width, height", RECTANGLES)
def test_rectangular_grids(width, height):
    grid, _ = maze(width, height)
    assert reachable(grid) == set(openCells(grid))
    assert len(openCells(grid)) == 2 * len(rooms(grid)) - 1


@pytest.mark.parametrize("size", [6, 8, 10, 50, 100])
def test_even_size_last_row_and_column_stay_walls(size):
    grid, _ = maze(size, size)
    assert all(grid.getNode(size - 1, y).cellType == "wall" for y in range(size))
    assert all(grid.getNode(x, size - 1).cellType == "wall" for x in range(size))


@pytest.mark.parametrize("size", [5, 7, 25, 99])
def test_odd_size_uses_the_last_row_and_column(size):
    grid, _ = maze(size, size)
    assert grid.getNode(size - 1, size - 1).cellType == "empty"
    assert any(grid.getNode(size - 1, y).cellType == "empty" for y in range(size))


@pytest.mark.parametrize("size", SIZES)
def test_start_top_left_end_in_the_far_room(size):
    grid, _ = maze(size, size)
    assert grid.startNode is grid.getNode(0, 0)
    assert grid.endNode is grid.getNode(lastRoom(size), lastRoom(size))
    assert grid.startNode.cellType == "empty" and grid.endNode.cellType == "empty"


def test_old_walls_weights_start_and_end_are_replaced():
    grid = Grid(9, 9)
    for x, y in [(1, 1), (3, 3)]:
        grid.setWeight(x, y)
    grid.setStart(8, 0)
    grid.setEnd(0, 8)
    MazeGenerator(random.Random(0)).generate(grid)
    assert all(node.cellType in ("wall", "empty") for column in grid.nodes for node in column)
    assert grid.startNode is grid.getNode(0, 0)
    assert grid.endNode is grid.getNode(8, 8)


def test_stack_is_empty_and_every_room_visited_at_the_end():
    grid, generator = maze(25, 25)
    assert generator.stack == []
    assert generator.visited == set(rooms(grid))


def test_same_seed_same_maze_different_seed_different_maze():
    def layout(grid):
        return [node.cellType for column in grid.nodes for node in column]
    assert layout(maze(25, 25, seed=4)[0]) == layout(maze(25, 25, seed=4)[0])
    assert layout(maze(25, 25, seed=4)[0]) != layout(maze(25, 25, seed=5)[0])


def test_a_new_maze_each_time_without_a_seed():
    layouts = set()
    for _ in range(5):
        grid = Grid(25, 25)
        MazeGenerator().generate(grid)
        layouts.add(tuple(node.cellType for column in grid.nodes for node in column))
    assert len(layouts) == 5


def test_largest_grid_deeper_than_the_recursion_limit():
    # Why a stack and not recursion: on the largest grids the stack goes deeper
    # than Python's recursion limit, so a recursive version would crash.
    class Deepest(MazeGenerator):
        deepest = 0

        def unvisitedRooms(self, grid, room):
            self.deepest = max(self.deepest, len(self.stack))
            return super().unvisitedRooms(grid, room)

    generator = Deepest(random.Random(0))
    generator.generate(Grid(99, 99))
    assert generator.deepest > sys.getrecursionlimit()


# --- T20: a path is always found ---

@pytest.mark.parametrize("size", SIZES)
def test_t20_bfs_always_finds_a_path(size):
    for seed in range(10):
        grid, _ = maze(size, size, seed)
        steps, path = BFS().run(grid)
        assert path, (size, seed)
        assert path[0] is grid.startNode and path[-1] is grid.endNode
        assert all(node.cellType != "wall" for node in path)
        # Each move goes to a neighbouring cell.
        assert all(abs(a.x - b.x) + abs(a.y - b.y) == 1 for a, b in zip(path, path[1:]))


@pytest.mark.parametrize("size", [7, 25, 50])
def test_all_three_algorithms_find_the_same_path(size):
    # There is only one route through a maze like this, so all three agree.
    for seed in range(5):
        grid, _ = maze(size, size, seed)
        paths = [algorithm().run(grid)[1] for algorithm in (BFS, Dijkstra, AStar)]
        assert paths[0] and paths[0] == paths[1] == paths[2]


# --- The Random Maze button ---

@pytest.fixture
def app(root):
    grid = Grid(9, 9)
    visualiser = Visualiser(root, grid)
    controller = Controller(grid, visualiser)
    controller.mazeGenerator = MazeGenerator(random.Random(0))
    yield controller.grid, visualiser, controller
    controller.pause()


def test_button_next_to_clear_grid_on_screen_1(app):
    _, visualiser, controller = app
    assert visualiser.mazeButton.cget("text") == "Random Maze"
    packed = visualiser.editingControls.pack_slaves()
    assert packed.index(visualiser.mazeButton) == packed.index(visualiser.clearButton) + 1
    assert shown(visualiser.mazeButton)
    placeStartEndAndRun(controller)
    assert not shown(visualiser.mazeButton)


def placeStartEndAndRun(controller):
    controller.grid.setStart(0, 0)
    controller.grid.setEnd(8, 8)
    runToEnd(controller, "BFS")


def test_button_makes_a_maze_and_redraws_it(app):
    grid, visualiser, controller = app
    visualiser.mazeButton.invoke()
    assert grid.startNode is grid.getNode(0, 0) and grid.endNode is grid.getNode(8, 8)
    for x in range(9):
        for y in range(9):
            node = grid.getNode(x, y)
            expected = ("start" if node is grid.startNode else "end" if node is grid.endNode
                        else node.cellType)
            colour = visualiser.canvas.itemcget(visualiser.rectangles[(x, y)], "fill")
            assert colour == COLOURS[expected]
    assert visualiser.statusLabel.cget("text") == MAZE_READY_MESSAGE


def test_button_empties_the_comparison_results(app):
    # A5: the grid has changed, so the stored results are for a different grid.
    grid, visualiser, controller = app
    placeStartEndAndRun(controller)
    visualiser.stopButton.invoke()
    assert controller.comparisonResults
    visualiser.mazeButton.invoke()
    assert controller.comparisonResults == {}


def test_maze_ignored_on_screens_2_and_3(app):
    grid, visualiser, controller = app
    placeStartEndAndRun(controller)
    controller.randomMaze()
    assert grid.startNode is grid.getNode(0, 0) and grid.getNode(4, 4).cellType == "empty"
    assert all(node.cellType == "empty" for column in grid.nodes for node in column)
    visualiser.viewResultsButton.invoke()
    assert controller.currentScreen == RESULTS_SCREEN
    controller.randomMaze()
    assert all(node.cellType == "empty" for column in grid.nodes for node in column)


def test_t20_ten_clicks_bfs_finds_a_path_each_time(app):
    grid, visualiser, controller = app
    controller.mazeGenerator = MazeGenerator()  # a different random maze every click, as in the program
    layouts = set()
    for click in range(10):
        visualiser.mazeButton.invoke()
        layouts.add(tuple(node.cellType for column in grid.nodes for node in column))
        runToEnd(controller, "BFS")
        assert visualiser.finalPath, click
        assert visualiser.statusLabel.cget("text") == FINISHED
        visualiser.stopButton.invoke()
        assert controller.currentScreen == EDITING_SCREEN
    assert len(layouts) > 1


def test_run_straight_after_random_maze(app):
    # The start and end are already placed, so Run works without any more clicks.
    grid, visualiser, controller = app
    visualiser.mazeButton.invoke()
    openResults(controller, "A*")
    assert controller.currentScreen == RESULTS_SCREEN
    assert visualiser.finalPath[0] is grid.startNode and visualiser.finalPath[-1] is grid.endNode
