import os
from collections import defaultdict, deque
from functools import cache

day = os.path.basename(__file__).split(".")[0]

SAMPLE = False


def part1(puzzle: str):
    graph = defaultdict(list)

    for line in puzzle.splitlines():
        node, neighbors = line.split("-")
        neighbors = neighbors.split(",")

        for neighbor in neighbors:
            graph[node].append(neighbor)
            graph[neighbor].append(node)

    # hypothesis, "middle node" is the one that has the least distance from any given node
    def bfs(start, min_max_dist):
        queue = deque([(start, 0)])
        visited = set()
        max_dist = 0
        while queue:
            node, length = queue.popleft()
            if node in visited:
                continue
            visited.add(node)

            if min_max_dist and length >= min_max_dist:
                return length
            max_dist = max(max_dist, length)
            for neighbor in graph[node]:
                if neighbor in visited:
                    continue

                queue.append((neighbor, length + 1))

        return max_dist

    min_max_dist = None
    min_node = None
    for node in graph:
        max_dist = bfs(node, min_max_dist)
        if not min_max_dist or max_dist < min_max_dist:
            min_max_dist = max_dist
            min_node = node

    return min_node


def part2(puzzle: str):
    graph = defaultdict(list)

    for line in puzzle.splitlines():
        node, neighbors = line.split("-")
        neighbors = neighbors.split(",")

        for neighbor in neighbors:
            graph[node].append(neighbor)
            graph[neighbor].append(node)
    # for sample
    # reverse = {(11, 20): "1", (10, 22): "2", (12, 20): "3"}
    corners = [node for node, neighbors in graph.items() if len(neighbors) == 2]

    pinned = {}
    if SAMPLE:
        pinned = {"1": (11, 20), "2": (10, 22), "3": (12, 20)}
    else:
        pinned = {"1": (47, 30), "2": (29, 59), "3": (56, 35)}

    @cache
    def bfs_distances(src):
        # return distances from src to all nodes using bfs
        distances = {}
        queue = deque([(src, 0)])
        while queue:
            node, length = queue.popleft()

            # don't recalculate
            if node in distances:
                continue
            distances[node] = length

            for n in graph[node]:
                if n in distances:
                    continue
                queue.append((n, length + 1))

        return distances

    def get_distance(src, dst):
        return bfs_distances(src)[dst]

    # we will rely upon the manhattan distance invariant to determine the
    # top left (TL) and top right corners (TR) (note that we could choose any two corners, so WLOG)
    # namely, the manhattan distance from TL to any (x, y) and TR to any (x, y) is
    # d(TL, (x, y)) = (x - x_tl) + (y - y_tl) and d(TR, (x, y)) = (x_tr - x, y - y_tr)
    # so x_tl + y_tl = x + y - d(TL, (x, y)) for ALL (x, y)
    # and x_tr - y_tr = x - y + d(TL, (x, y)) for ALL (x, y)

    # we will use the fixed points we are given to determine which node is the corner

    tl = None
    for corner in corners:
        invariant = {
            x + y - get_distance(corner, target) for target, (x, y) in pinned.items()
        }

        if len(invariant) == 1:
            tl = corner
            break

    tr = None
    for corner in corners:
        invariant = {
            x - y + get_distance(corner, target) for target, (x, y) in pinned.items()
        }

        if len(invariant) == 1:
            tr = corner
            break

    # now that we know which two nodes are corner nodes, we solve for their coordinates
    # few key pieces of information
    # y_tl = y_tr
    # so, we pick one node from pinned, let's say 1
    # x_tl + y_tl = x + y - d(tl, (x, y))
    # x_tr - y_tr = x - y + d(tr, (x, y))
    # substituting y_tl = y_tr and adding, we get:
    # x_tl + x_tr = 2x - d(tl, (x, y)) + d(tr, (x, y)) -- (1)
    # we know the distance from tl to tr is just x_tr - x_tl = d(tl, tr) -- (2)
    # so, we can add and simplify (1) and (2)
    # x_tr = x + 0.5 (d(tl, tr) + d(tr, (x, y) - d(tl, (x, y)))
    # x_tl = x_tr - d(tl, tr)

    # solving for y_tl = y_tr
    # y_tl = x + y - d(tl, (x, y)) - x_tl

    top_span = get_distance(tl, tr)  # d(tl, tr) = x_tr - x_tl
    p_x, p_y = pinned["1"]
    top_right_to_pinned = get_distance(tr, "1")
    top_left_to_pinned = get_distance(tl, "1")
    x_tr = p_x + (top_span + top_right_to_pinned - top_left_to_pinned) // 2
    x_tl = x_tr - top_span
    y_tl = p_x + p_y - top_left_to_pinned - x_tl
    y_tr = y_tl

    # now that we have coordinates for the top two corners
    # we can manipulate the same relations find the coordinates for the special node
    if SAMPLE:
        special = "7"
    else:
        special = "2026"

    # (x - x_tl) + (y - y_tl) = d(tl, (x, y))
    # (x_tr - x) + (y - y_tr) = d(tr, (x, y))
    # now, we have two unknowns x and y with 2 equations
    # solving, we get the following
    top_left_to_special = get_distance(tl, special)
    top_right_to_special = get_distance(tr, special)

    x = (
        (x_tl + x_tr) + (y_tl - y_tr) + top_left_to_special - top_right_to_special
    ) // 2
    y = (
        (x_tl - x_tr) + (y_tl + y_tr) + top_left_to_special + top_right_to_special
    ) // 2

    return x, y


def main():
    with open(f"../data/{day}/sample.txt", "r") as f:
        sample = f.read().strip()
    with open(f"../data/{day}/input.txt", "r") as f:
        input = f.read().strip()

    print(f"{'='*60}")
    print("Part 1")
    if SAMPLE:
        print(f"Part 1, Sample input: {part1(sample)}")
    else:
        print(f"Part 1, Puzzle input: {part1(input)}")

    print(f"{'='*60}")
    print("Part 2")
    if SAMPLE:
        print(f"Part 2, Sample input: {part2(sample)}")
    else:
        print(f"Part 2, Puzzle input: {part2(input)}")


if __name__ == "__main__":
    main()
