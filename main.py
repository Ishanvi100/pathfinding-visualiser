"""Starts the program: a 20 x 20 grid on the editing screen."""
import tkinter as tk

from controller import Controller
from grid import Grid
from visualiser import Visualiser


def main():
    """Build the model, view and controller, then wait for the user."""
    root = tk.Tk()
    root.title("Pathfinding Visualiser")

    grid = Grid(20, 20)
    visualiser = Visualiser(root, grid)
    Controller(grid, visualiser)
    root.mainloop()


if __name__ == "__main__":
    main()
