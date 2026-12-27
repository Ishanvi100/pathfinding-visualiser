"""The metrics in the terminal, for BFS, Dijkstra's and A*.
Run with:  py tests/terminal_metrics.py

1. The small grid worked out by hand in tests/test_metrics.py, with two weighted
   cells on the path, and again with no path.
2. The paper grid. Dijkstra's and A*'s expected values come from their hand
   traces. BFS's path and cost of 11 are from T6; its 10 nodes were checked by
   hand, taking neighbours up, right, down, left.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from algorithms import BFS, AStar, Dijkstra
from metrics import Metrics
from test_dijkstra import paperGrid
from test_metrics import handGrid

ALL = (BFS, Dijkstra, AStar)


def draw(grid):
    print("        x=0" + "".join(f"  {x}" for x in range(1, grid.width)))
    for y in range(grid.height):
        cells = []
        for x in range(grid.width):
            node = grid.getNode(x, y)
            cells.append("S" if node is grid.startNode else "E" if node is grid.endNode
                         else "#" if node.cellType == "wall" else "5" if node.cellType == "weighted" else ".")
        print(f"  y={y}    " + "  ".join(cells))


def table(makeGrid, expected):
    print(f"  {'Algorithm':<11}{'nodesVisited':>13}{'pathLength':>12}{'pathCost':>10}{'timeElapsed':>14}"
          f"   {'Expected':<12}Result")
    allPass = True
    for algorithmClass in ALL:
        steps, path, m = Metrics.measure(algorithmClass(), makeGrid())
        want = expected[algorithmClass.name]
        ok = (m.nodesVisited, m.pathLength, m.pathCost) == want and m.nodesVisited == len(steps) \
            and m.timeElapsed >= 0
        allPass = allPass and ok
        print(f"  {algorithmClass.name:<11}{m.nodesVisited:>13}{m.pathLength:>12}{m.pathCost:>10}"
              f"{m.timeElapsed:>11.3f} ms   {str(want):<12}{'PASS' if ok else 'FAIL'}")
    return allPass


def main():
    print("1. Small grid worked out by hand: the path must cross both weighted cells")
    draw(handGrid())
    print("  Path (0,2) (1,2) (2,2) (3,2) (4,2): 5 nodes, cost 5 + 5 + 1 + 1 = 12")
    ok1 = table(handGrid, {"BFS": (14, 5, 12), "Dijkstra's": (14, 5, 12), "A*": (13, 5, 12)})
    print()
    print("   The same grid with (2,2) made into a wall: no path")
    ok2 = table(lambda: handGrid(blocked=True), {"BFS": (10, 0, 0), "Dijkstra's": (10, 0, 0), "A*": (10, 0, 0)})
    print()
    print("2. Paper grid (start (0,1), end (3,1))")
    ok3 = table(paperGrid, {"BFS": (10, 4, 11), "Dijkstra's": (11, 6, 5), "A*": (7, 6, 5)})
    print()
    print("Expected is (nodesVisited, pathLength, pathCost). pathLength counts nodes,")
    print("start and end included. timeElapsed varies between runs, so it is only checked to be 0 or more.")
    print()
    print("PASS" if ok1 and ok2 and ok3 else "FAIL")


if __name__ == "__main__":
    main()
