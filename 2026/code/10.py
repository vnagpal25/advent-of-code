import os
from functools import reduce
from collections import deque
import heapq

day = os.path.basename(__file__).split(".")[0]

SAMPLE = True
PUZZLE = True

DIRS = [(-1, 0), (0, -1), (1, 0), (0, 1)]


def adjacent(r, c):
    return [(r + dr, c + dc) for dr, dc in DIRS]


# using BFS
def part1_bfs(puzzle: str):
    regions = puzzle.split("\n\n")

    def bfs(grid, robots):
        for i, j in robots:
            queue = deque([(i, j, 0)])
            visited = set()

            while queue:
                curr_i, curr_j, length = queue.popleft()
                if (curr_i, curr_j) in visited:
                    continue

                visited.add((curr_i, curr_j))

                if grid[curr_i][curr_j] == "S":
                    # goal reached
                    robots[(i, j)] = length
                    break

                for ni, nj in adjacent(curr_i, curr_j):
                    if (
                        ni < 0
                        or ni >= len(grid)
                        or nj < 0
                        or nj >= len(grid[ni])  # ^^ out of bounds
                        or (ni, nj) in visited  # previously visited
                        or grid[ni][nj] == "#"  # wall
                    ):
                        continue
                    queue.append((ni, nj, length + 1))

    res = 1
    for region in regions:
        grid = [list(line) for line in region.splitlines()]

        robots = {
            (i, j): float("inf")
            for i, line in enumerate(grid)
            for j, char in enumerate(line)
            if char == "@"
        }
        bfs(grid, robots)
        res *= reduce(lambda x, y: x + y, robots.values())

    return res


def bfs_hn(grid, start):
    h_n = {}
    queue = deque([(start, 0)])
    while queue:
        (i, j), dist = queue.popleft()
        if (i, j) in h_n:
            continue
        h_n[(i, j)] = dist

        for ni, nj in adjacent(i, j):
            if (
                ni < 0
                or ni >= len(grid)
                or nj < 0
                or nj >= len(grid[ni])  # ^^ out of bounds
                or (ni, nj) in h_n  # previously visited
                or grid[ni][nj] == "#"  # wall
            ):
                continue

            queue.append(((ni, nj), dist + 1))
    return h_n


# using A*
def part1(puzzle: str):
    regions = puzzle.split("\n\n")

    def a_star(grid, start, h_n):
        # each node consists of f = g + h (distance travelled + estimated remaining)
        # our starting node is start, f = h because g = 0
        queue = [(h_n[start], 0, start)]
        visited = set()
        while queue:
            _, g, (i, j) = heapq.heappop(queue)

            # goal found
            if grid[i][j] == "S":
                return g

            # mark as visited
            if (i, j) in visited:
                continue
            visited.add((i, j))

            for ni, nj in adjacent(i, j):
                if (
                    ni < 0
                    or ni >= len(grid)
                    or nj < 0
                    or nj >= len(grid[ni])  # ^^ out of bounds
                    or (ni, nj) in visited  # previously visited
                    or grid[ni][nj] == "#"  # wall
                ):
                    continue

                new_g = g + 1
                new_f = new_g + h_n[(ni, nj)]  # g + h
                heapq.heappush(queue, (new_f, new_g, (ni, nj)))

    total = 1
    for region in regions:
        grid = [list(line) for line in region.splitlines()]

        # from each goal we want to populate the grid with distances
        # this will serve as our heuristic h(node)

        goals = [
            (i, j)
            for i, line in enumerate(grid)
            for j, char in enumerate(line)
            if char == "S"
        ]

        bots = [
            (i, j)
            for i, line in enumerate(grid)
            for j, char in enumerate(line)
            if char == "@"
        ]

        h_n = {}
        for goal in goals:
            h_n |= bfs_hn(grid, goal)

        # now that our heuristic is set up, we actually need to set up our A*
        res = 0
        for bot in bots:
            res += a_star(grid, bot, h_n)

        total *= res
    return total


def part2(puzzle: str):
    # now we need to consider each robot moving in lockstep
    # it is possible for us to use BFS here as well but the search space will be huge
    # we can instead choose A* (f(node) = g(node) + h(node)), where g(node) is the number of steps taken
    # h(node) distance from goal to that square (admissible heuristic guarantees that searched path will be shortest)

    def a_star(grid, bots, h_n):
        # 1. each robots position as an array of (i, j)
        # 2. number of steps taken (same g for all robots)
        # 3. f amongst all robots (store max f as first in tuple so heapq can pop off min one)
        # now that our heuristic is set up, we actually need to set up our A*

        # each node consists of f = g + h (distance travelled + estimated remaining)
        # our starting node is start, f = h because g = 0
        h_ns = [h_n[bot] for bot in bots]

        # starting f is max of h_ns because we are at least as far away from a complete goal state as the furthest robot from its individual goal
        queue = [(max(h_ns), 0, tuple(bots))]
        visited = set()
        while queue:
            _, g, positions = heapq.heappop(queue)

            # goal found
            if all(grid[i][j] == "S" for i, j in positions):
                return g

            # mark as visited
            if positions in visited:
                continue
            visited.add(positions)

            for di, dj in [(0, -1), (0, 1), (1, 0), (-1, 0)]:
                new_g = g + 1
                new_positions = []
                max_f = float("-inf")
                moved = False
                for i, j in positions:
                    # not blocked
                    ni, nj = i + di, j + dj
                    if grid[ni][nj] != "#":
                        moved = True
                    else:
                        ni, nj = i, j

                    max_f = max(max_f, new_g + h_n[(ni, nj)])
                    new_positions.append((ni, nj))

                new_positions = tuple(new_positions)

                # if all robots remained stationary or if we visited that configuration then we skip it
                if not moved or new_positions in visited:
                    continue

                heapq.heappush(queue, (max_f, new_g, new_positions))

    regions = puzzle.split("\n\n")
    total = 1
    for region in regions:
        grid = [list(line) for line in region.splitlines()]

        # from each goal we want to populate the grid with distances
        # this will serve as our heuristic h(node)

        goals = [
            (i, j)
            for i, line in enumerate(grid)
            for j, char in enumerate(line)
            if char == "S"
        ]
        bots = [
            (i, j)
            for i, line in enumerate(grid)
            for j, char in enumerate(line)
            if char == "@"
        ]
        h_n = {}

        # construct our heuristic mapping, smallest number of steps for each robot to the goal
        # the steps for all of our robots will be limited by the robot that is furthest away
        # so we construct a minheap priority queue based on max(f(robot) for robot in section)
        for goal in goals:
            h_n |= bfs_hn(grid, goal)

        steps = a_star(grid, bots, h_n)
        total *= steps

    return total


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
