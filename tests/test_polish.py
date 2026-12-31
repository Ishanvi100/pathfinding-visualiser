"""Iteration 5 part 7 (polish): Run is greyed out until the start and end are
placed, the status bar says the right thing at every stage, and the names in
the code match the data dictionary."""
import ast
import glob
import os
from types import SimpleNamespace

import pytest

from algorithms import AStar, BFS, Dijkstra, PriorityQueue
from controller import (
    EDIT_BLOCKED_MESSAGE, FINISHED, FINISHED_NO_PATH, MAZE_READY_MESSAGE, PAUSED,
    PLACE_BOTH_PROMPT, PLACE_END_PROMPT, PLACE_START_PROMPT, READY_PROMPT, READY_TO_PLAY,
    RESULTS_EDIT_BLOCKED_MESSAGE, RESULTS_PROMPT, RUNNING, SIZE_NOT_A_NUMBER_MESSAGE,
    EDITING_SCREEN, VISUALISATION_SCREEN, Controller,
)
from grid import Grid
from maze import MazeGenerator
from visualiser import Visualiser

PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CODE_FILES = sorted(glob.glob(os.path.join(PROJECT, "*.py")))


@pytest.fixture
def app(root):
    grid = Grid(10, 10)
    visualiser = Visualiser(root, grid)
    controller = Controller(grid, visualiser)
    yield grid, visualiser, controller
    controller.pause()


def clickIn(app, mode, x, y):
    """Click the middle of cell (x, y) in this mode."""
    _, visualiser, controller = app
    controller.setMode(mode)
    controller.handleGridClick(SimpleNamespace(
        x=(x + 0.5) * visualiser.cellWidth, y=(y + 0.5) * visualiser.cellHeight))


def placeBoth(app):
    clickIn(app, "start", 0, 0)
    clickIn(app, "end", 9, 9)
    clickIn(app, "wall", 5, 5)  # back in Wall mode, with one wall placed


def runState(app):
    return str(app[1].runButton.cget("state"))


def status(app):
    return app[1].statusLabel.cget("text")


def resize(app, width, height):
    _, visualiser, controller = app
    visualiser.widthEntry.delete(0, "end")
    visualiser.widthEntry.insert(0, str(width))
    visualiser.heightEntry.delete(0, "end")
    visualiser.heightEntry.insert(0, str(height))
    visualiser.resizeButton.invoke()


def toLastStep(app):
    _, visualiser, controller = app
    while visualiser.stepForward():
        pass
    controller.updateStatus()


# --- Run is greyed out until the start and end are placed ---

def test_run_is_greyed_out_when_the_program_opens(app):
    assert runState(app) == "disabled"


def test_run_stays_greyed_out_with_only_the_start(app):
    clickIn(app, "start", 0, 0)
    assert runState(app) == "disabled"


def test_run_stays_greyed_out_with_only_the_end(app):
    clickIn(app, "end", 9, 9)
    assert runState(app) == "disabled"


def test_run_is_enabled_once_both_are_placed_in_either_order(app):
    clickIn(app, "end", 9, 9)
    clickIn(app, "start", 0, 0)
    assert runState(app) == "normal"


def test_enabled_run_runs(app):
    placeBoth(app)
    app[1].runButton.invoke()
    assert app[2].currentScreen == VISUALISATION_SCREEN


def test_greyed_out_run_does_nothing(app):
    clickIn(app, "start", 0, 0)
    app[1].runButton.invoke()
    assert app[2].currentScreen == EDITING_SCREEN
    assert app[1].steps == []


def test_moving_the_start_keeps_run_enabled(app):
    placeBoth(app)
    clickIn(app, "start", 3, 3)
    assert runState(app) == "normal"


@pytest.mark.parametrize("mode", ["wall", "weight"])
def test_walls_and_weights_do_not_change_run(app, mode):
    clickIn(app, mode, 4, 4)
    assert runState(app) == "disabled"
    placeBoth(app)
    clickIn(app, mode, 4, 4)
    assert runState(app) == "normal"


def test_clicks_on_the_start_or_end_keep_run_enabled(app):
    placeBoth(app)
    clickIn(app, "wall", 0, 0)   # rule 3: ignored
    clickIn(app, "start", 9, 9)  # rule 3: the start can't go on the end
    assert runState(app) == "normal"


def test_clear_grid_greys_run_out_again(app):
    placeBoth(app)
    app[1].clearButton.invoke()
    assert runState(app) == "disabled"


def test_resize_greys_run_out_again(app):
    placeBoth(app)
    resize(app, 15, 12)
    assert runState(app) == "disabled"


@pytest.mark.parametrize("width, height", [(4, 10), ("x", 10)])
def test_a_rejected_resize_keeps_run_as_it_was(app, width, height):
    placeBoth(app)
    resize(app, width, height)
    assert runState(app) == "normal"


def test_random_maze_enables_run(app):
    app[2].mazeGenerator = MazeGenerator()
    app[1].mazeButton.invoke()
    assert runState(app) == "normal"


def test_back_to_editor_keeps_run_enabled(app):
    grid, visualiser, controller = app
    placeBoth(app)
    visualiser.runButton.invoke()
    toLastStep(app)
    visualiser.viewResultsButton.invoke()
    visualiser.backToEditorButton.invoke()
    assert runState(app) == "normal"


def test_try_another_grid_greys_run_out(app):
    grid, visualiser, controller = app
    placeBoth(app)
    visualiser.runButton.invoke()
    toLastStep(app)
    visualiser.viewResultsButton.invoke()
    visualiser.tryAnotherGridButton.invoke()
    assert runState(app) == "disabled"


def test_stop_keeps_run_enabled(app):
    placeBoth(app)
    app[1].runButton.invoke()
    app[1].stopButton.invoke()
    assert runState(app) == "normal"


def test_a_drag_does_not_change_run(app):
    grid, visualiser, controller = app
    clickIn(app, "wall", 2, 2)
    controller.handleGridDrag(SimpleNamespace(x=6.5 * visualiser.cellWidth, y=2.5 * visualiser.cellHeight))
    controller.endDrag()
    assert runState(app) == "disabled"


# --- The status bar at every stage ---

def test_prompt_when_the_program_opens(app):
    assert status(app) == PLACE_BOTH_PROMPT


def test_prompt_with_only_the_start(app):
    clickIn(app, "start", 0, 0)
    assert status(app) == PLACE_END_PROMPT


def test_prompt_with_only_the_end(app):
    clickIn(app, "end", 9, 9)
    assert status(app) == PLACE_START_PROMPT


def test_prompt_when_both_are_placed(app):
    placeBoth(app)
    assert status(app) == READY_PROMPT


def test_prompt_after_clear_grid(app):
    placeBoth(app)
    app[1].clearButton.invoke()
    assert status(app) == PLACE_BOTH_PROMPT


def test_prompt_after_resize(app):
    placeBoth(app)
    resize(app, 15, 12)
    assert status(app) == PLACE_BOTH_PROMPT


def test_rejected_resize_says_why(app):
    resize(app, "x", 10)
    assert status(app) == SIZE_NOT_A_NUMBER_MESSAGE
    resize(app, 4, 10)
    assert status(app) == "Width must be between 5 and 100"


def test_prompt_after_random_maze(app):
    app[2].mazeGenerator = MazeGenerator()
    app[1].mazeButton.invoke()
    assert status(app) == MAZE_READY_MESSAGE


def test_after_run_the_prompt_says_to_press_play(app):
    placeBoth(app)
    app[1].runButton.invoke()
    assert status(app) == READY_TO_PLAY


def test_playing_pausing_and_finishing(app):
    grid, visualiser, controller = app
    placeBoth(app)
    visualiser.runButton.invoke()
    visualiser.playButton.invoke()
    assert status(app) == RUNNING
    visualiser.playButton.invoke()
    assert status(app) == PAUSED
    visualiser.stepForwardButton.invoke()
    assert status(app) == PAUSED
    toLastStep(app)
    assert status(app) == FINISHED


def test_finished_with_no_path(app):
    grid, visualiser, controller = app
    placeBoth(app)
    clickIn(app, "wall", 8, 9)
    clickIn(app, "wall", 9, 8)
    visualiser.runButton.invoke()
    toLastStep(app)
    assert status(app) == FINISHED_NO_PATH


def test_a_one_step_run_says_finished_straight_away(app):
    grid, visualiser, controller = app
    placeBoth(app)
    clickIn(app, "wall", 1, 0)
    clickIn(app, "wall", 0, 1)
    visualiser.runButton.invoke()
    assert status(app) == FINISHED_NO_PATH


def test_finished_messages_point_to_view_results(app):
    assert "View Results" in FINISHED
    assert "View Results" in FINISHED_NO_PATH


def test_screen_3_prompt(app):
    grid, visualiser, controller = app
    placeBoth(app)
    visualiser.runButton.invoke()
    toLastStep(app)
    visualiser.viewResultsButton.invoke()
    assert status(app) == RESULTS_PROMPT
    # Both screen 3 buttons it names exist.
    assert visualiser.exportButton.cget("text") in RESULTS_PROMPT
    assert visualiser.backToEditorButton.cget("text") in RESULTS_PROMPT


def test_blocked_clicks_name_the_right_button(app):
    grid, visualiser, controller = app
    placeBoth(app)
    visualiser.runButton.invoke()
    clickIn(app, "wall", 4, 4)
    assert status(app) == EDIT_BLOCKED_MESSAGE
    toLastStep(app)
    visualiser.viewResultsButton.invoke()
    clickIn(app, "wall", 4, 4)
    assert status(app) == RESULTS_EDIT_BLOCKED_MESSAGE


def test_prompt_after_back_to_editor_says_ready(app):
    grid, visualiser, controller = app
    placeBoth(app)
    visualiser.runButton.invoke()
    toLastStep(app)
    visualiser.viewResultsButton.invoke()
    visualiser.backToEditorButton.invoke()
    assert status(app) == READY_PROMPT


def test_prompt_after_try_another_grid_starts_again(app):
    grid, visualiser, controller = app
    placeBoth(app)
    visualiser.runButton.invoke()
    toLastStep(app)
    visualiser.viewResultsButton.invoke()
    visualiser.tryAnotherGridButton.invoke()
    assert status(app) == PLACE_BOTH_PROMPT


def test_prompts_name_buttons_that_exist(app):
    _, visualiser, _ = app
    buttons = [button.cget("text") for button in visualiser.modeButtons.values()]
    assert "Set Start" in buttons and "Set End" in buttons
    assert "Set Start" in PLACE_BOTH_PROMPT and "Set End" in PLACE_BOTH_PROMPT
    assert "Set Start" in PLACE_START_PROMPT
    assert "Set End" in PLACE_END_PROMPT


# --- Names match the data dictionary ---

def test_priority_queue_has_an_insertion_counter():
    queue = PriorityQueue()
    assert queue.insertionCounter == 0
    grid = Grid(5, 5)
    queue.push(grid.getNode(0, 0), 3)
    queue.push(grid.getNode(1, 0), 3)
    assert queue.insertionCounter == 2
    # Each entry is (priority, insertionOrder, node).
    assert sorted(entry[1] for entry in queue.heap) == [0, 1]


@pytest.mark.parametrize("algorithm", [Dijkstra, AStar])
def test_dijkstra_and_a_star_keep_g_in_cost_array(algorithm):
    grid = Grid(5, 5)
    grid.setStart(0, 0)
    grid.setEnd(4, 4)
    search = algorithm()
    search.run(grid)
    assert search.costArray[grid.startNode] == 0
    assert search.costArray[grid.endNode] == 8
    assert not hasattr(search, "cost")


@pytest.mark.parametrize("algorithm", [BFS, Dijkstra, AStar])
def test_every_algorithm_keeps_its_path_in_final_path(algorithm):
    grid = Grid(5, 5)
    grid.setStart(0, 0)
    grid.setEnd(4, 4)
    search = algorithm()
    steps, finalPath = search.run(grid)
    assert search.finalPath is finalPath and len(finalPath) == 9
    assert search.steps is steps
    assert grid.startNode in search.parent and search.parent[grid.startNode] is None


def test_visualiser_keeps_the_path_in_final_path(app):
    placeBoth(app)
    app[1].runButton.invoke()
    assert len(app[1].finalPath) == 19
    assert not hasattr(app[1], "path")


def test_dijkstra_has_expanded_and_heuristic_map_before_any_run():
    search = Dijkstra()
    assert search.expanded == set()
    assert search.heuristicMap == {}
    assert search.costArray == {}


# --- Tidy code ---

def parsed(path):
    with open(path, encoding="utf-8") as file:
        return ast.parse(file.read())


@pytest.mark.parametrize("path", CODE_FILES, ids=os.path.basename)
def test_no_debug_prints(path):
    calls = [node for node in ast.walk(parsed(path))
             if isinstance(node, ast.Call) and getattr(node.func, "id", None) == "print"]
    assert calls == []


@pytest.mark.parametrize("path", CODE_FILES, ids=os.path.basename)
def test_every_module_class_and_function_has_a_docstring(path):
    tree = parsed(path)
    assert ast.get_docstring(tree)
    missing = [node.name for node in ast.walk(tree)
               if isinstance(node, (ast.ClassDef, ast.FunctionDef))
               and node.name != "__init__"  # the class docstring covers these
               and not ast.get_docstring(node)]
    assert missing == []
