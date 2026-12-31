"""The A* queue snapshot in the terminal. Run with:  py tests/terminal_astar_snapshot.py

5 x 5 grid, start (1, 3), end (2, 2), wall (2, 3), weight (1, 2).
Node (1, 1) is found twice: first through the weight (f = 8), then more
cheaply (f = 6). The old entry stays in the heap but is not shown.
Positions are printed as (x, y), the same as the code.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import algorithms
from algorithms import AStar, PriorityQueue
from grid import Grid


def makeGrid():
    grid = Grid(5, 5)
    grid.setObstacle(2, 3)
    grid.setWeight(1, 2)
    grid.setStart(1, 3)
    grid.setEnd(2, 2)
    return grid


def pos(node):
    return f"({node.x}, {node.y})"


def main():
    heaps = []
    real = AStar.recordQueueStep

    def recording(self, current, newFrontier, priorityQueue):
        heaps.append((sorted(priorityQueue.heap), set(self.expanded), dict(self.costArray)))
        real(self, current, newFrontier, priorityQueue)

    AStar.recordQueueStep = recording
    astar = AStar()
    steps, path = astar.run(makeGrid())
    AStar.recordQueueStep = real

    print("A* queue snapshot: 5 x 5 grid, start (1, 3), end (2, 2), wall (2, 3), weight (1, 2)")
    for index in (5, 8):
        step = steps[index]
        heap, expanded, cost = heaps[index]
        print()
        print(f"Step {step.stepNumber}: expanded {pos(step.currentNode)}")
        print("  Raw heap (priority order):")
        for f, counter, node in heap:
            if node in expanded:
                note = "out of date: already expanded"
            elif f > cost[node] + astar.heuristic(node, astar.end):
                note = f"out of date: {f} > g + h = {cost[node]} + {astar.heuristic(node, astar.end)}"
            else:
                note = ""
            print(f"    {pos(node):8} priority {f:>2}   {note}".rstrip())
        print("  Snapshot shown (node, g, h, f):")
        for node, g, h, f in step.queueSnapshot:
            print(f"    {pos(node):8} g = {g}, h = {h}, f = {f}   {'PASS' if f == g + h else 'FAIL'}")
        print(f"  queueSize = {step.queueSize} (raw heap holds {len(heap)})")
    print()
    print("Path:", " -> ".join(pos(node) for node in path))


if __name__ == "__main__":
    main()
