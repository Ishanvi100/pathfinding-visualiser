"""Exporting screen 3's comparison to a CSV file.

Export Metrics asks where to save with filedialog.asksaveasfilename. Cancelling
returns an empty string, and then nothing happens. The file is written with
the csv module and the header row from Section 10, opened with newline="" so
Windows doesn't add blank lines. A PermissionError or OSError (for example,
the file is open in Excel) shows a message instead of crashing.
"""
import csv

import pytest

import metrics
import visualiser as visualiserModule
from controller import EXPORT_FAILED_MESSAGE, RESULTS_SCREEN
from metrics import CSV_HEADER, Metrics
from controller import ALGORITHMS
from test_comparison import runThenStop
from test_results_screen import app, openResults, shown  # noqa: F401  (app is a fixture)

NAMES = ["BFS", "Dijkstra's", "A*"]


def readCsv(path):
    with open(path, newline="", encoding="utf-8") as file:
        return list(csv.reader(file))


def chooseFile(visualiser, filename):
    """Stand in for the save dialog: the user picks this file name."""
    visualiser.askSaveFilename = lambda: filename


def status(visualiser):
    return visualiser.statusLabel.cget("text")


# --- Writing the file (no window needed) ---

def test_header_is_the_one_from_section_10():
    assert CSV_HEADER == ["Algorithm", "Nodes visited", "Path length", "Path cost", "Time (ms)"]


def test_rows_only_for_algorithms_that_have_run_in_menu_order():
    results = {"A*": Metrics(7, 6, 5, 0.25), "BFS": Metrics(10, 4, 11, 0.1)}
    assert Metrics.csvRows(results, NAMES) == [
        ["BFS", 10, 4, 11, "0.100"],
        ["A*", 7, 6, 5, "0.250"],
    ]


def test_no_results_gives_just_the_header(tmp_path):
    path = tmp_path / "empty.csv"
    Metrics.exportCSV(path, {}, NAMES)
    assert readCsv(path) == [CSV_HEADER]


def test_file_has_the_header_then_one_row_per_run(tmp_path):
    path = tmp_path / "results.csv"
    results = {"BFS": Metrics(10, 4, 11, 0.1234), "Dijkstra's": Metrics(11, 6, 5, 0.2),
               "A*": Metrics(7, 6, 5, 12.3456)}
    Metrics.exportCSV(path, results, NAMES)
    assert readCsv(path) == [
        CSV_HEADER,
        ["BFS", "10", "4", "11", "0.123"],
        ["Dijkstra's", "11", "6", "5", "0.200"],
        ["A*", "7", "6", "5", "12.346"],
    ]


def test_no_blank_lines_between_rows(tmp_path):
    # Without newline="", Windows writes \r\r\n, which shows as a blank line.
    path = tmp_path / "results.csv"
    Metrics.exportCSV(path, {"BFS": Metrics(10, 4, 11, 0.1), "A*": Metrics(7, 6, 5, 0.2)}, NAMES)
    raw = path.read_bytes()
    assert b"\r\r\n" not in raw
    assert raw.count(b"\r\n") == 3
    assert [line for line in raw.decode("utf-8").split("\r\n") if line] == [
        "Algorithm,Nodes visited,Path length,Path cost,Time (ms)",
        "BFS,10,4,11,0.100",
        "A*,7,6,5,0.200",
    ]


def test_an_apostrophe_in_a_name_needs_no_quotes(tmp_path):
    path = tmp_path / "results.csv"
    Metrics.exportCSV(path, {"Dijkstra's": Metrics(11, 6, 5, 0.2)}, NAMES)
    assert "Dijkstra's,11,6,5,0.200" in path.read_text(encoding="utf-8")


def test_no_path_is_written_as_length_and_cost_0(tmp_path):
    path = tmp_path / "results.csv"
    Metrics.exportCSV(path, {"A*": Metrics(1, 0, 0, 0.01)}, NAMES)
    assert readCsv(path)[1] == ["A*", "1", "0", "0", "0.010"]


def test_an_existing_file_is_replaced(tmp_path):
    path = tmp_path / "results.csv"
    path.write_text("old contents\n" * 10, encoding="utf-8")
    Metrics.exportCSV(path, {"BFS": Metrics(10, 4, 11, 0.1)}, NAMES)
    assert readCsv(path) == [CSV_HEADER, ["BFS", "10", "4", "11", "0.100"]]


# --- The save dialog ---

def test_the_dialog_is_asked_for_a_csv_file(app, monkeypatch):
    _, visualiser, _ = app
    calls = []

    def fakeDialog(**options):
        calls.append(options)
        return ""

    monkeypatch.setattr(visualiserModule.filedialog, "asksaveasfilename", fakeDialog)
    assert visualiser.askSaveFilename() == ""
    assert calls[0]["defaultextension"] == ".csv"
    assert calls[0]["parent"] is visualiser.root


# --- The Export Metrics button on screen 3 ---

def test_export_button_is_labelled_export_metrics(app):
    _, visualiser, _ = app
    assert visualiser.exportButton.cget("text") == "Export Metrics"


def test_export_is_done_by_the_metrics_class():
    # The notes under Figure 5 put exportCSV() in the Metrics class.
    assert callable(Metrics.exportCSV)


def test_export_button_is_at_the_top_of_the_button_panel_under_the_table(app):
    _, visualiser, controller = app
    # Figure 3: the right-hand column has the comparison table, then the button
    # panel with Export Metrics, Try Another Grid and Back to Editor stacked in that order.
    assert not shown(visualiser.exportButton)
    openResults(controller, "A*")
    assert shown(visualiser.exportButton)
    assert visualiser.resultsSide.pack_slaves() == [visualiser.comparisonPanel, visualiser.resultsButtons]
    assert visualiser.resultsButtons.pack_slaves() == [
        visualiser.exportButton, visualiser.tryAnotherGridButton, visualiser.backToEditorButton]


def test_export_writes_every_algorithm_run_on_this_grid(app, tmp_path):
    _, visualiser, controller = app
    runThenStop(controller, "BFS")
    openResults(controller, "A*")
    path = tmp_path / "comparison.csv"
    chooseFile(visualiser, str(path))
    visualiser.exportButton.invoke()
    rows = readCsv(path)
    assert rows[0] == CSV_HEADER
    assert [row[:4] for row in rows[1:]] == [["BFS", "10", "4", "11"], ["A*", "7", "6", "5"]]
    # The file matches the table on screen, apart from the dashed row not run.
    shown_rows = [list(row) for row in visualiser.comparisonRows() if row[1] != "–"]
    assert rows[1:] == shown_rows
    assert status(visualiser) == "Results saved to comparison.csv"
    assert controller.currentScreen == RESULTS_SCREEN


def test_cancelling_does_nothing(app, tmp_path):
    _, visualiser, controller = app
    openResults(controller, "A*")
    before = status(visualiser)
    chooseFile(visualiser, "")
    visualiser.exportButton.invoke()
    assert list(tmp_path.iterdir()) == []
    assert status(visualiser) == before
    assert controller.currentScreen == RESULTS_SCREEN
    assert list(controller.comparisonResults) == ["A*"]


def test_permission_error_shows_a_message_instead_of_crashing(app, tmp_path, monkeypatch):
    # What happens when the file is open in Excel.
    _, visualiser, controller = app
    openResults(controller, "A*")

    def lockedFile(*args, **kwargs):
        raise PermissionError(13, "Permission denied")

    monkeypatch.setattr(metrics, "open", lockedFile, raising=False)
    chooseFile(visualiser, str(tmp_path / "open_in_excel.csv"))
    visualiser.exportButton.invoke()
    assert status(visualiser) == EXPORT_FAILED_MESSAGE
    assert controller.currentScreen == RESULTS_SCREEN
    assert list(controller.comparisonResults) == ["A*"]


def test_a_folder_that_does_not_exist_shows_the_message(app, tmp_path):
    # A real OSError (FileNotFoundError), not a stand-in.
    _, visualiser, controller = app
    openResults(controller, "A*")
    chooseFile(visualiser, str(tmp_path / "no such folder" / "results.csv"))
    visualiser.exportButton.invoke()
    assert status(visualiser) == EXPORT_FAILED_MESSAGE


def test_choosing_a_folder_instead_of_a_file_shows_the_message(app, tmp_path):
    # Opening a folder for writing is refused by Windows with a real PermissionError.
    _, visualiser, controller = app
    openResults(controller, "A*")
    chooseFile(visualiser, str(tmp_path))
    visualiser.exportButton.invoke()
    assert status(visualiser) == EXPORT_FAILED_MESSAGE


def test_export_works_again_after_a_failure(app, tmp_path):
    _, visualiser, controller = app
    openResults(controller, "A*")
    chooseFile(visualiser, str(tmp_path / "missing" / "a.csv"))
    visualiser.exportButton.invoke()
    path = tmp_path / "b.csv"
    chooseFile(visualiser, str(path))
    visualiser.exportButton.invoke()
    assert readCsv(path)[1][:4] == ["A*", "7", "6", "5"]
    assert status(visualiser) == "Results saved to b.csv"


def test_export_keeps_the_results_for_back_to_editor(app, tmp_path):
    _, visualiser, controller = app
    openResults(controller, "A*")
    chooseFile(visualiser, str(tmp_path / "r.csv"))
    visualiser.exportButton.invoke()
    visualiser.backToEditorButton.invoke()
    assert list(controller.comparisonResults) == ["A*"]


def test_t18_export_after_running_all_three(app, tmp_path):
    """T18: after T17 (all three algorithms run on one grid and compared), click
    Export Metrics and save the file. The file has the header row and one row per
    algorithm, and its values match the table on screen."""
    _, visualiser, controller = app
    runThenStop(controller, "BFS")
    runThenStop(controller, "Dijkstra's")
    openResults(controller, "A*")
    path = tmp_path / "t18.csv"
    chooseFile(visualiser, str(path))
    visualiser.exportButton.invoke()
    rows = readCsv(path)
    assert rows[0] == CSV_HEADER
    assert [row[0] for row in rows[1:]] == list(ALGORITHMS)
    assert rows[1:] == [list(row) for row in visualiser.comparisonRows()]
    assert [row[1:4] for row in rows[1:]] == [["10", "4", "11"], ["11", "6", "5"], ["7", "6", "5"]]
