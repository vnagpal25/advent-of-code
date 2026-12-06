import os
from collections import deque

day = os.path.basename(__file__).split(".")[0]

SAMPLE = True
PUZZLE = True


def part1(puzzle: str):
    tokens = [token[1:-1] for token in puzzle.split(" ")]

    queue = deque([("0", 0)])  # (value and buttons pressed)
    uniq = set()

    while queue:
        val, length = queue.popleft()
        uniq.add(int(val))
        if length == 3:  # at max 3 presses
            continue

        for token in tokens:
            if token.isdigit():
                if val == "0":
                    new_val = token
                else:
                    new_val = val + token
            elif token[0] == "*":
                new_val = str(int(val) * int(token[1:]))
            elif token[0] == "/":
                new_val = str(int(val) // int(token[1:]))
            elif "->" in token:
                src, dest = token.split("->")
                new_val = "".join([char if char != src else dest for char in val])
            elif token == "oct":
                new_val = oct(int(val))[2:]
            elif token == "bksp" and len(val) > 1:
                new_val = val[:-1]

            queue.append((new_val, length + 1))

    return sum(uniq)


def part2(puzzle: str):
    tokens = [token[1:-1] for token in puzzle.split(" ")]

    queue = deque(["0"])  # (value and buttons pressed)
    uniq = set()

    while queue:
        val = queue.popleft()
        uniq.add(int(val))

        for token in tokens:
            if token.isdigit():
                if val == "0":
                    new_val = token
                else:
                    new_val = val + token
            elif token[0] == "*":
                new_val = str(int(val) * int(token[1:]))
            elif token[0] == "/":
                new_val = str(int(val) // int(token[1:]))
            elif "->" in token:
                src, dest = token.split("->")
                new_val = "".join([char if char != src else dest for char in val])
            elif token == "oct":
                new_val = oct(int(val))[2:]
            elif token == "bksp" and len(val) > 1:
                new_val = val[:-1]

            if int(new_val) not in uniq and len(new_val) <= 4:
                queue.append(new_val)

    return sum(uniq)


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
