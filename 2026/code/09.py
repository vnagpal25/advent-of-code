import os
from collections import deque
from enum import Enum

day = os.path.basename(__file__).split(".")[0]

SAMPLE = True
PUZZLE = True

# Up, Left, Down, Right
DIRS = [(-1, 0), (0, -1), (1, 0), (0, 1)]

TRACES = [
    {"F", "|", "7"},  # if my upper neighbor looks like this, then its a trace
    {"F", "-", "L"},  # likewise for my left neighbor
    {"L", "|", "J"},  # likewise for my lower neighbor
    {"7", "-", "J"},  # likewise for my right neighbor
]


class Status(Enum):
    DAMAGED = 0
    TRACE = 1
    BLOCKED = 2


def adjacent(r, c):
    return [(r + dr, c + dc) for dr, dc in DIRS]


def neighbor_statuses(grid, r, c):
    # what do (i, j)'s neighbors look like
    statuses = []
    for i, (nr, nc) in enumerate(adjacent(r, c)):
        # out of bounds
        if not (0 <= nr < len(grid) and 0 <= nc < len(grid[nr])):
            statuses.append(Status.BLOCKED)
        elif grid[nr][nc] == ".":
            statuses.append(Status.DAMAGED)
        elif grid[nr][nc] in TRACES[i]:
            statuses.append(Status.TRACE)
        else:
            statuses.append(Status.BLOCKED)

    return statuses


def makes_loop(grid, nsr, nsc, ner, nec, dr, dc):
    num_traces = 2  # we start at two instead of 1 because, the cell between the two cells would also connect them
    while (nsr, nsc) != (ner, nec):
        num_traces += 1

        match (dr, dc, grid[nsr][nsc]):
            # the current piece has an exit pointing up and we didn't come from above
            case (dir_r, _, "|" | "L" | "J") if dir_r != 1:
                dr, dc = -1, 0
                nsr -= 1  # we go up
            # points down and we didn't come from below
            case (dir_r, _, "|" | "F" | "7") if dir_r != -1:
                dr, dc = 1, 0
                nsr += 1  # we go down
            # points left and we didn't come from the left
            case (_, dir_c, "-" | "7" | "J") if dir_c != 1:
                dr, dc = 0, -1
                nsc -= 1  # we go left
            # points right and we didn't come from the right
            case (_, dir_c, "-" | "F" | "L") if dir_c != -1:
                dr, dc = 0, 1
                nsc += 1  # we go right
            case _:
                # trace doesn't continue
                break

    # in the end all non # tiles should be traces
    max_traces = sum(1 for line in grid for char in line if char != "#")

    # premature loop if we end up in the same place and if we still have empty spots to fill in the grid
    return (nsr, nsc) == (ner, nec) and num_traces < max_traces


def deduce_constrained_traces(grid, part2=False):
    visited = set()
    queue = deque(
        [
            (i, j)
            for i, line in enumerate(grid)
            for j, char in enumerate(line)
            if char == "."
        ]
    )

    while queue:
        r, c = queue.popleft()
        if (r, c) in visited:
            continue
        visited.add((r, c))
        # figure out if and where you are blocked
        # leftmost column or left is an obstacle(blocked on the left)
        neighbors = neighbor_statuses(grid, r, c)  # UP, LEFT, DOWN, RIGHT
        if part2:
            # we want to see if following a certain adjacent trace chain next to us will lead us to an adjacent cell
            # if so, we need to place a block on that adjacent cell (because we never want to go in that direction)
            for i, status in enumerate(neighbors):
                if status != Status.TRACE:
                    continue

                dr, dc = DIRS[i]
                nsr, nsc = r + dr, c + dc  # where the neighbor is
                for adj_i, (er, ec) in enumerate(DIRS):
                    # only want to consider the other 3 neighbors and only when the other neighbor is unblocked
                    if adj_i == i or neighbors[adj_i] == Status.BLOCKED:
                        continue
                    ner, nec = r + er, c + ec
                    if makes_loop(grid, nsr, nsc, ner, nec, dr, dc):
                        neighbors[adj_i] = Status.BLOCKED

        match neighbors:
            case [Status.BLOCKED, Status.BLOCKED, _, _] | [
                _,
                _,
                Status.TRACE,
                Status.TRACE,
            ]:
                grid[r][c] = "F"
            case [_, Status.BLOCKED, Status.BLOCKED, _] | [
                Status.TRACE,
                _,
                _,
                Status.TRACE,
            ]:
                grid[r][c] = "L"
            case [Status.BLOCKED, _, _, Status.BLOCKED] | [
                _,
                Status.TRACE,
                Status.TRACE,
                _,
            ]:
                grid[r][c] = "7"
            case [_, _, Status.BLOCKED, Status.BLOCKED] | [
                Status.TRACE,
                Status.TRACE,
                _,
                _,
            ]:
                grid[r][c] = "J"
            case [_, Status.BLOCKED, _, Status.BLOCKED] | [
                Status.TRACE,
                _,
                Status.TRACE,
                _,
            ]:
                grid[r][c] = "|"
            case [Status.BLOCKED, _, Status.BLOCKED, _] | [
                _,
                Status.TRACE,
                _,
                Status.TRACE,
            ]:
                grid[r][c] = "-"

        for nr, nc in adjacent(r, c):
            if (
                0 <= nr < len(grid)
                and 0 <= nc < len(grid[nr])
                and grid[nr][nc] == "."
                and (nr, nc) not in visited
            ):
                queue.append((nr, nc))


def cost(grid):
    costs = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}
    total = 0
    for i, line in enumerate(grid):
        for j, char in enumerate(line):
            if char not in costs:
                continue
            position_factor = 1 + i + j * 1000
            total += costs[char] * position_factor

    return total


def part1(puzzle: str):
    grid = [list(line) for line in puzzle.splitlines()]

    # can we do a BFS fill from any damaged tile and fill in something for a spot that we get stuck in
    num_empty = float("inf")

    # while num empty is decreasing, replace damaged pieces
    while num_empty > sum(1 if char == "." else 0 for line in grid for char in line):
        num_empty = sum(1 if char == "." else 0 for line in grid for char in line)
        deduce_constrained_traces(grid)

    return cost(grid)


def part2(puzzle: str):
    grid = [list(line) for line in puzzle.splitlines()]

    # can we do a BFS fill from any damaged tile and fill in something for a spot that we get stuck in
    num_empty = float("inf")

    # while num empty is decreasing, replace damaged pieces
    while num_empty > sum(1 if char == "." else 0 for line in grid for char in line):
        num_empty = sum(1 if char == "." else 0 for line in grid for char in line)
        deduce_constrained_traces(grid, part2=True)

    return cost(grid)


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
