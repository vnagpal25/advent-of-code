import os
import re
import numpy as np

day = os.path.basename(__file__).split(".")[0]

SAMPLE = True
PUZZLE = True


def part1(puzzle: str):
    coord_pattern = r"(\d+),(\d+)"
    disp_pattern = r"([+-]\d+),([+-]\d+)"
    locs = {}
    froms = {}
    tweens = {}
    for line in puzzle.splitlines():
        if "is at" in line:
            x, y = map(int, re.search(coord_pattern, line).group(0).split(","))
            node = line.split(" ")[0]
            locs[node] = (x, y)
        elif "from" in line:
            disp_x, disp_y = map(int, re.search(disp_pattern, line).group(0).split(","))
            line = line.split(" ")
            from_ = line[-1]
            node = line[0]
            froms[node] = (disp_x, disp_y, from_)
        else:
            # e.g. SHOVEL is between F and C
            line = line.split(" ")
            tweens[line[0]] = (line[3], line[5])

    # we need to find where the shovel is
    # we'll use a dfs+memoize approach

    def dfs(node):
        # base case
        if node in locs:
            return locs[node]
        elif node in froms:
            disp_x, disp_y, from_ = froms[node]
            x, y = dfs(from_)
            return x + disp_x, y + disp_y
        elif node in tweens:
            node_1, node_2 = tweens[node]
            x1, y1 = dfs(node_1)
            x2, y2 = dfs(node_2)
            return (x1 + x2) // 2, (y1 + y2) // 2
        return None

    return dfs("SHOVEL")


class Solver:
    def __init__(self, nodes):
        self.nodes = nodes
        self.n = len(nodes)
        self.x_rows = []
        self.y_rows = []
        self.x_rhs = []
        self.y_rhs = []
        self.x = None
        self.y = None

    def add_point(self, node, x, y):
        # node is at (x, y)
        x_row = np.zeros(self.n, dtype=float)
        y_row = np.zeros(self.n, dtype=float)

        x_row[self.nodes[node]] = 1
        y_row[self.nodes[node]] = 1

        self.x_rows.append(x_row)
        self.y_rows.append(y_row)

        self.x_rhs.append(x)
        self.y_rhs.append(y)

    def add_displacement(self, node, dx, dy, src):
        # node_x, node_y is dx, dy from src_x, src_y
        # i.e. node_x = src_x + dx
        #  and node_y = src_y + dy
        # node_x - src_x = dx
        # node_y - src_y = dy
        x_row = np.zeros(self.n, dtype=float)
        y_row = np.zeros(self.n, dtype=float)

        x_row[self.nodes[node]] = 1
        x_row[self.nodes[src]] = -1

        y_row[self.nodes[node]] = 1
        y_row[self.nodes[src]] = -1

        self.x_rows.append(x_row)
        self.y_rows.append(y_row)

        self.x_rhs.append(dx)
        self.y_rhs.append(dy)

    def add_between(self, center, edge1, edge2):
        # center_x = 0.5 * edge1_x + 0.5 * edge2_x
        # center_y = 0.5 * edge1_y + 0.5 * edge2_y
        x_row = np.zeros(self.n, dtype=float)
        y_row = np.zeros(self.n, dtype=float)
        x_row[self.nodes[center]] = 1
        x_row[self.nodes[edge1]] = -0.5
        x_row[self.nodes[edge2]] = -0.5
        y_row[self.nodes[center]] = 1
        y_row[self.nodes[edge1]] = -0.5
        y_row[self.nodes[edge2]] = -0.5

        self.x_rows.append(x_row)
        self.y_rows.append(y_row)
        self.x_rhs.append(0)
        self.y_rhs.append(0)

    def solve(self):
        Ax = np.array(self.x_rows)
        bx = np.array(self.x_rhs)

        Ay = np.array(self.y_rows)
        by = np.array(self.y_rhs)

        self.x = np.linalg.lstsq(Ax, bx)[0]
        self.y = np.linalg.lstsq(Ay, by)[0]

    def get_X(self):
        print(self.x[self.nodes["SHOVEL"]], self.y[self.nodes["SHOVEL"]])
        if "X" in self.nodes:
            return self.x[self.nodes["X"]], self.y[self.nodes["X"]]
        return "bruh"


def part2(puzzle: str):
    coord_pattern = r"(\d+),(\d+)"
    disp_pattern = r"([+-]\d+),([+-]\d+)"
    locs = []
    froms = []
    tweens = []
    nodes = set()
    for line in puzzle.splitlines():
        if "is at" in line:
            x, y = map(int, re.search(coord_pattern, line).group(0).split(","))
            node = line.split(" ")[0]
            locs.append((node, x, y))
            nodes.add(node)
        elif "from" in line:
            disp_x, disp_y = map(int, re.search(disp_pattern, line).group(0).split(","))
            line = line.split(" ")
            src = line[-1]
            node = line[0]
            froms.append((node, disp_x, disp_y, src))
            nodes |= {node, src}
        else:
            # e.g. SHOVEL is between F and C
            line = line.split(" ")
            left = line[3]
            right = line[5]
            center = line[0]
            tweens.append((center, left, right))
            nodes |= {left, right, center}

    nodes = {
        node: i for i, node in enumerate(nodes)
    }  # each node's index will be its index in the matrix
    solver = Solver(nodes)

    # equations of the form: x_i = a and y_i = b
    for node, x, y in locs:
        solver.add_point(node, x, y)

    # equations of the form: x_i - x_j = a, y_i - y_j = b
    for node, dx, dy, src in froms:
        solver.add_displacement(node, dx, dy, src)

    # equations of the form: x_i = (x_j + x_k)/2, y_i = (y_j + y_k)/2
    for center, e1, e2 in tweens:
        solver.add_between(center, e1, e2)

    solver.solve()
    return solver.get_X()


def main():
    with open(f"../data/{day}/sample.txt", "r") as f:
        sample = f.read().strip()
    with open(f"../data/{day}/input.txt", "r") as f:
        input = f.read().strip()

    print(f"{'='*60}")
    print("Part 1")
    if SAMPLE:
        print(f"Part 1, Sample input: {part1(sample)}")
    if PUZZLE:
        print(f"Part 1, Puzzle input: {part1(input)}")

    print(f"{'='*60}")
    print("Part 2")
    if SAMPLE:
        print(f"Part 2, Sample input: {part2(sample)}")
    if PUZZLE:
        print(f"Part 2, Puzzle input: {part2(input)}")


if __name__ == "__main__":
    main()
