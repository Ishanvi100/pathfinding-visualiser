import tkinter as tk

import pytest


@pytest.fixture(scope="session")
def window():
    try:
        window = tk.Tk()
    except tk.TclError as error:
        pytest.skip(f"Tk could not start: {error}")
    window.withdraw()
    yield window
    window.destroy()


@pytest.fixture
def root(window):
    yield window
    for child in window.winfo_children():
        child.destroy()
