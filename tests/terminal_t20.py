"""T20 in the terminal: 10 random mazes on the default 20 x 20 grid, with BFS
run on each. Expected: a path is always found. Run with:  py tests/terminal_t20.py

The mazes use seeds 1 to 10, so the same 10 mazes come out every time.
# = wall, S = start, E = end, * = BFS's path.
"""
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from algorithms import BFS
from grid import Grid
from maze import MazeGenerator


def draw(grid, path):
    onPath = set(path)
    for y in range(grid.height):
        row = []
        for x in range(grid.width):
            node = grid.getNode(x, y)
            if node is grid.startNode:
                row.append("S")
            elif node is grid.endNode:
                row.append("E")
            elif node.cellType == "wall":
                row.append("#")
            elif node in onPath:
                row.append("*")
            else:
                row.append(".")
        print("  " + " ".join(row))


def main():
    print("T20: Random Maze 10 times on a 20 x 20 grid, BFS each time")
    passed = 0
    for seed in range(1, 11):
        grid = Grid(20, 20)
        MazeGenerator(random.Random(seed)).generate(grid)
        steps, path = BFS().run(grid)
        if seed == 1:
            print("\nMaze 1 (the last row and column stay walls, as 20 is even):")
            draw(grid, path)
            print()
        found = bool(path) and path[0] is grid.startNode and path[-1] is grid.endNode
        passed += found
        print(f"Maze {seed:2}: nodes visited {len(steps):3}, path length {len(path):3}  "
              f"{'PASS: path found' if found else 'FAIL: no path'}")
    print(f"\n{passed} of 10 found a path")


if __name__ == "__main__":
    main()
