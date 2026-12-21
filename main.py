import tkinter as tk

from grid import Grid
from visualiser import Visualiser


def main():
    root = tk.Tk()
    root.title("Pathfinding Visualiser")

    grid = Grid(20, 20)

    for y in range(3, 15):
        grid.setObstacle(10, y)
    grid.setWeight(6, 12)
    grid.setWeight(7, 12)
    grid.setStart(2, 2)
    grid.setEnd(17, 17)

    Visualiser(root, grid)
    root.mainloop()


if __name__ == "__main__":
    main()
