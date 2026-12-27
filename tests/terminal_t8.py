"""T8 in the terminal: nodes visited by BFS, Dijkstra's and A* on a maze with a
single narrow corridor, then on 20 mazes with dead ends.
Run with:  py tests/terminal_t8.py
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from test_t8_maze import ALL, MAZE_SIZE, buildMaze, corridorMaze, deadEndMazeWalls, visited


def draw(grid):
    for y in range(grid.height):
        row = []
        for x in range(grid.width):
            node = grid.getNode(x, y)
            row.append("S" if node is grid.startNode else "E" if node is grid.endNode
                       else "#" if node.cellType == "wall" else ".")
        print("  " + " ".join(row))


def main():
    print("T8: maze with a single narrow corridor (15 x 15, one way through)")
    grid = corridorMaze()
    draw(grid)
    counts = []
    for algorithm in ALL:
        count, path = visited(algorithm, grid)
        counts.append(count)
        print(f"  {algorithm.name:<11} nodes visited {count:>3}   path {len(path) - 1} moves")
    fewer = counts[2] < min(counts[0], counts[1])
    print(f"  Expected: A* visits fewer than BFS and Dijkstra's.  {'PASS' if fewer else 'FAIL'}: all three visit {counts[0]}")
    print()
    print("Further test: 20 mazes with dead ends (15 x 15, corner to corner)")
    print("  nodes visited, BFS / Dijkstra's / A*")
    totals = [0, 0, 0]
    line = []
    for seed in range(20):
        g = buildMaze(deadEndMazeWalls(seed), (0, 0), (MAZE_SIZE - 1, MAZE_SIZE - 1))
        c = [visited(algorithm, g)[0] for algorithm in ALL]
        totals = [t + n for t, n in zip(totals, c)]
        line.append(f"maze {seed:>2}: {c[0]:>3} / {c[1]:>3} / {c[2]:>3}")
        if len(line) == 4:
            print("  " + "    ".join(line))
            line = []
    saving = 100 * (totals[1] - totals[2]) / totals[1]
    print(f"  Total:  BFS {totals[0]}, Dijkstra's {totals[1]}, A* {totals[2]}  ({saving:.0f}% fewer for A*)")


if __name__ == "__main__":
    main()
