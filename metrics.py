"""The metrics worked out after a run: how much work the algorithm did, what the
path is like, and how long run() took."""
from time import perf_counter


class Metrics:
    def __init__(self, nodesVisited, pathLength, pathCost, timeElapsed):
        self.nodesVisited = nodesVisited  # number of steps: one per node expanded
        self.pathLength = pathLength      # number of nodes in the final path, start and end included
        self.pathCost = pathCost          # sum of the weights of every path node after the start
        self.timeElapsed = timeElapsed    # time taken by run(), in milliseconds

    @classmethod
    def fromRun(cls, steps, path, timeElapsed):
        nodesVisited = len(steps)
        pathLength = len(path)
        # The start is left out: a move costs the weight of the cell it enters.
        pathCost = sum(node.weight for node in path[1:])
        return cls(nodesVisited, pathLength, pathCost, timeElapsed)

    @classmethod
    def measure(cls, algorithm, grid):
        """Run the algorithm on the grid, timing only run() itself.
        Returns the steps, the path and the metrics."""
        start = perf_counter()
        steps, path = algorithm.run(grid)
        timeElapsed = (perf_counter() - start) * 1000  # seconds to milliseconds
        return steps, path, cls.fromRun(steps, path, timeElapsed)
