import os
from math import isqrt

day = os.path.basename(__file__).split(".")[0]

SAMPLE = True
PUZZLE = True


def part1(puzzle: str):
    lines = puzzle.splitlines()
    seed = lines[0].split(" ")[-1]
    pass_start = int(lines[1].split(" ")[-1])
    pass_len = int(lines[2].split(" ")[-1])
    pass_end = pass_start + pass_len

    its = 0
    while len(seed) < pass_end:
        seed += seed[its : 2 * its + 1][::-1]
        its += 1

    return seed[pass_start - 1 : pass_end - 1]


def part2(puzzle: str):
    lines = puzzle.splitlines()
    seed = lines[0].split(" ")[-1]
    pass_start = int(lines[1].split(" ")[-1]) + 100000000000000
    pass_len = int(lines[2].split(" ")[-1])
    pass_end = pass_start + pass_len

    s_n = lambda n: n * (n + 1) // 2

    def find(i):
        # base case
        # print(i)
        if i <= len(seed):
            return seed[i - 1]  # map char i to index i - 1

        # find what group the character is in
        pos = i - len(seed)

        # find the smallest N that satisfies N(N + 1)/2 >= pos
        N = (-1 + isqrt(1 + 8 * pos)) // 2
        # isqrt floors to lower integer, so increment if need be
        if pos > s_n(N):
            N += 1

        if N == 1:
            return find(pos)
        # N = 1 has 1 char
        # N = 2 has 2 chars
        # N = 3 has 3 chars
        # etc...
        # which char in group N does i belong to?
        # Step 4:
        # abcde|a|cb|edc
        #    ^^ ^ ^      vvvv
        # abcde|a|cb|edc|caed
        # in this case, caed is Group N = 4
        # d = s_n(4) - 10 = 0th pos in that group (from right to left)
        loc = s_n(N) - pos

        # offset = s_n(N - 2) + len(seed)

        # 1 + loc + L + s_n(N-1) - s_n(N - 2) - L
        # 1 + loc + s_n(N-1) - s_n(N-2) = 1 + loc + N - 1 = loc + N
        # prev_map = (1 + loc + len(seed) + s_n(N - 1)) - offset
        prev_map = loc + N
        return find(prev_map)

    res = ""
    for i in range(pass_start, pass_end):
        res += find(i)
    return res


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
