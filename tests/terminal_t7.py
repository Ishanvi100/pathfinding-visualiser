"""T7 in the terminal: A*'s path costs the same as Dijkstra's on 5 grids with
walls and weighted cells. Run with:  py tests/terminal_t7.py

# = wall, 5 = weighted cell, S = start, E = end.
* = on both paths, a = only on A*'s path, d = only on Dijkstra's path.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from algorithms import AStar, Dijkstra
from test_astar import T7_GRIDS, buildGrid
from test_dijkstra import pathCost


def drawRows(grid, astarPath, dijkstraPath):
    onA = set(astarPath)
    onD = set(dijkstraPath)
    rows = []
    for y in range(grid.height):
        row = []
        for x in range(grid.width):
            node = grid.getNode(x, y)
            if node is grid.startNode:
                cell = "S"
            elif node is grid.endNode:
                cell = "E"
            elif node in onA and node in onD:
                cell = "*"
            elif node in onA:
                cell = "a"
            elif node in onD:
                cell = "d"
            elif node.cellType == "wall":
                cell = "#"
            elif node.cellType == "weighted":
                cell = "5"
            else:
                cell = "."
            row.append(cell)
        rows.append(" ".join(row))
    return rows


def main():
    print("T7: A*'s path cost equals Dijkstra's on 5 grids with walls and weights")
    print("# wall   5 weighted   * on both paths   a only A*   d only Dijkstra's")
    print("A weighted cell on a path is drawn as *, a or d, so a path can cost more than its moves.")
    print()
    results = []
    drawings = []
    for name, text in T7_GRIDS.items():
        grid = buildGrid(text)
        dijkstraSteps, dijkstraPath = Dijkstra().run(grid)
        astarSteps, astarPath = AStar().run(grid)
        drawings.append((name, drawRows(grid, astarPath, dijkstraPath)))
        results.append((name, dijkstraPath, dijkstraSteps, astarPath, astarSteps))

    print("   ".join(f"Grid {name}".ljust(len(rows[0])) for name, rows in drawings).rstrip())
    for i in range(len(drawings[0][1])):
        print("   ".join(rows[i] for name, rows in drawings))
    print()

    columns = ["Grid", "Dijkstra's cost", "A* cost", "Moves D/A", "Expanded D/A", "Route", "Result"]
    widths = [len(c) for c in columns]
    widths[5] = len("different")
    print("  ".join(c.ljust(w) for c, w in zip(columns, widths)))
    allPass = True
    for name, dPath, dSteps, aPath, aSteps in results:
        same = pathCost(aPath) == pathCost(dPath) and len(aSteps) <= len(dSteps)
        allPass = allPass and same
        route = "same" if aPath == dPath else "different"
        values = [name, pathCost(dPath), pathCost(aPath), f"{len(dPath) - 1}/{len(aPath) - 1}",
                  f"{len(dSteps)}/{len(aSteps)}", route, "PASS" if same else "FAIL"]
        print("  ".join(str(v).center(w) for v, w in zip(values, widths)).rstrip())
    print()
    print("T7", "PASS" if allPass else "FAIL")


if __name__ == "__main__":
    main()
