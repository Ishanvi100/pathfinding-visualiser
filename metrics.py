"""The metrics worked out after a run: how much work the algorithm did, what the
path is like, and how long run() took. Also writes the comparison to a CSV file."""
import csv
from time import perf_counter

# The header row from Section 10 of the design.
CSV_HEADER = ["Algorithm", "Nodes visited", "Path length", "Path cost", "Time (ms)"]


class Metrics:
    """The results of one run, shown on screen 3 and written to the CSV."""

    def __init__(self, nodesVisited, pathLength, pathCost, timeElapsed):
        self.nodesVisited = nodesVisited  # number of steps: one per node expanded
        self.pathLength = pathLength      # number of nodes in the final path, start and end included
        self.pathCost = pathCost          # sum of the weights of every path node after the start
        self.timeElapsed = timeElapsed    # time taken by run(), in milliseconds

    @classmethod
    def fromRun(cls, steps, finalPath, timeElapsed):
        """Work out the metrics from a run's steps and path."""
        nodesVisited = len(steps)
        pathLength = len(finalPath)
        # The start is left out: a move costs the weight of the cell it enters.
        pathCost = sum(node.weight for node in finalPath[1:])
        return cls(nodesVisited, pathLength, pathCost, timeElapsed)

    @classmethod
    def measure(cls, algorithm, grid):
        """Run the algorithm on the grid, timing only run() itself.
        Returns the steps, the path and the metrics."""
        start = perf_counter()
        steps, finalPath = algorithm.run(grid)
        timeElapsed = (perf_counter() - start) * 1000  # seconds to milliseconds
        return steps, finalPath, cls.fromRun(steps, finalPath, timeElapsed)

    @staticmethod
    def csvRows(results, names):
        """One row per algorithm that has been run, in the order given by names.
        Algorithms not run on this grid are left out. The values are written the
        same way as in screen 3's comparison table."""
        rows = []
        for name in names:
            metrics = results.get(name)
            if metrics is None:
                continue
            rows.append([name, metrics.nodesVisited, metrics.pathLength, metrics.pathCost,
                         f"{metrics.timeElapsed:.3f}"])
        return rows

    @staticmethod
    def exportCSV(filename, results, names):
        """Write the comparison (Section 10): the header row, then one row per
        algorithm run on the current grid. The program never reads it back."""
        # newline="" stops Windows adding a blank line between every row.
        with open(filename, "w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(CSV_HEADER)
            writer.writerows(Metrics.csvRows(results, names))
