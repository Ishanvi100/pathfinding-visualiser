"""The three search algorithms (BFS, Dijkstra's and A*), the priority queue
they use, and the Step record that the visualiser replays.

Each algorithm's run(grid) searches from grid.startNode to grid.endNode and
returns (steps, finalPath): one Step per node expanded, and the path found,
which is empty if there is no path.
"""
import heapq
from collections import deque
from itertools import islice

MAX_SNAPSHOT = 20  # the most queue entries a Step keeps for the state panel


class PriorityQueue:
    """A binary heap of (priority, insertionOrder, node) entries. pop() always
    returns the node with the lowest priority, and the one pushed first if two
    have the same priority."""

    def __init__(self):
        # A list kept in heap order by heapq.
        self.heap = []
        # Goes up by one for every push and gives each entry its insertionOrder.
        # If two entries have the same priority, the lower insertionOrder (the
        # one pushed first) comes out first, and Python never has to compare
        # two nodes, which it can't do.
        self.insertionCounter = 0

    def push(self, node, priority):
        """Add the node to the heap with this priority."""
        heapq.heappush(self.heap, (priority, self.insertionCounter, node))
        self.insertionCounter += 1

    def pop(self):
        """Remove and return the node with the lowest priority."""
        priority, insertionOrder, node = heapq.heappop(self.heap)
        return node

    def isEmpty(self):
        """True if there are no entries left."""
        return len(self.heap) == 0

    def size(self):
        """Every entry still in the heap, including out-of-date ones. Dijkstra's
        uses validEntries for queueSize instead."""
        return len(self.heap)


class Step:
    """A record of one node being expanded, so the search can be replayed."""

    def __init__(self, stepNumber, currentNode, newFrontier, queueSnapshot, queueSize):
        if stepNumber < 1:
            raise ValueError("stepNumber must be at least 1")
        if currentNode.cellType == "wall":
            raise ValueError("currentNode can never be a wall")
        if len(queueSnapshot) > MAX_SNAPSHOT:
            raise ValueError(f"queueSnapshot can hold at most {MAX_SNAPSHOT} entries")
        if queueSize < 0:
            raise ValueError("queueSize can't be negative")

        self.stepNumber = stepNumber        # 1 for the first node expanded
        self.currentNode = currentNode      # the node expanded in this step
        self.newFrontier = newFrontier      # the nodes added to the queue in this step
        self.queueSnapshot = queueSnapshot  # up to 20 (node, g, h, f) entries, next out first
        self.queueSize = queueSize          # how many nodes are waiting in the queue


class Algorithm:
    """What every algorithm has in common. Each subclass fills in run."""

    name = "Algorithm"  # the name shown in the dropdown and the comparison table

    def __init__(self):
        self.steps = []      # List of Step: one per node expanded
        self.parent = {}     # Dictionary<Node, Node or None>: where each node was reached from
        self.finalPath = []  # List of Node: the path from start to end

    def run(self, grid):
        """Search the grid and return (steps, finalPath)."""
        raise NotImplementedError("Each algorithm must fill in run")

    def recordStep(self, currentNode, newFrontier, queueEntries, queueSize):
        """Add a Step for this expansion, keeping only the first 20 queue entries."""
        queueSnapshot = list(islice(queueEntries, MAX_SNAPSHOT))
        step = Step(
            len(self.steps) + 1,
            currentNode,
            list(newFrontier),
            queueSnapshot,
            queueSize,
        )
        self.steps.append(step)
        return step

    def reconstructPath(self, endNode):
        """Follow parent back from the end to the start, then reverse it, so
        finalPath runs from the start to the end. Empty if the end wasn't reached."""
        if endNode not in self.parent:
            self.finalPath = []
            return self.finalPath

        path = []
        node = endNode
        while node is not None:
            path.append(node)
            node = self.parent[node]
        path.reverse()
        self.finalPath = path
        return self.finalPath


class BFS(Algorithm):
    """Breadth-first search: visits nodes in the order they were found, using a
    FIFO queue. It ignores weights, so it finds the path with the fewest cells."""

    name = "BFS"

    def run(self, grid):
        """Search with a queue, so nodes are expanded in the order they were found."""
        start = grid.startNode
        end = grid.endNode
        if start is None or end is None:
            raise ValueError("Place the start and end before running")

        self.steps = []
        self.parent = {}
        self.finalPath = []

        queue = deque()
        queue.append(start)
        visited = {start}  # nodes already put in the queue, so none is added twice
        self.parent[start] = None

        while queue:
            current = queue.popleft()
            if current is end:
                self.recordStep(current, [], self.queueEntries(queue), len(queue))
                return self.steps, self.reconstructPath(end)

            newFrontier = []
            for neighbour in grid.getNeighbours(current):
                if neighbour not in visited and neighbour.cellType != "wall":
                    visited.add(neighbour)
                    self.parent[neighbour] = current
                    queue.append(neighbour)
                    newFrontier.append(neighbour)
            self.recordStep(current, newFrontier, self.queueEntries(queue), len(queue))

        return self.steps, []  # no path found

    def queueEntries(self, queue):
        """The queue as snapshot entries. BFS has no g, h or f, so they are None."""
        return ((node, None, None, None) for node in queue)


class Dijkstra(Algorithm):
    """Dijkstra's algorithm: always expands the node with the lowest priority
    f = g + h, using a priority queue. Here h is always 0, so f is just the cost
    so far, g. It takes weights into account, so it finds the cheapest path."""

    name = "Dijkstra's"

    def __init__(self):
        super().__init__()
        self.costArray = {}  # Dictionary<Node, Float>: g, the lowest known cost from the start
        self.expanded = set()  # Set of Node: nodes taken out of the queue and fully processed
        # h for each node worked out so far. Dijkstra's itself never fills it,
        # but AStar's heuristic does. The values only hold for one end node, so
        # run empties it at the start, like the other dictionaries.
        self.heuristicMap = {}
        self.end = None  # set by run

    def heuristic(self, node, end):
        """Dijkstra's has no estimate of the cost still to go, so h is always 0
        and the priority f = g + h is just g. AStar overrides only this method."""
        return 0

    def f(self, node):
        """The node's priority: f = g + h."""
        return self.costArray[node] + self.heuristic(node, self.end)

    def run(self, grid):
        """Search with a priority queue, always expanding the lowest f next."""
        start = grid.startNode
        end = grid.endNode
        if start is None or end is None:
            raise ValueError("Place the start and end before running")

        self.steps = []
        self.parent = {}
        self.finalPath = []

        self.costArray = {}
        for column in grid.nodes:
            for node in column:
                self.costArray[node] = float("inf")  # not reached yet
        self.costArray[start] = 0
        self.parent[start] = None
        self.expanded = set()
        self.end = end
        self.heuristicMap = {}
        priorityQueue = PriorityQueue()
        priorityQueue.push(start, self.f(start))

        while not priorityQueue.isEmpty():
            current = priorityQueue.pop()  # lowest f first
            if current in self.expanded:
                # Out-of-date entry: a cheaper copy of this node was already
                # expanded. Skipping it means no node is expanded twice.
                continue
            self.expanded.add(current)
            if current is end:
                self.recordQueueStep(current, [], priorityQueue)
                return self.steps, self.reconstructPath(end)

            newFrontier = []
            for neighbour in grid.getNeighbours(current):
                if neighbour.cellType == "wall" or neighbour in self.expanded:
                    continue
                # Moving onto a cell costs that cell's weight.
                newCost = self.costArray[current] + neighbour.weight
                if newCost < self.costArray[neighbour]:
                    self.costArray[neighbour] = newCost
                    self.parent[neighbour] = current
                    priorityQueue.push(neighbour, self.f(neighbour))
                    newFrontier.append(neighbour)
            self.recordQueueStep(current, newFrontier, priorityQueue)

        return self.steps, []  # no path found

    def validEntries(self, priorityQueue):
        """The queue entries that are still up to date, in the order pop() would
        return them."""
        # The heap's list isn't in pop order, and it can still hold out-of-date
        # copies of a node, so it can't be shown as it is.
        # 1. Remove out-of-date entries: the node has already been expanded, or
        #    the entry's priority is higher than the node's current f = g + h.
        #    For Dijkstra's h is 0, so this is just the current g.
        valid = []
        for priority, insertionOrder, node in priorityQueue.heap:
            if node in self.expanded or priority > self.f(node):
                continue
            valid.append((priority, insertionOrder, node))
        # 2. Sort what's left. The insertionOrder breaks ties the same way pop() does.
        valid.sort()
        return valid

    def recordQueueStep(self, current, newFrontier, priorityQueue):
        """Add a Step whose snapshot shows the valid queue entries with g, h and f."""
        valid = self.validEntries(priorityQueue)
        # 3. Take the first 20. Each entry is (node, g, h, f). For Dijkstra's h is
        #    0, so f = g.
        snapshot = []
        for f, insertionOrder, node in valid[:MAX_SNAPSHOT]:
            snapshot.append((node, self.costArray[node], self.heuristic(node, self.end), f))
        # queueSize counts only the valid entries, not the raw heap length.
        self.recordStep(current, newFrontier, snapshot, len(valid))


def manhattanDistance(a, b):
    """The number of up, down, left and right moves between two cells, ignoring walls."""
    return abs(a.x - b.x) + abs(a.y - b.y)


class AStar(Dijkstra):
    """The same as Dijkstra's, except that h is the Manhattan distance to the end
    instead of 0. Everything else, including run, is inherited."""

    name = "A*"

    def heuristic(self, node, end):
        """The Manhattan distance to the end. It is stored in heuristicMap the
        first time it is worked out, so each node's h is only calculated once per run."""
        if node not in self.heuristicMap:
            self.heuristicMap[node] = manhattanDistance(node, end)
        return self.heuristicMap[node]
