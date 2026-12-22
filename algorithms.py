from itertools import islice

MAX_SNAPSHOT = 20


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
