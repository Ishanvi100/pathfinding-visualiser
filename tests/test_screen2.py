from types import SimpleNamespace

import pytest

from controller import (
    EDIT_BLOCKED_MESSAGE, EDITING_SCREEN, FINISHED, FINISHED_NO_PATH, PAUSED, PLACE_BOTH_PROMPT,
    PLACE_END_PROMPT, PLACE_START_PROMPT, READY_PROMPT, READY_TO_PLAY, RUNNING,
    VISUALISATION_SCREEN, Controller,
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


def clickIn(app, mode, x, y):
    """Click the middle of cell (x, y) in this mode, then go back to Wall."""
    _, visualiser, controller = app
    controller.setMode(mode)
    controller.handleGridClick(SimpleNamespace(
        x=(x + 0.5) * visualiser.cellWidth, y=(y + 0.5) * visualiser.cellHeight))
    controller.setMode("wall")


def placeStartAndEnd(app, start=(0, 0), end=(9, 9)):
    """Place the start and end by clicking, as the user does, so Run is enabled."""
    clickIn(app, "start", *start)
    clickIn(app, "end", *end)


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
    placeStartAndEnd(app)
    visualiser.runButton.invoke()

    assert len(visualiser.steps) > 0
    assert visualiser.finalPath[0] is grid.startNode
    assert visualiser.finalPath[-1] is grid.endNode
    assert len(visualiser.finalPath) == 19
    assert visualiser.currentStep == 0
    assert visualiser.state[grid.startNode] == VISITED


def test_run_sets_screen_to_visualisation(app):
    grid, visualiser, controller = app
    placeStartAndEnd(app)
    visualiser.runButton.invoke()
    assert controller.currentScreen == VISUALISATION_SCREEN


def test_run_shows_playback_controls_and_hides_editing_controls(app):
    grid, visualiser, controller = app
    placeStartAndEnd(app)
    visualiser.runButton.invoke()
    assert shown(visualiser.playbackControls)
    assert not shown(visualiser.editingControls)


def test_playback_controls_sit_above_the_canvas(app):
    grid, visualiser, controller = app
    placeStartAndEnd(app)
    visualiser.runButton.invoke()
    order = visualiser.root.pack_slaves()
    assert order.index(visualiser.playbackControls) < order.index(visualiser.canvas)


def test_run_shows_step_1_on_the_grid(app):
    grid, visualiser, controller = app
    placeStartAndEnd(app)
    visualiser.runButton.invoke()
    assert visualiser.stepLabel.cget("text") == f"Step 1 of {len(visualiser.steps)}"
    assert fillOf(visualiser, 0, 0) == COLOURS["start"]
    assert fillOf(visualiser, 1, 0) == COLOURS["frontier"]
    assert fillOf(visualiser, 0, 1) == COLOURS["frontier"]


@pytest.mark.parametrize("place, prompt", [
    ("nothing", PLACE_BOTH_PROMPT),
    ("start only", PLACE_END_PROMPT),
    ("end only", PLACE_START_PROMPT),
])
def test_run_without_start_and_end_is_greyed_out_and_stays_on_editing_screen(app, place, prompt):
    grid, visualiser, controller = app
    if place == "start only":
        clickIn(app, "start", 0, 0)
    if place == "end only":
        clickIn(app, "end", 9, 9)
    assert visualiser.runButton.cget("state") == "disabled"
    visualiser.runButton.invoke()  # a disabled button does nothing

    assert controller.currentScreen == EDITING_SCREEN
    assert status(visualiser) == prompt
    assert shown(visualiser.editingControls)
    assert not shown(visualiser.playbackControls)
    assert visualiser.state is None


@pytest.mark.parametrize("place", ["nothing", "start only", "end only"])
def test_run_still_refuses_without_start_and_end_if_called_directly(app, place):
    # The safety net behind the greyed-out button: runAlgorithm itself still
    # refuses, so a missing start or end can never crash the program.
    grid, visualiser, controller = app
    if place == "start only":
        grid.setStart(0, 0)
    if place == "end only":
        grid.setEnd(9, 9)
    controller.runAlgorithm()
    assert controller.currentScreen == EDITING_SCREEN
    assert status(visualiser) == "Place the start and end before running"
    assert visualiser.state is None


def test_run_with_no_path_still_goes_to_visualisation(app):
    grid, visualiser, controller = app
    placeStartAndEnd(app)
    grid.setObstacle(1, 0)
    grid.setObstacle(0, 1)
    visualiser.runButton.invoke()
    assert controller.currentScreen == VISUALISATION_SCREEN
    assert visualiser.finalPath == []
    assert visualiser.stepLabel.cget("text") == "Step 1 of 1"


def test_grid_clicks_are_blocked_after_run(app):
    grid, visualiser, controller = app
    placeStartAndEnd(app)
    visualiser.runButton.invoke()
    controller.handleGridClick(
        SimpleNamespace(x=5.5 * visualiser.cellWidth, y=5.5 * visualiser.cellHeight)
    )
    assert grid.nodes[5][5].cellType == "empty"
    assert status(visualiser) == EDIT_BLOCKED_MESSAGE


def test_step_buttons_move_through_the_run(app):
    grid, visualiser, controller = app
    placeStartAndEnd(app)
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
    placeStartAndEnd(app)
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
    placeStartAndEnd(app)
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
    placeStartAndEnd(app)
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
    placeStartAndEnd(app)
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
    placeStartAndEnd(app)
    visualiser.runButton.invoke()
    delays = recordDelays(monkeypatch, visualiser.root)
    visualiser.speedScale.set(1500)
    visualiser.playButton.invoke()
    assert delays == [1500]


def test_changing_the_slider_mid_run_changes_the_next_step_straight_away(app, monkeypatch):
    grid, visualiser, controller = app
    placeStartAndEnd(app)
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
    placeStartAndEnd(app)
    visualiser.runButton.invoke()
    visualiser.speedScale.set(2000)
    visualiser.playButton.invoke()
    visualiser.speedScale.set(50)

    pumpEvents(visualiser.root, 2600)
    # The first step still waits the 2000 ms it was given, then the next
    # steps use 50 ms, so there's time for several more steps, not just one.
    assert visualiser.currentStep >= 5


# --- Stop ---

def clickCell(controller, x, y):
    visualiser = controller.visualiser
    controller.handleGridClick(
        SimpleNamespace(x=(x + 0.5) * visualiser.cellWidth, y=(y + 0.5) * visualiser.cellHeight)
    )


def runThenStop(app, playing=False):
    grid, visualiser, controller = app
    placeStartAndEnd(app)
    visualiser.runButton.invoke()
    if playing:
        visualiser.playButton.invoke()
    visualiser.stopButton.invoke()
    return grid, visualiser, controller


def test_stop_button_is_in_the_playback_controls(app):
    _, visualiser, _ = app
    assert visualiser.stopButton.master is visualiser.playbackControls
    assert visualiser.stopButton.cget("text") == "Stop"


def test_stop_cancels_the_timer(app):
    grid, visualiser, controller = app
    placeStartAndEnd(app)
    visualiser.runButton.invoke()
    visualiser.playButton.invoke()
    timerId = controller.afterId
    visualiser.stopButton.invoke()
    assert not controller.isPlaying()
    assert timerId not in pendingTimers(visualiser.root)
    assert visualiser.playButton.cget("text") == "Play"


def test_stop_throws_away_the_steps(app):
    _, visualiser, _ = runThenStop(app)
    assert visualiser.steps == []
    assert visualiser.finalPath == []
    assert visualiser.currentStep is None
    assert visualiser.state is None


def test_stop_goes_back_to_the_editor(app):
    _, visualiser, controller = runThenStop(app, playing=True)
    assert controller.currentScreen == EDITING_SCREEN
    assert shown(visualiser.editingControls)
    assert not shown(visualiser.playbackControls)
    order = visualiser.root.pack_slaves()
    assert order.index(visualiser.editingControls) < order.index(visualiser.canvas)
    assert status(visualiser) == READY_PROMPT


def test_stop_puts_back_the_editing_colours_and_keeps_the_grid(app):
    grid, visualiser, controller = app
    placeStartAndEnd(app)
    grid.setObstacle(4, 4)
    grid.setWeight(3, 3)
    visualiser.redrawAll()
    visualiser.runButton.invoke()
    visualiser.showStep(len(visualiser.steps) - 1)
    visualiser.stopButton.invoke()

    assert fillOf(visualiser, 0, 0) == COLOURS["start"]
    assert fillOf(visualiser, 9, 9) == COLOURS["end"]
    assert fillOf(visualiser, 4, 4) == COLOURS["wall"]
    assert fillOf(visualiser, 3, 3) == COLOURS["weighted"]
    assert visualiser.labels.get((3, 3)) is not None
    assert fillOf(visualiser, 1, 0) == COLOURS["empty"]
    assert fillOf(visualiser, 5, 5) == COLOURS["empty"]


def test_rule1_blocks_clicks_while_visualising_and_allows_them_after_stop(app):
    grid, visualiser, controller = app
    placeStartAndEnd(app)
    visualiser.runButton.invoke()

    clickCell(controller, 5, 5)
    assert grid.nodes[5][5].cellType == "empty"
    assert status(visualiser) == EDIT_BLOCKED_MESSAGE

    visualiser.stopButton.invoke()
    clickCell(controller, 5, 5)
    assert grid.nodes[5][5].cellType == "wall"
    assert fillOf(visualiser, 5, 5) == COLOURS["wall"]
    assert status(visualiser) == READY_PROMPT


def test_timer_does_not_fire_after_stop(app):
    grid, visualiser, controller = app
    placeStartAndEnd(app)
    visualiser.runButton.invoke()
    visualiser.speedScale.set(50)
    visualiser.playButton.invoke()
    visualiser.stopButton.invoke()
    pumpEvents(visualiser.root, 200)  # would crash or recolour if a timer was left behind
    assert visualiser.currentStep is None
    assert fillOf(visualiser, 1, 0) == COLOURS["empty"]


def test_run_again_after_stop_uses_the_edited_grid(app):
    grid, visualiser, controller = runThenStop(app)
    clickCell(controller, 1, 0)  # wall next to the start
    visualiser.runButton.invoke()
    assert controller.currentScreen == VISUALISATION_SCREEN
    assert visualiser.currentStep == 0
    assert grid.nodes[1][0] not in visualiser.steps[0].newFrontier
    assert visualiser.stepLabel.cget("text") == f"Step 1 of {len(visualiser.steps)}"


def test_step_label_keeps_the_same_width_so_stop_does_not_move(app):
    grid, visualiser, controller = app
    placeStartAndEnd(app)
    visualiser.runButton.invoke()
    label = visualiser.stepLabel
    widths = []
    for text in ["Step 1 of 9", "Step 150 of 375", "Step 10000 of 10000"]:
        label.config(text=text)
        widths.append(label.winfo_reqwidth())
    assert widths[0] == widths[1] == widths[2]


# --- Live metrics panel ---

def metrics(visualiser):
    return [
        visualiser.algorithmLabel.cget("text"),
        visualiser.visitedLabel.cget("text"),
        visualiser.frontierLabel.cget("text"),
        visualiser.stepLabel.cget("text"),
    ]


def expectedMetrics(visualiser, i):
    total = len(visualiser.steps)
    return [
        "Algorithm: BFS",
        f"Nodes visited: {i + 1}",
        f"Frontier size: {visualiser.steps[i].queueSize}",
        f"Step {i + 1} of {total}",
    ]


def runOnly(app):
    grid, visualiser, controller = app
    placeStartAndEnd(app)
    visualiser.runButton.invoke()
    return grid, visualiser, controller


def test_bfs_is_called_bfs():
    from algorithms import BFS
    assert BFS.name == "BFS"


def test_metrics_panel_appears_under_the_buttons_on_run_and_goes_on_stop(app):
    _, visualiser, _ = app
    assert not shown(visualiser.metricsPanel)
    runOnly(app)
    order = visualiser.root.pack_slaves()
    assert shown(visualiser.metricsPanel)
    assert (order.index(visualiser.playbackControls)
            < order.index(visualiser.metricsPanel)
            < order.index(visualiser.canvas))
    assert visualiser.stepLabel.master is visualiser.metricsPanel
    visualiser.stopButton.invoke()
    assert not shown(visualiser.metricsPanel)


def test_metrics_after_run_show_step_1(app):
    _, visualiser, _ = runOnly(app)
    # The start (0,0) is in a corner, so step 1 adds 2 nodes to the queue.
    assert metrics(visualiser) == [
        "Algorithm: BFS", "Nodes visited: 1", "Frontier size: 2",
        f"Step 1 of {len(visualiser.steps)}",
    ]


def test_metrics_follow_step_forward_and_step_back(app):
    _, visualiser, _ = runOnly(app)
    for _ in range(3):
        visualiser.stepForwardButton.invoke()
    assert metrics(visualiser) == expectedMetrics(visualiser, 3)
    visualiser.stepBackButton.invoke()
    assert metrics(visualiser) == expectedMetrics(visualiser, 2)


def test_metrics_follow_each_play_tick(app):
    _, visualiser, controller = runOnly(app)
    visualiser.playButton.invoke()
    visualiser.root.after_cancel(controller.afterId)
    controller.playTick()
    controller.playTick()
    assert metrics(visualiser) == expectedMetrics(visualiser, 2)


def test_metrics_are_right_at_every_step(app):
    _, visualiser, _ = runOnly(app)
    for i in range(len(visualiser.steps)):
        visualiser.showStep(i)
        assert metrics(visualiser) == expectedMetrics(visualiser, i)


def test_metrics_labels_keep_their_width_as_numbers_grow(app):
    _, visualiser, _ = runOnly(app)
    for label, short, long in [
        (visualiser.visitedLabel, "Nodes visited: 1", "Nodes visited: 10000"),
        (visualiser.frontierLabel, "Frontier size: 0", "Frontier size: 10000"),
        (visualiser.stepLabel, "Step 1 of 9", "Step 10000 of 10000"),
    ]:
        label.config(text=short)
        before = label.winfo_reqwidth()
        label.config(text=long)
        assert label.winfo_reqwidth() == before


# --- Status line ---

def test_status_after_run_says_to_press_play(app):
    _, visualiser, _ = runOnly(app)
    assert status(visualiser) == READY_TO_PLAY


def test_status_is_running_while_playing(app):
    _, visualiser, controller = runOnly(app)
    visualiser.playButton.invoke()
    assert status(visualiser) == RUNNING
    visualiser.root.after_cancel(controller.afterId)
    controller.playTick()
    assert status(visualiser) == RUNNING


def test_status_is_paused_after_pause(app):
    _, visualiser, _ = runOnly(app)
    visualiser.playButton.invoke()
    visualiser.playButton.invoke()
    assert status(visualiser) == PAUSED


@pytest.mark.parametrize("button", ["stepForwardButton", "stepBackButton"])
def test_status_is_paused_after_a_step_button_even_while_playing(app, button):
    _, visualiser, _ = runOnly(app)
    visualiser.showStep(3)
    visualiser.playButton.invoke()
    getattr(visualiser, button).invoke()
    assert status(visualiser) == PAUSED


def test_status_is_finished_and_playback_stops_when_play_reaches_the_end(app):
    _, visualiser, controller = runOnly(app)
    visualiser.playButton.invoke()
    visualiser.root.after_cancel(controller.afterId)
    while controller.isPlaying():
        controller.playTick()
    assert visualiser.isLastStep()
    assert status(visualiser) == FINISHED
    assert controller.afterId is None
    assert visualiser.playButton.cget("text") == "Play"


def test_status_is_finished_when_stepping_onto_the_last_step(app):
    _, visualiser, _ = runOnly(app)
    visualiser.showStep(len(visualiser.steps) - 2)
    visualiser.stepForwardButton.invoke()
    assert status(visualiser) == FINISHED
    visualiser.stepBackButton.invoke()
    assert status(visualiser) == PAUSED


def test_play_again_after_finished_says_running(app):
    _, visualiser, _ = runOnly(app)
    visualiser.showStep(len(visualiser.steps) - 1)
    visualiser.playButton.invoke()
    assert visualiser.currentStep == 0
    assert status(visualiser) == RUNNING


def test_status_is_back_to_the_prompt_after_stop(app):
    _, visualiser, _ = runOnly(app)
    visualiser.playButton.invoke()
    visualiser.stopButton.invoke()
    # The start and end are still there, so the prompt says it is ready.
    assert status(visualiser) == READY_PROMPT


def test_T9_walled_in_start_says_no_path_found(app):
    grid, visualiser, controller = app
    placeStartAndEnd(app, start=(5, 5))
    for x, y in [(5, 4), (6, 5), (5, 6), (4, 5)]:
        grid.setObstacle(x, y)
    visualiser.runButton.invoke()
    # Only one step (the start), so the replay is already on its last step.
    assert metrics(visualiser) == [
        "Algorithm: BFS", "Nodes visited: 1", "Frontier size: 0", "Step 1 of 1",
    ]
    assert status(visualiser) == FINISHED_NO_PATH
    visualiser.playButton.invoke()
    assert not controller.isPlaying()
    assert visualiser.playButton.cget("text") == "Play"
    assert status(visualiser) == FINISHED_NO_PATH


def test_walled_off_end_says_no_path_found_only_at_the_last_step(app):
    grid, visualiser, controller = app
    placeStartAndEnd(app)
    grid.setObstacle(8, 9)
    grid.setObstacle(9, 8)
    visualiser.runButton.invoke()
    assert status(visualiser) == READY_TO_PLAY
    visualiser.showStep(len(visualiser.steps) - 2)
    visualiser.stepForwardButton.invoke()
    assert status(visualiser) == FINISHED_NO_PATH


def test_T16_rule1_message_stays_visible_while_playing(app):
    grid, visualiser, controller = app
    placeStartAndEnd(app)
    visualiser.runButton.invoke()
    visualiser.playButton.invoke()
    clickCell(controller, 5, 5)
    assert status(visualiser) == EDIT_BLOCKED_MESSAGE
    visualiser.root.after_cancel(controller.afterId)
    for _ in range(3):
        controller.playTick()
    assert controller.isPlaying()
    assert status(visualiser) == EDIT_BLOCKED_MESSAGE
    assert grid.nodes[5][5].cellType == "empty"


def test_status_still_says_finished_when_play_reaches_the_end_after_a_blocked_click(app):
    grid, visualiser, controller = app
    placeStartAndEnd(app)
    visualiser.runButton.invoke()
    visualiser.playButton.invoke()
    clickCell(controller, 5, 5)
    visualiser.root.after_cancel(controller.afterId)
    while controller.isPlaying():
        controller.playTick()
    assert status(visualiser) == FINISHED
