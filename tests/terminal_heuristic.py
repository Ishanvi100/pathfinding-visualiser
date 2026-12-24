"""The A* heuristic in the terminal. Run with:  py tests/terminal_heuristic.py

Positions are printed as (x, y), the same as the code.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import algorithms
from algorithms import AStar
from grid import Grid


def result(ok):
    return "PASS" if ok else "FAIL"


def main():
    grid = Grid(8, 6)
    end = grid.getNode(2, 2)
    node = grid.getNode(5, 4)
    astar = AStar()

    # Count how often the distance is actually worked out.
    calls = []
    real = algorithms.manhattanDistance

    def counting(a, b):
        calls.append(a)
        return real(a, b)

    algorithms.manhattanDistance = counting

    print("A* heuristic: Manhattan distance |x1 - x2| + |y1 - y2|")
    print(f"End node at ({end.x}, {end.y})")
    print()

    h = astar.heuristic(end, end)
    print(f"1. h of the end node ({end.x}, {end.y})")
    print(f"   expected 0, got {h}  {result(h == 0)}")
    print()

    del calls[:]
    h = astar.heuristic(node, end)
    print(f"2. Node ({node.x}, {node.y}): 3 across and 2 down from the end")
    print(f"   expected 5, got {h}  {result(h == 5)}")
    print()

    first = len(calls)
    again = astar.heuristic(node, end)
    print(f"3. Same node ({node.x}, {node.y}) asked for twice")
    print(f"   in heuristicMap after the first call: {node in astar.heuristicMap}")
    print(f"   first {h}, second {again}; worked out {len(calls)} time(s)")
    print(f"   {result(again == h and first == 1 and len(calls) == 1)}")
    print()

    algorithms.manhattanDistance = real

    print("h for every node (E = end, [ ] = the node in check 2):")
    print("      " + "".join(f"{x:>4}" for x in range(grid.width)))
    for y in range(grid.height):
        cells = []
        for x in range(grid.width):
            n = grid.getNode(x, y)
            value = astar.heuristic(n, end)
            if n is end:
                cells.append("   E")
            elif n is node:
                cells.append(f" [{value}]")
            else:
                cells.append(f"{value:>4}")
        print(f"  y={y} " + "".join(cells))
    print()
    print(f"heuristicMap now holds {len(astar.heuristicMap)} nodes")


if __name__ == "__main__":
    main()
