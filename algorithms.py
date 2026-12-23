import heapq
from collections import deque
from itertools import islice

MAX_SNAPSHOT = 20


class PriorityQueue:
    def __init__(self):
        # A list kept in heap order by heapq. Each entry is (priority, counter, node).
        self.heap = []
        # Goes up by one for every push. If two entries have the same priority,
        # the lower counter (the one pushed first) comes out first, and Python
        # never has to compare two nodes, which it can't do.
        self.counter = 0

    def push(self, node, priority):
        heapq.heappush(self.heap, (priority, self.counter, node))
        self.counter += 1

    def pop(self):
        priority, counter, node = heapq.heappop(self.heap)
        return node

    def isEmpty(self):
        return len(self.heap) == 0

    def size(self):
        # Every entry still in the heap, including out-of-date ones.
        return len(self.heap)

    def firstEntries(self, limit):
        # The first "limit" entries as (node, priority), in the order pop() would
        # return them. Used for the Step record's queueSnapshot. The heap list
        # itself is only partly sorted, so it can't be read from the front.
        return [(node, priority) for priority, counter, node in heapq.nsmallest(limit, self.heap)]


class Step:
    def __init__(self, stepNumber, currentNode, newFrontier, queueSnapshot, queueSize):
        if stepNumber < 1:
            raise ValueError("stepNumber must be at least 1")
        if currentNode.cellType == "wall":
            raise ValueError("currentNode can never be a wall")
        if len(queueSnapshot) > MAX_SNAPSHOT:
            raise ValueError(f"queueSnapshot can hold at most {MAX_SNAPSHOT} entries")
        if queueSize < 0:
            raise ValueError("queueSize can't be negative")

        self.stepNumber = stepNumber
        self.currentNode = currentNode
        self.newFrontier = newFrontier
        self.queueSnapshot = queueSnapshot
        self.queueSize = queueSize


class Algorithm:
    name = "Algorithm"

    def __init__(self):
        self.steps = []
        self.parent = {}
        self.finalPath = []

    def run(self, grid):
        raise NotImplementedError("Each algorithm must fill in run")

    def recordStep(self, currentNode, newFrontier, queueEntries, queueSize):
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
    name = "BFS"

    def run(self, grid):
        start = grid.startNode
        end = grid.endNode
        if start is None or end is None:
            raise ValueError("Place the start and end before running")

        self.steps = []
        self.parent = {}
        self.finalPath = []

        queue = deque()
        queue.append(start)
        visited = {start}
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

        return self.steps, []

    def queueEntries(self, queue):
        return ((node, None, None, None) for node in queue)


class Dijkstra(Algorithm):
    name = "Dijkstra"

    def run(self, grid):
        start = grid.startNode
        end = grid.endNode
        if start is None or end is None:
            raise ValueError("Place the start and end before running")

        self.steps = []
        self.parent = {}
        self.finalPath = []

        self.cost = {}
        for column in grid.nodes:
            for node in column:
                self.cost[node] = float("inf")
        self.cost[start] = 0
        self.parent[start] = None
        self.expanded = set()
        priorityQueue = PriorityQueue()
        priorityQueue.push(start, 0)

        while not priorityQueue.isEmpty():
            current = priorityQueue.pop()  # lowest cost first
            if current in self.expanded:
                # Out-of-date entry: a cheaper copy of this node was already
                # expanded. Skipping it means no node is expanded twice.
                continue
            self.expanded.add(current)
            if current is end:
                self.recordStep(current, [], self.queueEntries(priorityQueue), priorityQueue.size())
                return self.steps, self.reconstructPath(end)

            newFrontier = []
            for neighbour in grid.getNeighbours(current):
                if neighbour.cellType == "wall" or neighbour in self.expanded:
                    continue
                newCost = self.cost[current] + neighbour.weight
                if newCost < self.cost[neighbour]:
                    self.cost[neighbour] = newCost
                    self.parent[neighbour] = current
                    priorityQueue.push(neighbour, newCost)
                    newFrontier.append(neighbour)
            self.recordStep(current, newFrontier, self.queueEntries(priorityQueue), priorityQueue.size())

        return self.steps, []  # no path found

    def queueEntries(self, priorityQueue):
        # (node, g, h, f): Dijkstra's has no heuristic, so h is None and f = g.
        return [(node, g, None, g) for node, g in priorityQueue.firstEntries(MAX_SNAPSHOT)]
