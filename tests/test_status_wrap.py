"""The status bar wraps long messages onto more lines instead of making the
window wider.

Before this, a message longer than the window (such as "Could not save the
file...") made the label ask for more room, so the whole window grew and the
grid moved. Now the label asks for a width of one character, and its text is
wrapped at the width the window already has.
"""
import pytest

from controller import EXPORT_FAILED_MESSAGE, Controller
from grid import Grid
from visualiser import Visualiser
from test_comparison import paperGrid
from test_results_screen import openResults, runToEnd

LONG = " ".join([EXPORT_FAILED_MESSAGE] * 3)


@pytest.fixture
def app(root):
    grid = Grid(5, 5)
    visualiser = Visualiser(root, grid)
    controller = Controller(grid, visualiser)
    paperGrid(controller)
    root.update()
    yield root, visualiser, controller
    controller.pause()


def settle(root, visualiser):
    """Lay the window out. The hidden test window gets no <Configure> events, so
    wrapStatus is called here as the real window would call it."""
    root.update()
    visualiser.wrapStatus()
    root.update()


def edges(label):
    return 2 * sum(int(label.cget(option)) for option in ("borderwidth", "highlightthickness", "padx"))


def test_status_bar_set_up_to_wrap(app):
    _, visualiser, _ = app
    label = visualiser.statusLabel
    assert int(label.cget("width")) == 1
    assert label.cget("justify") == "left"
    assert label.cget("anchor") == "w"
    assert label.bind("<Configure>")  # wrapStatus runs whenever it changes size


@pytest.mark.parametrize("screen", [1, 2, 3])
def test_a_long_message_does_not_make_the_window_wider(app, screen):
    root, visualiser, controller = app
    if screen == 2:
        runToEnd(controller, "A*")
    elif screen == 3:
        openResults(controller, "A*")
    settle(root, visualiser)
    before = root.winfo_reqwidth()
    controller.showMessage(LONG)
    settle(root, visualiser)
    assert root.winfo_reqwidth() == before


def test_a_long_message_wraps_onto_more_lines(app):
    root, visualiser, controller = app
    controller.showMessage("Finished")
    settle(root, visualiser)
    oneLine = visualiser.statusLabel.winfo_reqheight()
    controller.showMessage(LONG)
    settle(root, visualiser)
    assert visualiser.statusLabel.winfo_reqheight() > oneLine
    # Nothing is cut off: the label still holds the whole message.
    assert visualiser.statusLabel.cget("text") == LONG


def test_a_short_message_stays_on_one_line(app):
    root, visualiser, controller = app
    controller.showMessage("Finished")
    settle(root, visualiser)
    oneLine = visualiser.statusLabel.winfo_reqheight()
    controller.showMessage("Results saved to t18.csv")
    settle(root, visualiser)
    assert visualiser.statusLabel.winfo_reqheight() == oneLine


def test_wraps_at_the_status_bars_own_width(app):
    root, visualiser, _ = app
    settle(root, visualiser)
    label = visualiser.statusLabel
    assert int(label.cget("wraplength")) == label.winfo_width() - edges(label)


def test_wrap_width_follows_the_window(app):
    # Screen 3 is wider than screen 2's last step, so the wrap width changes with it.
    root, visualiser, controller = app
    settle(root, visualiser)
    narrow = int(visualiser.statusLabel.cget("wraplength"))
    openResults(controller, "A*")
    settle(root, visualiser)
    wide = int(visualiser.statusLabel.cget("wraplength"))
    assert wide == visualiser.statusLabel.winfo_width() - edges(visualiser.statusLabel)
    assert wide != narrow


def test_wrap_width_is_never_0_or_less(app, monkeypatch):
    # A wrap length of 0 would mean "never wrap", so it must stay at least 1.
    _, visualiser, _ = app
    monkeypatch.setattr(visualiser.statusLabel, "winfo_width", lambda: 1)
    visualiser.wrapStatus()
    assert int(visualiser.statusLabel.cget("wraplength")) == 1


def test_export_failure_message_wraps_on_screen_3(app, tmp_path):
    # The case that showed the problem: the export message on screen 3.
    root, visualiser, controller = app
    openResults(controller, "A*")
    settle(root, visualiser)
    before = root.winfo_reqwidth()
    visualiser.askSaveFilename = lambda: str(tmp_path / "no such folder" / "r.csv")
    visualiser.exportButton.invoke()
    settle(root, visualiser)
    assert visualiser.statusLabel.cget("text") == EXPORT_FAILED_MESSAGE
    assert root.winfo_reqwidth() == before
