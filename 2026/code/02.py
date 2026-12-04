import os

day = os.path.basename(__file__).split(".")[0]

SAMPLE = True
PUZZLE = True


waypoints = ["r", "o", "y", "g", "b", "v"]
# (s, e) : dist
distances = {}
for i, s in enumerate(waypoints):
    for j, e in enumerate(waypoints):
        if j > i:
            distances[(s, e)] = j - i
        else:
            distances[(s, e)] = 6 - (i - j)


def part1(puzzle: str):

    curr = 0
    for instr in puzzle:
        # calculate
        delta = distances[(waypoints[curr % 6], instr)]
        curr += delta

    return curr


def part2(puzzle: str):
    instr_counts = {}
    for instr in puzzle:
        instr_counts[instr] = instr_counts.get(instr, 0) + 1

    curr = 0
    for _ in puzzle:
        # walk backwards from the current waypoint and see if we an instruction left, apply the first one we have
        i = 0
        curr_char = waypoints[curr % 6]
        while True:

            back_char = waypoints[(curr - i) % 6]
            if back_char in instr_counts and instr_counts[back_char] > 0:
                # apply the instruction
                curr += distances[(curr_char, back_char)]

                # decrement instr count
                instr_counts[back_char] -= 1
                break
            i += 1
    return curr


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
