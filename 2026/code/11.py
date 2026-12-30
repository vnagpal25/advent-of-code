import os
from collections import deque
import inspect
import pdb

day = os.path.basename(__file__).split(".")[0]

SAMPLE = True
PUZZLE = True


def get_arg(arg: str, acc: int):
    if arg[0] == "-" or arg.isdigit():
        return int(arg)
    return acc


class Comparator:
    def __init__(self, comp=None, thresh=None):
        self.comp = comp
        self.thresh = thresh

    # functor call operator
    def __call__(self, arg):
        if self.comp == ">":
            return arg > self.thresh
        elif self.comp == "<":
            return arg < self.thresh
        return True  # true for all inputs

    def get_true_interval(self):
        if self.comp == ">":
            return self.thresh + 1, float("inf")
        elif self.comp == "<":
            return float("-inf"), self.thresh - 1
        return float("-inf"), float("inf")  # true for all inputs

    def get_false_interval(self):
        if self.comp == ">":
            return float("-inf"), self.thresh  # <= thresh
        elif self.comp == "<":
            return self.thresh, float("inf")  # >= thresh
        return float("inf"), float("-inf")  # false for all inputs


class ReverseOperation:
    def __init__(self, op, offset):
        self.op = op
        self.offset = int(offset)

    def __call__(self, output):
        if self.op == "+":
            return output - self.offset
        return self.offset - output

    def get_interval(self, lo, hi):
        # addition operation just shifts intervals
        if self.op == "+":
            return self.__call__(lo), self.__call__(hi)
        # subtraciton operation shifts and flips intervals
        return self.__call__(hi), self.__call__(lo)


def compare(acc, comp, arg):
    if comp == ">":
        return acc > arg
    return acc < arg


def compute(arg1, op, arg2):
    if op == "+":
        return arg1 + arg2
    return arg1 - arg2


def reverse_compute(op, arg1, arg2):
    if op == "+":
        return lambda out: out - int(arg2)
    return lambda out: int(arg1) - out


def part1(puzzle: str):

    acc = 410
    for line in puzzle.splitlines():
        # acc = acc + 48 if acc < 460
        tokens = line.split()
        arg1 = get_arg(tokens[2], acc)

        op = tokens[3]
        arg2 = get_arg(tokens[4], acc)

        if len(tokens) > 5:
            comp = tokens[7]
            arg3 = get_arg(tokens[8], acc)
            if not compare(acc, comp, arg3):
                continue

        acc = compute(arg1, op, arg2)

    return acc


def part2_slow(puzzle: str):
    operations = []
    for line in puzzle.splitlines():
        # acc = acc + 48 if acc < 460
        tokens = line.split()

        # initialize comparator
        comparator = Comparator()
        if len(tokens) > 5:
            comp = tokens[7]  # > or <
            thresh = int(tokens[8])
            comparator = Comparator(comp, thresh)

        op = tokens[3]
        offset = int(tokens[4]) if op == "+" else int(tokens[2])
        reverse = ReverseOperation(op, offset)
        operations.append((reverse, comparator))

    stack = [(2026, len(operations) - 1)]
    sols = set()
    while stack:
        out_, step = stack.pop()
        _, reverse, comp = operations[step]

        ins = []
        # operation can only be reversed if it has no comparator
        # or if the reversed passes the comparator
        if not comp or comp(reverse(out_)):
            ins.append(reverse(out_))

        # the operation can only be skipped if it has a comparator and
        # the unchanged output fails the comparator
        if comp and not comp(out_):
            ins.append(out_)

        if step == 0:
            # invert last operation
            sols.update(ins)
            print(len(sols))
            continue

        # directly previous operation did not have a comparator, so it is the only predecessor
        for in_ in ins:
            stack.append((in_, step - 1))
    print(sols)
    return len(sols)


def part2(puzzle: str):
    # From my understanding, we now need to find all possible integer inputs that
    # output 2026
    # each operation is deterministic
    # idea: start from the end and work backwards
    # keep a track of which operation needs to be reversed and what its output is
    # in a queue, whenever we reverse operation 0, add the reversed input to the solution set

    operations = []
    for line in puzzle.splitlines():
        # acc = acc + 48 if acc < 460
        tokens = line.split()

        # initialize comparator
        comparator = Comparator()
        if len(tokens) > 5:
            comp = tokens[7]  # > or <
            thresh = int(tokens[8])
            comparator = Comparator(comp, thresh)

        op = tokens[3]
        offset = int(tokens[4]) if op == "+" else int(tokens[2])
        reverse = ReverseOperation(op, offset)
        operations.append((reverse, comparator))

    # next idea because stack is growing huge
    # the solution space will consist of multiple consecutive numbers (ranges)
    # instead of going through the complete reverse computation for 2026 at a time
    # let's go level by level and keep track of what outputs we need to produce in the form of ranges
    # the initial output will be (2026, 2026)

    outs = [(2026, 2026)]
    # reconstruct all possible inputs as ranges by iterating over each operation one at a time

    # less than comparator example
    # acc = acc + 10 if acc < 100, wanting any output from 105 to 120 (105, 120)
    # valid inputs are (95, 99) for reversible outputs and (105, 120) for skippable outputs
    # Let's first consider how to reconstruct the inputs where the instruction can run
    # in this case, we want to find the largest and smallest inputs that will produce a legal output
    # 105 <= max + 10 <= 120 --> 95 <= max <= 110 (95, 110)--> intersect with (-inf, 99) for comparator --> (95, 99) --> BOOOM

    # Let's now consider how to reconstruct the inputs where the instruction can be skipped
    # the largest possible set of inputs that can produce exactly the outputs is just the outputs, so start with (105, 120)
    # take the intersection of it with the opposite of the comparator (101, inf) --> (105, 120) --> BOOM

    for i, operation in enumerate(operations[::-1]):
        reverse, comp = operation
        # construct all possible ins
        ins = []
        for lo, hi in outs:
            # operation can either be ran or be skipped
            # 1. Operation is ran
            lo_in, hi_in = reverse.get_interval(lo, hi)

            # comparator must be true for this inputs
            comp_true_interval = comp.get_true_interval()
            # print(lo_in, hi_in, comp_true_interval)
            lo_in = max(lo_in, comp_true_interval[0])
            hi_in = min(hi_in, comp_true_interval[1])

            if lo_in <= hi_in:
                ins.append((lo_in, hi_in))

            # 2. Operation is skipped
            lo_in, hi_in = lo, hi
            comp_false_interval = comp.get_false_interval()
            # print(lo_in, hi_in, comp_false_interval)
            lo_in = max(lo_in, comp_false_interval[0])
            hi_in = min(hi_in, comp_false_interval[1])
            if lo_in <= hi_in:
                ins.append((lo_in, hi_in))
        ins.sort()

        # merge intervals
        outs = []
        for lo, hi in ins:
            if not outs:
                outs.append((lo, hi))
                continue

            p_lo, p_hi = outs[-1]

            # merge or append
            if p_hi + 1 == lo:
                outs[-1] = (p_lo, hi)
            else:
                outs.append((lo, hi))

    # final version of outs will contain the inputs to the first operation
    print(
        f"# Num intervals: {len(outs)}, # Average length: {sum(hi - lo + 1 for lo, hi in outs)/ len(outs)}"
    )
    return sum(hi - lo + 1 for lo, hi in outs)


def main():  #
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
