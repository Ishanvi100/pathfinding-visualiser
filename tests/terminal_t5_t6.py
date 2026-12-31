"""T5 and T6 in the terminal, on the paper grid. Run with:  py tests/terminal_t5_t6.py

Positions are printed as (row, column), the same as the hand trace.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from algorithms import BFS, Dijkstra
from grid import Grid


def paperGrid():
    grid = Grid(5, 5)
    for x, y in [(4, 0), (1, 3)]:
        grid.setObstacle(x, y)
    for x, y in [(1, 1), (2, 1), (1, 2), (2, 2)]:
        grid.setWeight(x, y)
    grid.setStart(0, 1)
    grid.setEnd(3, 1)
    return grid


def rc(node):
    return f"({node.y},{node.x})"


def cost(path):
    return sum(node.weight for node in path[1:])


def drawGrid(grid, path):
    onPath = set(path)
    print("       " + "".join(f" {x} " for x in range(grid.width)))
    for y in range(grid.height):
        row = []
        for x in range(grid.width):
            node = grid.getNode(x, y)
            if node is grid.startNode:
                mark = "S"
            elif node is grid.endNode:
                mark = "E"
            elif node.cellType == "wall":
                mark = "#"
            else:
                mark = str(node.weight)
            row.append(f"[{mark}]" if node in onPath else f" {mark} ")
        print(f"  {y}    " + "".join(row))
    print("  [ ] = on the path, # = wall, numbers = cost of entering the cell")


def showRun(name, algorithm, grid):
    steps, path = algorithm.run(grid)
    print(f"\n{name}")
    drawGrid(grid, path)
    print("  Path: " + " -> ".join(rc(node) for node in path))
    print(f"  Moves: {len(path) - 1}   Cost: {cost(path)}   Steps: {len(steps)}")
    return steps, path


grid = paperGrid()

print("=" * 60)
print("T5: Dijkstra's on the weighted grid goes around the weighted cells")
print("=" * 60)
dijkstra = Dijkstra()
steps, dijkstraPath = showRun("Dijkstra's", dijkstra, grid)
print("\n  Step  Expanded  Pushed                      Queue afterwards (front -> back)")
for step in steps:
    pushed = ", ".join(f"{rc(n)}:{dijkstra.costArray[n]}" for n in step.newFrontier) or "none"
    queue = ", ".join(f"{rc(n)}:{g}" for n, g, h, f in step.queueSnapshot) or "empty"
    print(f"  {step.stepNumber:>4}  {rc(step.currentNode)}:{dijkstra.costArray[step.currentNode]:<3} {pushed:<27} {queue}")
weightedOnPath = [rc(n) for n in dijkstraPath if n.cellType == "weighted"]
print(f"\n  Weighted cells on the path: {', '.join(weightedOnPath) or 'none'}")
print("  T5 " + ("PASS" if not weightedOnPath else "FAIL"))

print("\n" + "=" * 60)
print("T6: BFS on the same grid has fewer moves but a higher cost")
print("=" * 60)
bfsSteps, bfsPath = showRun("BFS", BFS(), grid)
print(f"\n  BFS:        {len(bfsPath) - 1} moves, cost {cost(bfsPath)}")
print(f"  Dijkstra's: {len(dijkstraPath) - 1} moves, cost {cost(dijkstraPath)}")
passed = len(bfsPath) < len(dijkstraPath) and cost(bfsPath) > cost(dijkstraPath)
print("  T6 " + ("PASS" if passed else "FAIL"))
