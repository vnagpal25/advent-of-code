import os

day = os.path.basename(__file__).split(".")[0]

SAMPLE = True
PUZZLE = True


def part1(puzzle: str):
    grid = [[char for char in line] for line in puzzle.splitlines()]

    # O(n^3) lmao
    count = 0
    for i, line in enumerate(grid):
        for l in range(len(line)):
            if line[l] == ".":
                continue
            for length in range(1, len(line) - l):

                if line[l + length] == ".":
                    continue

                # now we have a segment from left to right
                # now we need to check for a segment below
                if (
                    i + length < len(grid)
                    and grid[i + length][l] == "#"
                    and grid[i + length][l + length] == "#"
                ):
                    count += 1

    return count


def part2(puzzle: str):
    grid = [[char for char in line] for line in puzzle.splitlines()]

    # O(n^3) lmao
    count = 0
    for i, line in enumerate(grid):
        for l in range(len(line)):
            if line[l] == ".":
                continue
            for length in range(len(grid)):
                # max horizontal length l  can be broken down into vert, l - vert
                # for checking roatated squares
                for vertical in range(length):
                    horizontal = length - vertical
                    # coords: (i, l), (i + vertical, l + horizontal)
                    # (i + vertical + horizontal, l + horizontal - vertical)
                    # (i + horiztonal, l - vertical)
                    if (i + vertical + horizontal) >= len(grid):
                        continue

                    if (l + horizontal) >= len(grid) or (l - vertical) < 0:
                        continue

                    if (
                        grid[i][l] == "#"
                        and grid[i + vertical][l + horizontal] == "#"
                        and grid[i + vertical + horizontal][l + horizontal - vertical]
                        == "#"
                        and grid[i + horizontal][l - vertical] == "#"
                    ):
                        count += 1

    return count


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
