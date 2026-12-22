import pytest

from algorithms import BFS, Step
from grid import Grid
from visualiser import (
    COLOURS, FRONTIER, PATH, UNTOUCHED, VISITED, Visualiser, displayStateAt,
)


# A tiny run on a 5x5 grid, written by hand:
#   step 1 expands (0,0), adds (1,0) and (0,1)
#   step 2 expands (1,0), adds (2,0) and (1,1)
#   step 3 expands (2,0), which is the end
def tinyRun():
    grid = Grid(5, 5)
    grid.setStart(0, 0)
    grid.setEnd(2, 0)
    n = grid.nodes
    steps = [
        Step(1, n[0][0], [n[1][0], n[0][1]], [], 2),
        Step(2, n[1][0], [n[2][0], n[1][1]], [], 3),
        Step(3, n[2][0], [], [], 2),
    ]
    path = [n[0][0], n[1][0], n[2][0]]
    return grid, steps, path


def stateAt(grid, state, x, y):
    return state[grid.nodes[x][y]]


def test_at_step_0_only_first_node_is_visited_and_its_neighbours_are_frontier():
    grid, steps, path = tinyRun()
    state = displayStateAt(grid, steps, 0, path)

    assert stateAt(grid, state, 0, 0) == VISITED
    assert stateAt(grid, state, 1, 0) == FRONTIER
    assert stateAt(grid, state, 0, 1) == FRONTIER
    others = [s for node, s in state.items()
              if (node.x, node.y) not in [(0, 0), (1, 0), (0, 1)]]
    assert len(others) == 22
    assert all(s == UNTOUCHED for s in others)


def test_every_node_gets_a_state():
    grid, steps, path = tinyRun()
    state = displayStateAt(grid, steps, 0, path)
    assert len(state) == 25


def test_loop_includes_step_i_itself():
    grid, steps, path = tinyRun()
    state = displayStateAt(grid, steps, 1, path)
    assert stateAt(grid, state, 1, 0) == VISITED
    assert stateAt(grid, state, 2, 0) == FRONTIER
    assert stateAt(grid, state, 1, 1) == FRONTIER


def test_at_last_step_every_path_node_is_path():
    grid, steps, path = tinyRun()
    state = displayStateAt(grid, steps, 2, path)
    assert all(state[node] == PATH for node in path)
    assert stateAt(grid, state, 0, 1) == FRONTIER
    assert stateAt(grid, state, 1, 1) == FRONTIER


def test_path_is_not_shown_before_the_last_step():
    grid, steps, path = tinyRun()
    state = displayStateAt(grid, steps, 1, path)
    assert PATH not in state.values()


def test_last_step_with_no_path_shows_no_path():
    grid, steps, path = tinyRun()
    state = displayStateAt(grid, steps, 2, [])
    assert PATH not in state.values()
    assert stateAt(grid, state, 2, 0) == VISITED


def test_step_2_then_step_1_is_the_same_as_step_1_directly():
    grid, steps, path = tinyRun()
    displayStateAt(grid, steps, 2, path)
    afterGoingBack = displayStateAt(grid, steps, 1, path)
    direct = displayStateAt(grid, steps, 1, path)
    assert afterGoingBack == direct


@pytest.mark.parametrize("i", [-1, 3, 10])
def test_step_index_out_of_range_is_rejected(i):
    grid, steps, path = tinyRun()
    with pytest.raises(ValueError):
        displayStateAt(grid, steps, i, path)


# --- Colours on the canvas (decision table 9.2) ---

def fillOf(visualiser, x, y):
    return visualiser.canvas.itemcget(visualiser.rectangles[(x, y)], "fill")


def allFills(visualiser):
    return {position: visualiser.canvas.itemcget(rectangle, "fill")
            for position, rectangle in visualiser.rectangles.items()}


def test_start_stays_green_even_though_it_is_visited(root):
    grid, steps, path = tinyRun()
    visualiser = Visualiser(root, grid)
    visualiser.loadRun(steps, path)
    assert visualiser.state[grid.startNode] == VISITED
    assert fillOf(visualiser, 0, 0) == COLOURS["start"]


def test_end_stays_red_on_the_path(root):
    grid, steps, path = tinyRun()
    visualiser = Visualiser(root, grid)
    visualiser.loadRun(steps, path)
    visualiser.showStep(2)
    assert fillOf(visualiser, 2, 0) == COLOURS["end"]
    assert fillOf(visualiser, 1, 0) == COLOURS["path"]


def test_step_colours_follow_table_9_2(root):
    grid, steps, path = tinyRun()
    grid.setObstacle(4, 4)
    grid.setWeight(3, 3)
    visualiser = Visualiser(root, grid)
    visualiser.loadRun(steps, path)
    visualiser.showStep(1)
    assert fillOf(visualiser, 1, 0) == COLOURS["visited"]
    assert fillOf(visualiser, 2, 0) == COLOURS["end"]
    assert fillOf(visualiser, 1, 1) == COLOURS["frontier"]
    assert fillOf(visualiser, 4, 4) == COLOURS["wall"]
    assert fillOf(visualiser, 3, 3) == COLOURS["weighted"]
    assert fillOf(visualiser, 4, 0) == COLOURS["empty"]


def test_weighted_cell_keeps_its_label_when_visited(root):
    grid, steps, path = tinyRun()
    grid.setWeight(0, 1)
    visualiser = Visualiser(root, grid)
    visualiser.loadRun(steps, path)
    assert fillOf(visualiser, 0, 1) == COLOURS["frontier"]
    label = visualiser.labels[(0, 1)]
    assert visualiser.canvas.itemcget(label, "text") == "5"


def test_step_forward_then_back_matches_jumping_straight_there(root):
    grid, steps, path = tinyRun()
    visualiser = Visualiser(root, grid)
    visualiser.loadRun(steps, path)
    visualiser.showStep(1)
    direct = allFills(visualiser)

    visualiser.showStep(0)
    visualiser.stepForward()
    visualiser.stepForward()
    visualiser.stepBack()
    assert visualiser.currentStep == 1
    assert allFills(visualiser) == direct


def test_stepping_forward_matches_rebuilding_at_every_step_of_a_real_run(root):
    grid = Grid(12, 10)
    grid.setStart(1, 1)
    grid.setEnd(10, 8)
    for y in range(0, 8):
        grid.setObstacle(5, y)
    grid.setWeight(3, 5)
    steps, path = BFS().run(grid)
    visualiser = Visualiser(root, grid)
    visualiser.loadRun(steps, path)

    for i in range(1, len(steps)):
        assert visualiser.stepForward()
        stepped = (dict(visualiser.state), allFills(visualiser))
        visualiser.showStep(i)
        rebuilt = (visualiser.state, allFills(visualiser))
        assert stepped == rebuilt


def test_cannot_step_past_either_end(root):
    grid, steps, path = tinyRun()
    visualiser = Visualiser(root, grid)
    assert visualiser.stepForward() is False
    assert visualiser.stepBack() is False

    visualiser.loadRun(steps, path)
    assert visualiser.stepBack() is False
    assert visualiser.currentStep == 0
    visualiser.showStep(2)
    assert visualiser.stepForward() is False
    assert visualiser.currentStep == 2


def test_step_label_is_one_more_than_the_index(root):
    grid, steps, path = tinyRun()
    visualiser = Visualiser(root, grid)
    visualiser.loadRun(steps, path)
    assert visualiser.stepText() == "Step 1 of 3"
    visualiser.showStep(2)
    assert visualiser.stepText() == "Step 3 of 3"


def test_clear_run_goes_back_to_editing_colours(root):
    grid, steps, path = tinyRun()
    visualiser = Visualiser(root, grid)
    visualiser.loadRun(steps, path)
    visualiser.showStep(2)
    visualiser.clearRun()
    assert visualiser.state is None
    assert fillOf(visualiser, 1, 0) == COLOURS["empty"]
    assert fillOf(visualiser, 0, 0) == COLOURS["start"]
