import tkinter as tk

from controller import Controller
from grid import Grid
from visualiser import Visualiser


def main():
    root = tk.Tk()
    root.title("Pathfinding Visualiser")

    grid = Grid(20, 20)
    visualiser = Visualiser(root, grid)
    Controller(grid, visualiser)
    root.mainloop()


if __name__ == "__main__":
    main()
