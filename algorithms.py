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
        # Every entry still in the heap, including out-of-date ones. Dijkstra's
        # uses validEntries for queueSize instead.
        return len(self.heap)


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
    name = "Dijkstra's"

    def __init__(self):
        super().__init__()
        # h for each node worked out so far. Dijkstra's itself never fills it,
        # but AStar's heuristic does. The values only hold for one end node, so
        # run empties it at the start, like the other dictionaries.
        self.heuristicMap = {}
        self.end = None  # set by run

    def heuristic(self, node, end):
        # Dijkstra's has no estimate of the cost still to go, so h is always 0
        # and the priority f = g + h is just g. AStar overrides only this method.
        return 0

    def f(self, node):
        return self.cost[node] + self.heuristic(node, self.end)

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
                newCost = self.cost[current] + neighbour.weight
                if newCost < self.cost[neighbour]:
                    self.cost[neighbour] = newCost
                    self.parent[neighbour] = current
                    priorityQueue.push(neighbour, self.f(neighbour))
                    newFrontier.append(neighbour)
            self.recordQueueStep(current, newFrontier, priorityQueue)

        return self.steps, []  # no path found

    def validEntries(self, priorityQueue):
        # The heap's list isn't in pop order, and it can still hold out-of-date
        # copies of a node, so it can't be shown as it is.
        # 1. Remove out-of-date entries: the node has already been expanded, or
        #    the entry's priority is higher than the node's current f = g + h.
        #    For Dijkstra's h is 0, so this is just the current g.
        valid = []
        for priority, counter, node in priorityQueue.heap:
            if node in self.expanded or priority > self.f(node):
                continue
            valid.append((priority, counter, node))
        # 2. Sort what's left. The counter breaks ties the same way pop() does.
        valid.sort()
        return valid

    def recordQueueStep(self, current, newFrontier, priorityQueue):
        valid = self.validEntries(priorityQueue)
        # 3. Take the first 20. Each entry is (node, g, h, f). For Dijkstra's h is
        #    0, so f = g.
        snapshot = []
        for f, counter, node in valid[:MAX_SNAPSHOT]:
            snapshot.append((node, self.cost[node], self.heuristic(node, self.end), f))
        # queueSize counts only the valid entries, not the raw heap length.
        self.recordStep(current, newFrontier, snapshot, len(valid))


def manhattanDistance(a, b):
    # Number of up, down, left and right moves between two cells, ignoring walls.
    return abs(a.x - b.x) + abs(a.y - b.y)


class AStar(Dijkstra):
    # The same as Dijkstra's, except that h is the Manhattan distance to the end
    # instead of 0. Everything else, including run, is inherited.
    name = "A*"

    def heuristic(self, node, end):
        # Stored the first time it is worked out, so each node's h is only
        # calculated once per run.
        if node not in self.heuristicMap:
            self.heuristicMap[node] = manhattanDistance(node, end)
        return self.heuristicMap[node]
