"""A* on the paper grid in the terminal, against the hand trace.
Run with:  py tests/terminal_astar_paper_grid.py

Positions are (x, y), the same as the hand trace: x goes across, y goes down.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from algorithms import AStar, Dijkstra
from test_astar import HAND_PATH, HAND_TRACE, traceOf
from test_dijkstra import paperGrid, pathCost, positions


def show(entry):
    (x, y), g, h, f = entry
    return f"({x},{y}) {g}+{h}={f}"


def drawGrid(grid):
    print("       x=0" + "".join(f"  {x}" for x in range(1, grid.width)))
    for y in range(grid.height):
        cells = []
        for x in range(grid.width):
            node = grid.getNode(x, y)
            if node is grid.startNode:
                cells.append("S")
            elif node is grid.endNode:
                cells.append("E")
            elif node.cellType == "wall":
                cells.append("#")
            else:
                cells.append(str(node.weight))
        print(f"  y={y}    " + "  ".join(cells))


def main():
    grid = paperGrid()
    print("A* on the paper grid, compared with the hand trace")
    print()
    drawGrid(grid)
    print()
    astar = AStar()
    steps, path = astar.run(grid)
    trace = traceOf(astar, steps)
    allMatch = len(trace) == len(HAND_TRACE)
    for mine, hand in zip(trace, HAND_TRACE):
        number, expanded, pushed, queue = mine
        same = mine == hand
        allMatch = allMatch and same
        pushedText = ", ".join(f"({x},{y})" for x, y in pushed) or "none"
        print(f"Step {number}  expanded {show(expanded)}  pushed {pushedText}")
        print(f"        queue: {', '.join(show(e) for e in queue) or 'empty'}")
        print(f"        {'MATCHES' if same else 'DIFFERENT FROM'} the hand trace")
    print()
    pathText = " -> ".join(f"({x},{y})" for x, y in positions(path))
    print(f"Path: {pathText}")
    print(f"Path cost: {pathCost(path)}   (hand trace: 5)")
    dijkstraSteps, dijkstraPath = Dijkstra().run(paperGrid())
    print(f"Nodes expanded: A* {len(steps)}, Dijkstra's {len(dijkstraSteps)}   (hand trace: 7 against 11)")
    ok = allMatch and positions(path) == HAND_PATH and pathCost(path) == 5 and len(dijkstraSteps) == 11
    print()
    print("PASS" if ok else "FAIL")


if __name__ == "__main__":
    main()
