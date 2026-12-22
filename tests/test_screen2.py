from types import SimpleNamespace

import pytest

from controller import (
    EDIT_BLOCKED_MESSAGE, EDITING_SCREEN, VISUALISATION_SCREEN, Controller,
)
from grid import Grid
from visualiser import COLOURS, VISITED, Visualiser


@pytest.fixture
def app(root):
    grid = Grid(10, 10)
    visualiser = Visualiser(root, grid)
    controller = Controller(grid, visualiser)
    yield grid, visualiser, controller
    controller.pause()


def placeStartAndEnd(grid, visualiser):
    grid.setStart(0, 0)
    grid.setEnd(9, 9)
    visualiser.redrawAll()


def shown(frame):
    return frame.winfo_manager() == "pack"


def status(visualiser):
    return visualiser.statusLabel.cget("text")


def fillOf(visualiser, x, y):
    return visualiser.canvas.itemcget(visualiser.rectangles[(x, y)], "fill")


def test_run_button_is_on_the_editing_screen(app):
    _, visualiser, controller = app
    assert visualiser.runButton.cget("text") == "Run"
    assert shown(visualiser.editingControls)
    assert not shown(visualiser.playbackControls)
    assert controller.currentScreen == EDITING_SCREEN


def test_run_runs_bfs_and_loads_its_steps(app):
    grid, visualiser, controller = app
    placeStartAndEnd(grid, visualiser)
    visualiser.runButton.invoke()

    assert len(visualiser.steps) > 0
    assert visualiser.path[0] is grid.startNode
    assert visualiser.path[-1] is grid.endNode
    assert len(visualiser.path) == 19
    assert visualiser.currentStep == 0
    assert visualiser.state[grid.startNode] == VISITED


def test_run_sets_screen_to_visualisation(app):
    grid, visualiser, controller = app
    placeStartAndEnd(grid, visualiser)
    visualiser.runButton.invoke()
    assert controller.currentScreen == VISUALISATION_SCREEN


def test_run_shows_playback_controls_and_hides_editing_controls(app):
    grid, visualiser, controller = app
    placeStartAndEnd(grid, visualiser)
    visualiser.runButton.invoke()
    assert shown(visualiser.playbackControls)
    assert not shown(visualiser.editingControls)


def test_playback_controls_sit_above_the_canvas(app):
    grid, visualiser, controller = app
    placeStartAndEnd(grid, visualiser)
    visualiser.runButton.invoke()
    order = visualiser.root.pack_slaves()
    assert order.index(visualiser.playbackControls) < order.index(visualiser.canvas)


def test_run_shows_step_1_on_the_grid(app):
    grid, visualiser, controller = app
    placeStartAndEnd(grid, visualiser)
    visualiser.runButton.invoke()
    assert visualiser.stepLabel.cget("text") == f"Step 1 of {len(visualiser.steps)}"
    assert fillOf(visualiser, 0, 0) == COLOURS["start"]
    assert fillOf(visualiser, 1, 0) == COLOURS["frontier"]
    assert fillOf(visualiser, 0, 1) == COLOURS["frontier"]


@pytest.mark.parametrize("place", ["nothing", "start only", "end only"])
def test_run_without_start_and_end_stays_on_editing_screen(app, place):
    grid, visualiser, controller = app
    if place == "start only":
        grid.setStart(0, 0)
    if place == "end only":
        grid.setEnd(9, 9)
    visualiser.runButton.invoke()

    assert controller.currentScreen == EDITING_SCREEN
    assert status(visualiser) == "Place the start and end before running"
    assert shown(visualiser.editingControls)
    assert not shown(visualiser.playbackControls)
    assert visualiser.state is None


def test_run_with_no_path_still_goes_to_visualisation(app):
    grid, visualiser, controller = app
    placeStartAndEnd(grid, visualiser)
    grid.setObstacle(1, 0)
    grid.setObstacle(0, 1)
    visualiser.runButton.invoke()
    assert controller.currentScreen == VISUALISATION_SCREEN
    assert visualiser.path == []
    assert visualiser.stepLabel.cget("text") == "Step 1 of 1"


def test_grid_clicks_are_blocked_after_run(app):
    grid, visualiser, controller = app
    placeStartAndEnd(grid, visualiser)
    visualiser.runButton.invoke()
    controller.handleGridClick(
        SimpleNamespace(x=5.5 * visualiser.cellWidth, y=5.5 * visualiser.cellHeight)
    )
    assert grid.nodes[5][5].cellType == "empty"
    assert status(visualiser) == EDIT_BLOCKED_MESSAGE


def test_step_buttons_move_through_the_run(app):
    grid, visualiser, controller = app
    placeStartAndEnd(grid, visualiser)
    visualiser.runButton.invoke()
    total = len(visualiser.steps)

    assert visualiser.stepBackButton.cget("state") == "disabled"
    visualiser.stepForwardButton.invoke()
    visualiser.stepForwardButton.invoke()
    assert visualiser.stepLabel.cget("text") == f"Step 3 of {total}"
    assert visualiser.stepBackButton.cget("state") == "normal"

    visualiser.stepBackButton.invoke()
    assert visualiser.stepLabel.cget("text") == f"Step 2 of {total}"


def test_step_forward_is_disabled_on_the_last_step(app):
    grid, visualiser, controller = app
    placeStartAndEnd(grid, visualiser)
    visualiser.runButton.invoke()
    while visualiser.stepForward():
        pass
    total = len(visualiser.steps)
    assert visualiser.stepLabel.cget("text") == f"Step {total} of {total}"
    assert visualiser.stepForwardButton.cget("state") == "disabled"
    assert fillOf(visualiser, 0, 1) == COLOURS["path"] or fillOf(visualiser, 1, 0) == COLOURS["path"]


# --- Play / Pause ---

def pendingTimers(root):
    return root.tk.splitlist(root.tk.call("after", "info"))


def runAndPlay(app):
    grid, visualiser, controller = app
    placeStartAndEnd(grid, visualiser)
    visualiser.runButton.invoke()
    visualiser.playButton.invoke()
    return grid, visualiser, controller


def test_play_button_is_in_the_playback_controls(app):
    _, visualiser, _ = app
    assert visualiser.playButton.master is visualiser.playbackControls
    assert visualiser.playButton.cget("text") == "Play"


def test_play_starts_one_timer_and_shows_pause(app):
    _, visualiser, controller = runAndPlay(app)
    assert controller.isPlaying()
    assert controller.afterId in pendingTimers(visualiser.root)
    assert visualiser.playButton.cget("text") == "Pause"


def test_play_twice_does_not_start_a_second_timer(app):
    _, visualiser, controller = runAndPlay(app)
    before = len(pendingTimers(visualiser.root))
    firstId = controller.afterId
    controller.play()
    assert controller.afterId == firstId
    assert len(pendingTimers(visualiser.root)) == before


def test_pause_cancels_the_timer(app):
    _, visualiser, controller = runAndPlay(app)
    timerId = controller.afterId
    visualiser.playButton.invoke()
    assert not controller.isPlaying()
    assert timerId not in pendingTimers(visualiser.root)
    assert visualiser.playButton.cget("text") == "Play"


def test_each_tick_moves_one_step_and_sets_the_next_timer(app):
    _, visualiser, controller = runAndPlay(app)
    oldId = controller.afterId
    visualiser.root.after_cancel(oldId)  # fire it by hand instead of waiting
    controller.playTick()
    assert visualiser.currentStep == 1
    assert controller.isPlaying()
    assert controller.afterId != oldId


def test_playing_stops_by_itself_on_the_last_step(app):
    _, visualiser, controller = runAndPlay(app)
    visualiser.root.after_cancel(controller.afterId)
    while controller.isPlaying():
        controller.playTick()
    last = len(visualiser.steps) - 1
    assert visualiser.currentStep == last
    assert visualiser.playButton.cget("text") == "Play"
    assert controller.afterId is None


def test_play_on_the_last_step_starts_again_from_step_1(app):
    grid, visualiser, controller = app
    placeStartAndEnd(grid, visualiser)
    visualiser.runButton.invoke()
    visualiser.showStep(len(visualiser.steps) - 1)
    visualiser.playButton.invoke()
    assert visualiser.currentStep == 0
    assert controller.isPlaying()


@pytest.mark.parametrize("button", ["stepForwardButton", "stepBackButton"])
def test_step_buttons_pause_playback(app, button):
    _, visualiser, controller = runAndPlay(app)
    visualiser.showStep(3)
    timerId = controller.afterId
    getattr(visualiser, button).invoke()
    assert not controller.isPlaying()
    assert timerId not in pendingTimers(visualiser.root)
    assert visualiser.playButton.cget("text") == "Play"


def pumpEvents(root, milliseconds):
    import time
    end = time.perf_counter() + milliseconds / 1000
    while time.perf_counter() < end:
        root.update()


def test_real_timer_moves_forward_at_the_set_speed_even_after_pressing_play_twice(app):
    grid, visualiser, controller = app
    placeStartAndEnd(grid, visualiser)
    visualiser.runButton.invoke()
    visualiser.speedScale.set(50)
    visualiser.playButton.invoke()
    controller.play()  # second press: must not double the speed

    pumpEvents(visualiser.root, 500)
    # One timer at 50 ms can manage at most 500 / 50 = 10 steps.
    # Two timers would get to about 20.
    assert 1 <= visualiser.currentStep <= 11


# --- Speed slider ---

def test_speed_slider_goes_from_50_to_2000_ms_and_starts_at_200(app):
    _, visualiser, _ = app
    scale = visualiser.speedScale
    assert scale.master is visualiser.playbackControls
    assert float(scale.cget("from")) == 50
    assert float(scale.cget("to")) == 2000
    assert visualiser.getSpeed() == 200


@pytest.mark.parametrize("value, expected", [(10, 50), (50, 50), (750, 750), (2000, 2000), (5000, 2000)])
def test_speed_slider_stays_inside_its_range(app, value, expected):
    _, visualiser, _ = app
    visualiser.speedScale.set(value)
    assert visualiser.getSpeed() == expected


def recordDelays(monkeypatch, root):
    delays = []
    realAfter = root.after

    def after(delay, callback):
        delays.append(delay)
        return realAfter(delay, callback)

    monkeypatch.setattr(root, "after", after)
    return delays


def test_play_uses_the_slider_value(app, monkeypatch):
    grid, visualiser, controller = app
    placeStartAndEnd(grid, visualiser)
    visualiser.runButton.invoke()
    delays = recordDelays(monkeypatch, visualiser.root)
    visualiser.speedScale.set(1500)
    visualiser.playButton.invoke()
    assert delays == [1500]


def test_changing_the_slider_mid_run_changes_the_next_step_straight_away(app, monkeypatch):
    grid, visualiser, controller = app
    placeStartAndEnd(grid, visualiser)
    visualiser.runButton.invoke()
    delays = recordDelays(monkeypatch, visualiser.root)
    visualiser.playButton.invoke()

    visualiser.speedScale.set(800)
    visualiser.root.after_cancel(controller.afterId)
    controller.playTick()
    visualiser.speedScale.set(60)
    visualiser.root.after_cancel(controller.afterId)
    controller.playTick()

    assert delays == [200, 800, 60]
    assert controller.isPlaying()


def test_real_timer_speeds_up_when_slider_moves_mid_run(app):
    grid, visualiser, controller = app
    placeStartAndEnd(grid, visualiser)
    visualiser.runButton.invoke()
    visualiser.speedScale.set(2000)
    visualiser.playButton.invoke()
    visualiser.speedScale.set(50)

    pumpEvents(visualiser.root, 2600)
    # The first step still waits the 2000 ms it was given, then the next
    # steps use 50 ms, so there's time for several more steps, not just one.
    assert visualiser.currentStep >= 5
