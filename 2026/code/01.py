import os
import heapq

day = os.path.basename(__file__).split(".")[0]

SAMPLE = True
PUZZLE = True


class MaxHeapNode(object):
    def __init__(self, key: int, val: int = 0):
        self.key = key
        self.val = val

    def __repr__(self):
        return str(self.key)

    def __lt__(self, other):
        # ordering in decreasing order
        return self.val > other.val

    def __mul__(self, other):
        return MaxHeapNode(self.key * other.key)


class MinHeapNode(object):
    def __init__(self, key: int, val: int = 0):
        self.key = key
        self.val = val

    def __repr__(self):
        return str(self.key)

    def __lt__(self, other):
        # ordering in increasing order
        return self.val < other.val

    def __mul__(self, other):
        return MaxHeapNode(self.key * other.key)


def part1(puzzle: str):
    # counter of all number in list
    map_ = {}
    for num in puzzle.splitlines():
        num = int(num)
        map_[num] = map_.get(num, 0) + 1

    # construct k-v pairs and heapify so top of heap points to the number that showed up the most (maxheap)
    pairs = [MaxHeapNode(k, v) for k, v in map_.items()]
    heapq.heapify(pairs)  # O(n) time complexity

    # 3 O(logn) calls for top 3 numbers
    top_3 = [heapq.heappop(pairs) for _ in range(3)]
    val = top_3[0] * top_3[1] * top_3[2]
    return val


def part2(puzzle: str):
    # counter of all number in list
    map_ = {}
    for num in puzzle.splitlines():
        num = int(num)
        map_[num] = map_.get(num, 0) + 1

    # construct k-v pairs and heapify so top of heap points to the number that showed up the most (maxheap)
    pairs = [MinHeapNode(k, v) for k, v in map_.items()]
    heapq.heapify(pairs)  # O(n) time complexity

    # 3 O(logn) calls for top 3 numbers
    bottom_3 = [heapq.heappop(pairs) for _ in range(3)]
    val = bottom_3[0] * bottom_3[1] * bottom_3[2]
    return val


def main():
    with open(f"../data/{day}/sample.txt", "r") as f:
        sample = f.read().strip()
    with open(f"../data/{day}/input.txt", "r") as f:
        input = f.read().strip()

    print(f"{'='*60}")
    print("Part 1")
    if SAMPLE:
        print(part1(sample))
    if PUZZLE:
        print(part1(input))

    print(f"{'='*60}")
    print("Part 2")
    if SAMPLE:
        print(part2(sample))
    if PUZZLE:
        print(part2(input))


if __name__ == "__main__":
    main()
