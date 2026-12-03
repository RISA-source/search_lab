from core.problem import Problem


class WaterJugs(Problem):
    """Two jugs (capacity a and b). Goal: exactly `target` litres in either jug.
    A state is not a place: it is (litres in A, litres in B). Several states are goals."""

    def __init__(self, a=3, b=5, target=4):
        self.a, self.b, self.target = a, b, target

    def start(self):
        return (0, 0)

    def is_goal(self, state):
        return self.target in state

    def neighbors(self, state):
        x, y = state
        pour_ab = min(x, self.b - y)
        pour_ba = min(y, self.a - x)
        moves = [(self.a, y), (x, self.b), (0, y), (x, 0), (x - pour_ab, y + pour_ab), (x + pour_ba, y - pour_ba)]
        out = []
        for m in moves:
            if m != state and m not in out:
                out.append(m)
        return out

    def describe(self, state):
        return f"{state[0]}L|{state[1]}L"

    short = describe
