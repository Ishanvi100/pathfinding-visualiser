"""Click-and-drag on the grid.

<B1-Motion> fires for every pixel the mouse moves with the button held. The
drag only acts when the mouse moves into a new cell, and it paints rather than
toggles: if the first click made a wall, the drag makes walls; if it removed
one, the drag removes them. Weights work the same way. In Set Start and Set End
modes the drag is ignored. The drag follows decision table 9.1 like a click:
nothing on screens 2 and 3, nothing outside the grid, never over the start or end.

When the mouse moves fast, Windows doesn't report every pixel, so the mouse can
jump over cells. The drag paints every cell on the straight line from the last
cell to the new one (Bresenham's line algorithm), so there are no gaps.
"""
from types import SimpleNamespace

import pytest

from controller import EDIT_BLOCKED_MESSAGE, Controller, lineCells
from grid import Grid
from visualiser import COLOURS, Visualiser
from test_results_screen import openResults, runToEnd


@pytest.fixture
def app(root):
    grid = Grid(10, 10)
    visualiser = Visualiser(root, grid)
    controller = Controller(grid, visualiser)
    yield controller.grid, visualiser, controller
    controller.pause()


def centre(visualiser, x, y):
    return SimpleNamespace(x=(x + 0.5) * visualiser.cellWidth, y=(y + 0.5) * visualiser.cellHeight)


def press(controller, x, y):
    controller.handleGridClick(centre(controller.visualiser, x, y))


def moveTo(controller, x, y):
    controller.handleGridDrag(centre(controller.visualiser, x, y))


def moveByPixels(controller, x0, y0, x1, y1, step=1):
    """Move the mouse in a straight line one pixel (or step pixels) at a time,
    the way <B1-Motion> really fires, from the centre of one cell to another."""
    v = controller.visualiser
    start, end = centre(v, x0, y0), centre(v, x1, y1)
    count = int(max(abs(end.x - start.x), abs(end.y - start.y)) // step)
    for i in range(1, count + 1):
        controller.handleGridDrag(SimpleNamespace(x=start.x + (end.x - start.x) * i / count,
                                                  y=start.y + (end.y - start.y) * i / count))


def release(controller):
    controller.endDrag()


def row(grid, y, width=10):
    return [grid.getNode(x, y).cellType for x in range(width)]


def mode(visualiser, name):
    visualiser.modeButtons[name].invoke()


# --- The bindings ---

def test_drag_and_release_are_bound_on_the_canvas(app):
    _, visualiser, _ = app
    assert visualiser.canvas.bind("<B1-Motion>")
    assert visualiser.canvas.bind("<ButtonRelease-1>")
    assert visualiser.canvas.bind("<Button-1>")


# --- The line between two cells ---

def test_line_along_a_row_and_a_column():
    assert lineCells(1, 2, 5, 2) == [(1, 2), (2, 2), (3, 2), (4, 2), (5, 2)]
    assert lineCells(3, 4, 3, 0) == [(3, 4), (3, 3), (3, 2), (3, 1), (3, 0)]


def test_line_backwards():
    assert lineCells(5, 2, 1, 2) == [(5, 2), (4, 2), (3, 2), (2, 2), (1, 2)]


def test_line_diagonal():
    assert lineCells(0, 0, 3, 3) == [(0, 0), (1, 1), (2, 2), (3, 3)]
    assert lineCells(3, 0, 0, 3) == [(3, 0), (2, 1), (1, 2), (0, 3)]


def test_line_shallow_and_steep():
    # Each cell is the one nearest the true line (y = 0.4x, then x = 0.4y).
    # These lines never pass exactly halfway between two cells, so only one answer is right.
    assert lineCells(0, 0, 5, 2) == [(0, 0), (1, 0), (2, 1), (3, 1), (4, 2), (5, 2)]
    assert lineCells(0, 0, 2, 5) == [(0, 0), (0, 1), (1, 2), (1, 3), (2, 4), (2, 5)]


def test_line_with_one_cell():
    assert lineCells(2, 2, 2, 2) == [(2, 2)]


@pytest.mark.parametrize("end", [(9, 3), (-4, 7), (2, -8), (-6, -6), (0, 9)])
def test_line_has_no_gaps_and_ends_in_the_right_places(end):
    cells = lineCells(0, 0, *end)
    assert cells[0] == (0, 0) and cells[-1] == end
    assert all(max(abs(a[0] - b[0]), abs(a[1] - b[1])) == 1 for a, b in zip(cells, cells[1:]))
    assert len(cells) == max(abs(end[0]), abs(end[1])) + 1


# --- Walls ---

def test_drag_from_an_empty_cell_paints_walls(app):
    grid, _, controller = app
    press(controller, 1, 2)
    moveByPixels(controller, 1, 2, 6, 2)
    release(controller)
    assert row(grid, 2) == ["empty"] + ["wall"] * 6 + ["empty"] * 3


def test_drag_from_a_wall_removes_walls(app):
    grid, _, controller = app
    for x in range(10):
        grid.setObstacle(x, 4)
    press(controller, 2, 4)
    moveByPixels(controller, 2, 4, 7, 4)
    release(controller)
    assert row(grid, 4) == ["wall"] * 2 + ["empty"] * 6 + ["wall"] * 2


def test_one_cell_is_not_toggled_by_many_pixel_moves(app):
    # Every pixel inside the same cell fires <B1-Motion>; the cell must change only once.
    grid, visualiser, controller = app
    press(controller, 3, 3)
    w = visualiser.cellWidth
    for dx in range(-int(w // 2) + 1, int(w // 2)):
        controller.handleGridDrag(SimpleNamespace(x=3.5 * w + dx, y=3.5 * visualiser.cellHeight))
    assert grid.getNode(3, 3).cellType == "wall"


def test_moves_inside_one_cell_do_not_look_at_the_grid_again(app, monkeypatch):
    # Only act when the mouse moves into a new cell: the pixel moves after that,
    # inside the same cell, return straight away without looking up the cell.
    grid, visualiser, controller = app
    press(controller, 0, 0)
    moveTo(controller, 1, 0)
    looked = []
    original = grid.isValidPosition
    monkeypatch.setattr(grid, "isValidPosition", lambda x, y: (looked.append((x, y)), original(x, y))[1])
    w, h = visualiser.cellWidth, visualiser.cellHeight
    for dx in range(-5, 6):
        controller.handleGridDrag(SimpleNamespace(x=1.5 * w + dx, y=0.5 * h))
    assert looked == []
    moveTo(controller, 2, 0)
    # A new cell is looked up (and again when it is painted).
    assert looked and set(looked) == {(2, 0)}


def test_each_new_cell_is_changed_once(app, monkeypatch):
    grid, _, controller = app
    changed = []
    original = controller.applyMode
    monkeypatch.setattr(controller, "applyMode", lambda node: (changed.append((node.x, node.y)), original(node)))
    press(controller, 0, 0)
    moveByPixels(controller, 0, 0, 4, 0)
    assert changed == [(0, 0), (1, 0), (2, 0), (3, 0), (4, 0)]


def test_painting_never_toggles_a_cell_back(app):
    # Going back over cells already painted leaves them painted.
    grid, _, controller = app
    press(controller, 1, 1)
    moveByPixels(controller, 1, 1, 5, 1)
    moveByPixels(controller, 5, 1, 1, 1)
    moveByPixels(controller, 1, 1, 5, 1)
    assert row(grid, 1) == ["empty"] + ["wall"] * 5 + ["empty"] * 4


def test_adding_walls_leaves_existing_walls(app):
    grid, _, controller = app
    grid.setObstacle(3, 0)
    press(controller, 1, 0)
    moveByPixels(controller, 1, 0, 5, 0)
    assert row(grid, 0)[1:6] == ["wall"] * 5


def test_removing_walls_leaves_empty_cells_empty(app):
    grid, _, controller = app
    for x in (1, 2, 4):
        grid.setObstacle(x, 0)
    press(controller, 1, 0)
    moveByPixels(controller, 1, 0, 5, 0)
    assert row(grid, 0)[1:6] == ["empty"] * 5


def test_painting_walls_covers_weights_as_a_click_does(app):
    grid, _, controller = app
    grid.setWeight(3, 0)
    press(controller, 1, 0)
    moveByPixels(controller, 1, 0, 4, 0)
    assert grid.getNode(3, 0).cellType == "wall"


def test_removing_walls_leaves_weights_alone(app):
    grid, _, controller = app
    grid.setObstacle(1, 0)
    grid.setWeight(2, 0)
    grid.setObstacle(3, 0)
    press(controller, 1, 0)
    moveByPixels(controller, 1, 0, 3, 0)
    assert row(grid, 0)[1:4] == ["empty", "weighted", "empty"]


def test_drag_in_a_column_and_diagonally(app):
    grid, _, controller = app
    press(controller, 0, 0)
    moveByPixels(controller, 0, 0, 0, 4)
    assert [grid.getNode(0, y).cellType for y in range(5)] == ["wall"] * 5
    release(controller)
    press(controller, 5, 5)
    moveTo(controller, 6, 6)
    moveTo(controller, 7, 7)
    assert [grid.getNode(i, i).cellType for i in (5, 6, 7)] == ["wall"] * 3


def test_a_jump_over_several_cells_paints_the_cells_in_between(app):
    # One motion event far from the last one, as happens when the mouse moves fast.
    grid, _, controller = app
    press(controller, 1, 6)
    moveTo(controller, 8, 6)
    assert row(grid, 6) == ["empty"] + ["wall"] * 8 + ["empty"]


def test_a_diagonal_jump_paints_the_line(app):
    grid, _, controller = app
    press(controller, 0, 0)
    moveTo(controller, 6, 3)
    for x, y in lineCells(0, 0, 6, 3):
        assert grid.getNode(x, y).cellType == "wall"
    assert sum(node.cellType == "wall" for column in grid.nodes for node in column) == 7


def test_a_jump_over_the_start_and_end_skips_them(app):
    grid, _, controller = app
    grid.setStart(3, 4)
    grid.setEnd(5, 4)
    press(controller, 0, 4)
    moveTo(controller, 9, 4)
    assert grid.startNode is grid.getNode(3, 4) and grid.endNode is grid.getNode(5, 4)
    assert [row(grid, 4)[x] for x in (0, 1, 2, 4, 6, 7, 8, 9)] == ["wall"] * 8


def test_a_jump_from_off_the_grid_paints_only_cells_on_it(app):
    grid, _, controller = app
    press(controller, 7, 2)
    moveTo(controller, 13, 2)     # off the right-hand edge
    moveTo(controller, 4, 2)      # straight back across
    assert row(grid, 2) == ["empty"] * 4 + ["wall"] * 6


def test_a_jump_that_removes_walls(app):
    grid, _, controller = app
    for x in range(10):
        grid.setObstacle(x, 8)
    press(controller, 0, 8)
    moveTo(controller, 9, 8)
    assert row(grid, 8) == ["empty"] * 10


# --- Weights ---

def test_weight_mode_paints_weights(app):
    grid, visualiser, controller = app
    mode(visualiser, "weight")
    press(controller, 0, 5)
    moveByPixels(controller, 0, 5, 3, 5)
    assert row(grid, 5)[:4] == ["weighted"] * 4


def test_weight_mode_drag_from_a_weight_removes_weights_only(app):
    grid, visualiser, controller = app
    mode(visualiser, "weight")
    grid.setWeight(0, 5)
    grid.setObstacle(1, 5)
    grid.setWeight(2, 5)
    press(controller, 0, 5)
    moveByPixels(controller, 0, 5, 3, 5)
    assert row(grid, 5)[:4] == ["empty", "wall", "empty", "empty"]


# --- Set Start and Set End ---

@pytest.mark.parametrize("name", ["start", "end"])
def test_drag_ignored_in_set_start_and_set_end(app, name):
    grid, visualiser, controller = app
    mode(visualiser, name)
    press(controller, 2, 2)
    moveByPixels(controller, 2, 2, 6, 2)
    marker = grid.startNode if name == "start" else grid.endNode
    assert marker is grid.getNode(2, 2)
    assert row(grid, 2) == ["empty"] * 10


# --- Decision table 9.1 ---

def test_drag_skips_the_start_and_end_and_carries_on(app):
    grid, _, controller = app
    grid.setStart(3, 0)
    grid.setEnd(5, 0)
    press(controller, 1, 0)
    moveByPixels(controller, 1, 0, 7, 0)
    assert grid.startNode is grid.getNode(3, 0) and grid.endNode is grid.getNode(5, 0)
    assert [row(grid, 0)[x] for x in (1, 2, 4, 6, 7)] == ["wall"] * 5


def test_press_on_the_start_does_not_start_a_drag(app):
    grid, _, controller = app
    grid.setStart(0, 0)
    press(controller, 0, 0)
    moveByPixels(controller, 0, 0, 4, 0)
    assert row(grid, 0) == ["empty"] * 10


def test_a_rejected_click_ends_an_earlier_drag(app):
    # Normally releasing the button ends a drag. If a release were ever missed,
    # a click that is turned down (here, on the start) must still stop painting.
    grid, _, controller = app
    grid.setStart(5, 5)
    press(controller, 0, 0)          # starts a wall-painting drag, never released
    press(controller, 5, 5)          # rule 3: on the start, so turned down
    moveByPixels(controller, 5, 5, 8, 5)
    assert row(grid, 5) == ["empty"] * 10


def test_drag_off_the_grid_and_back_on(app):
    grid, visualiser, controller = app
    press(controller, 8, 0)
    moveTo(controller, 9, 0)
    moveTo(controller, 10, 0)   # off the right-hand edge
    moveTo(controller, 11, 0)
    moveTo(controller, 9, 1)    # back on
    assert row(grid, 0)[8:] == ["wall", "wall"]
    assert grid.getNode(9, 1).cellType == "wall"


def test_press_outside_the_grid_does_not_start_a_drag(app):
    grid, _, controller = app
    press(controller, 10, 0)
    moveTo(controller, 9, 0)
    moveTo(controller, 8, 0)
    assert row(grid, 0) == ["empty"] * 10


def test_no_drag_on_screen_2(app):
    grid, visualiser, controller = app
    grid.setStart(0, 9)
    grid.setEnd(9, 9)
    runToEnd(controller, "BFS")
    press(controller, 1, 1)
    moveByPixels(controller, 1, 1, 5, 1)
    assert row(grid, 1) == ["empty"] * 10
    assert visualiser.statusLabel.cget("text") == EDIT_BLOCKED_MESSAGE


def test_no_drag_on_screen_3(app):
    grid, _, controller = app
    grid.setStart(0, 9)
    grid.setEnd(9, 9)
    openResults(controller, "BFS")
    press(controller, 1, 1)
    moveByPixels(controller, 1, 1, 5, 1)
    assert row(grid, 1) == ["empty"] * 10


def test_drag_that_carries_on_into_a_run_does_nothing(app):
    # Safety check: if the screen changes during a drag, the drag stops painting.
    grid, _, controller = app
    grid.setStart(0, 9)
    grid.setEnd(9, 9)
    press(controller, 1, 1)
    runToEnd(controller, "BFS")
    moveByPixels(controller, 1, 1, 5, 1)
    assert row(grid, 1) == ["empty", "wall"] + ["empty"] * 8


# --- Ending the drag, redrawing and A5 ---

def test_release_ends_the_drag(app):
    grid, _, controller = app
    press(controller, 0, 0)
    release(controller)
    assert controller.dragAdding is None
    moveByPixels(controller, 0, 0, 4, 0)
    assert row(grid, 0) == ["wall"] + ["empty"] * 9


def releaseAt(controller, x, y):
    """Let go of the button over cell (x, y), as Tk does: the release has a position."""
    controller.endDrag(centre(controller.visualiser, x, y))


def test_release_paints_up_to_where_the_button_was_let_go(app):
    # After a fast drag, Windows can send the release without a motion event for
    # the last few cells (found in the real window: cells 91 to 94 of 94 missed).
    grid, _, controller = app
    press(controller, 1, 0)
    moveTo(controller, 4, 0)
    releaseAt(controller, 8, 0)
    assert row(grid, 0) == ["empty"] + ["wall"] * 8 + ["empty"]
    assert controller.dragAdding is None


def test_release_with_no_motion_at_all_paints_the_line(app):
    grid, _, controller = app
    press(controller, 0, 5)
    releaseAt(controller, 6, 5)
    assert row(grid, 5) == ["wall"] * 7 + ["empty"] * 3


def test_release_on_the_pressed_cell_does_not_toggle_it_back(app):
    grid, _, controller = app
    press(controller, 3, 3)
    releaseAt(controller, 3, 3)
    assert grid.getNode(3, 3).cellType == "wall"


def test_release_on_the_last_painted_cell_changes_nothing_more(app):
    grid, _, controller = app
    press(controller, 0, 0)
    moveByPixels(controller, 0, 0, 5, 0)
    before = row(grid, 0)
    releaseAt(controller, 5, 0)
    assert row(grid, 0) == before == ["wall"] * 6 + ["empty"] * 4


def test_release_outside_the_grid_paints_up_to_the_edge(app):
    grid, visualiser, controller = app
    press(controller, 6, 2)
    controller.endDrag(SimpleNamespace(x=visualiser.cellWidth * 12.5, y=visualiser.cellHeight * 2.5))
    assert row(grid, 2) == ["empty"] * 6 + ["wall"] * 4


def test_release_after_a_rejected_click_paints_nothing(app):
    grid, _, controller = app
    grid.setStart(0, 0)
    press(controller, 0, 0)          # rule 3: the start, so no drag
    releaseAt(controller, 6, 0)
    assert row(grid, 0) == ["empty"] * 10


def test_release_on_screen_2_paints_nothing(app):
    grid, _, controller = app
    grid.setStart(0, 9)
    grid.setEnd(9, 9)
    press(controller, 1, 1)
    runToEnd(controller, "BFS")
    releaseAt(controller, 6, 1)
    assert row(grid, 1) == ["empty", "wall"] + ["empty"] * 8


def test_release_in_set_start_mode_moves_nothing(app):
    grid, _, controller = app
    controller.setMode("start")
    press(controller, 2, 2)
    releaseAt(controller, 7, 2)
    assert grid.startNode is grid.getNode(2, 2)
    assert row(grid, 2) == ["empty"] * 10


def test_each_drag_follows_its_own_first_click(app):
    grid, _, controller = app
    press(controller, 0, 0)
    moveByPixels(controller, 0, 0, 4, 0)
    release(controller)
    press(controller, 2, 0)            # now a wall: this drag removes walls
    moveByPixels(controller, 2, 0, 4, 0)
    release(controller)
    assert row(grid, 0)[:5] == ["wall", "wall", "empty", "empty", "empty"]


def test_painted_cells_are_redrawn(app):
    grid, visualiser, controller = app
    press(controller, 0, 3)
    moveByPixels(controller, 0, 3, 4, 3)
    for x in range(5):
        assert visualiser.canvas.itemcget(visualiser.rectangles[(x, 3)], "fill") == COLOURS["wall"]


def test_drag_empties_the_comparison_results(app):
    # A5: each cell the drag changes is an edit.
    grid, _, controller = app
    press(controller, 0, 0)
    controller.comparisonResults = {"BFS": object()}
    moveTo(controller, 1, 0)
    assert controller.comparisonResults == {}


def test_moving_over_cells_already_painted_keeps_the_results(app):
    # Nothing changes, so nothing to clear.
    grid, _, controller = app
    press(controller, 0, 0)
    moveTo(controller, 1, 0)
    controller.comparisonResults = {"BFS": object()}
    moveTo(controller, 0, 0)
    moveTo(controller, 1, 0)
    assert list(controller.comparisonResults) == ["BFS"]
