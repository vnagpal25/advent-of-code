import os

day = os.path.basename(__file__).split(".")[0]

SAMPLE = True
PUZZLE = True


def check_pattern(pattern, length):
    instruction = ["?"] * length
    for i in range(0, len(pattern), length):
        for ind in range(length):
            if i + ind >= len(pattern):
                return True

            # blank instruction char, assign
            if instruction[ind] == "?" and pattern[i + ind] != "?":
                instruction[ind] = pattern[i + ind]
            # pattern with illegible character, can be assigned whatever we have
            elif pattern[i + ind] == "?":
                continue
            # pattern has legible char, must match what we previously set
            elif instruction[ind] != pattern[i + ind]:
                return False
    return True


def part1(puzzle: str):
    # idea: try all instruction lengths starting from one and see which one works
    # for len 1 ?rv becomes ?, r, v -> pass on the first iteration because ? can be anything, then set instr to r, which fails cuz next one is v
    # for len 2 ?rv becomes ?r, v? -> set second char of instr to be r on first iteration and first char of instr to be v on second iteration --> works
    total = 0
    for pattern in puzzle.splitlines():
        for length in range(1, len(pattern) + 1):

            # iterate over the pattern in chunks of length
            if check_pattern(pattern, length):
                total += length
                break

    return total


def part2(puzzle: str):
    puzzle = "".join(puzzle.splitlines())
    for length in range(1, len(puzzle) + 1):
        if check_pattern(puzzle, length):
            return length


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
