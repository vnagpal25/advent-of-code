import os
import re
from collections import deque
import heapq

day = os.path.basename(__file__).split(".")[0]

SAMPLE = True
PUZZLE = True


name_pattern = r'"(.)"'  # Room "t":


def adjacent(r, c):
    return [(r + dr, c + dc) for dr, dc in [(-1, 0), (0, -1), (1, 0), (0, 1)]]


class RoomGraphManager:
    def __init__(self, puzzle):
        self.room_edges = {}  # dynamic state, updated after every expansion
        self.expansions = {}  # static state
        for room in puzzle.split("\n\n\n"):
            self.parse_room(room)

    def parse_room(self, room_string):
        name, recursive, mundane = room_string.split("\n\n")
        name = re.search(name_pattern, name).group(0)[1:-1]  # strip quotes
        mundane_room = RoomGraph(mundane.splitlines(), None, recursive=False)

        self.room_edges[name] = mundane_room.construct_six_tuple()
        self.expansions[name] = recursive.splitlines()

    def expand(self):
        # construct the room
        new_edges = {}
        for room_name, template in self.expansions.items():
            # create a new recursive room for each type
            expanded_room = RoomGraph(template, self.room_edges, recursive=True)

            # construct its six tuple using dijkstra
            new_edges[room_name] = expanded_room.construct_six_tuple()

        # update room edges for next level of recursion
        self.room_edges = new_edges

    def get_left_to_right_span(self):
        return self.room_edges["T"]["-"]


class RoomGraph:
    def __init__(self, layout, six_tuples=None, recursive=True):
        self.layout = layout
        self.recursive = recursive
        self.room_length = len(layout)
        self.doors = [
            (self.room_length // 2, 0),  # left
            (self.room_length // 2, self.room_length - 1),  # right
            (0, self.room_length // 2),  # up
            (self.room_length - 1, self.room_length // 2),  # down
        ]

        self.dirs = [(0, -1), (0, 1), (-1, 0), (1, 0)]
        self.six_tuple = None

        # all six tuples for every room from previous expansion
        self.previous_six_tuples = six_tuples

    def construct_six_tuple(self):
        if self.recursive:
            self.dijkstra()
        else:
            self.bfs()

        return self.six_tuple

    def bfs(self):
        # the tuple will actually be a dictionary
        self.six_tuple = {}

        # (start coords), (curr coords), path length
        q = deque([((i, j), (i, j), 0) for i, j in self.doors])
        visited = {(i, j): set() for i, j in self.doors}
        while q:
            start, curr, len_ = q.popleft()
            # mark as visited
            if start in visited and curr in visited[start]:
                continue
            visited[start].add(curr)

            # fill in six tuple if another door is reached
            if start != curr and curr in self.doors:
                visited[curr].add(start)  # path is bidirectional
                self._add_path(start, curr, len_)
                continue
            # bfs fill into neighbors
            for ni, nj in adjacent(*curr):
                if (
                    ni < 0
                    or ni >= self.room_length
                    or nj < 0
                    or nj >= self.room_length  # ^^ out of bounds
                    or (ni, nj) in visited[start]  # previously visited
                    or self.layout[ni][nj] == "#"  # wall
                ):
                    continue
                q.append((start, (ni, nj), len_ + 1))

    def dijkstra(self):
        self.six_tuple = {}
        # in addition to the room, we need to keep track of what doorway we are standing in
        # left, right, up, down -> 0, 1, 2, 3
        pq = [(0, (i, j), (i, j), door) for door, (i, j) in enumerate(self.doors)]

        visited = {(i, j): set() for i, j in self.doors}

        while pq:
            len_, start, curr, door = heapq.heappop(pq)
            # TODO
            curr_room = self.layout[curr[0]][curr[1]]
            # mark as visited
            if door is None:
                print(start, curr, door)
            if start in visited and (curr, door) in visited[start]:
                continue
            # each visited state needs to also track the door we are standing
            visited[start].add((curr, door))
            if start != curr and curr in self.doors:
                final_door = self.doors.index(curr)
                final_dir = self.dirs[final_door]

                connector, possible = self._possible_to_walk(
                    curr_room, door, *final_dir
                )
                if possible:
                    visited[curr].add((start, None))
                    self._add_path(
                        start,
                        curr,
                        len_ + self.previous_six_tuples[curr_room][connector],
                    )
                    continue

            # how will we traverse this grid?
            # to traverse to an adjacent room, we need to go to the doorway
            # leading to it (variable length) and also hop through it (single hop)
            for ni, nj in adjacent(*curr):
                di, dj = ni - curr[0], nj - curr[1]
                next_door = None
                if di == 1:  # moving down
                    next_door = 2  # up
                elif di == -1:  # moving up
                    next_door = 3
                elif dj == 1:  # moving right
                    next_door = 0
                elif dj == -1:  # moving left
                    next_door = 1
                else:
                    print("bro what?")

                if (
                    ni < 0
                    or ni >= self.room_length
                    or nj < 0
                    or nj >= self.room_length  # ^^ out of bounds
                    or ((ni, nj), next_door) in visited[start]  # previously visited
                    or (di, dj)
                    == self.dirs[
                        door
                    ]  # going back in same direction that i just came from
                ):
                    continue

                # can't walk to the adjacent square from this door
                connector, possible = self._possible_to_walk(curr_room, door, di, dj)
                if not possible:
                    continue

                # len_ = amount walked so far + amount to walk within room + amount to walk across a doorway
                # start, curr, door
                heapq.heappush(
                    pq,
                    (
                        len_ + self.previous_six_tuples[curr_room][connector] + 1,
                        start,
                        (ni, nj),
                        next_door,
                    ),
                )

    def _add_path(self, start, curr, path_length):
        if {start, curr} == {self.doors[0], self.doors[1]}:
            self.six_tuple["-"] = path_length
        elif {start, curr} == {self.doors[0], self.doors[2]}:
            self.six_tuple["J"] = path_length
        elif {start, curr} == {self.doors[0], self.doors[3]}:
            self.six_tuple["7"] = path_length
        elif {start, curr} == {self.doors[1], self.doors[2]}:
            self.six_tuple["L"] = path_length
        elif {start, curr} == {self.doors[1], self.doors[3]}:
            self.six_tuple["F"] = path_length
        elif {start, curr} == {self.doors[2], self.doors[3]}:
            self.six_tuple["|"] = path_length

    def _possible_to_walk(self, room_name, door, di, dj):
        # return true if it is possible to walk from curr to next if we are at this particular door in curr, false otherwise
        # map di, dj to an edge type in previous_six_tuples
        match door, di, dj:
            case (0, 1, 0) | (3, 0, -1):
                # left door in curr trying to move down or down trying to move left
                return "7", "7" in self.previous_six_tuples[room_name]
            case (0, -1, 0) | (2, 0, -1):
                # left to move up
                return "J", "J" in self.previous_six_tuples[room_name]

            case (1, 1, 0) | (3, 0, 1):
                # right to move down
                return "F", "F" in self.previous_six_tuples[room_name]
            case (1, -1, 0) | (2, 0, 1):
                # right to move up or up to move right
                return "L", "L" in self.previous_six_tuples[room_name]

            case (2, 1, 0) | (3, -1, 0):
                # up to move down
                return "|", "|" in self.previous_six_tuples[room_name]
            case (0, 0, 1) | (1, 0, -1):
                # left to move right or right to move left
                return "-", "-" in self.previous_six_tuples[room_name]
            case _:
                raise ValueError(f"unexpected move: {door=}, {di=}, {dj=}")
        return None, False


def part1(puzzle: str):
    # the naive solution would be to construct the entire maze grid in memory and do a BFS from the left
    # this is unfeasible because that would be more than a trillion cells (10^12 ~ >1000 GB of RAM)

    # Since it is recursive, can we solve this bottom up? solve it for one expansion at a time, and use our results from the previous
    # expansion to compute the results for each one, then we just run it in a loop 8 times

    # another observation: each room has exactly 4 doors
    # and the actions you can take within each room are either go to another door way
    # or go through the door to another room

    # taking note of this insight, instead of storing each room as a 5x5 cell in memory
    # we can store it as collection of 4 choose 2 = 6 path lengths from each doorway to other
    # J for left to up, 7 for left to down, - for left to right
    # L for up to right, | for up to down
    # F for down to right
    # if a certain path doesn't exist (e.g. left can't reach up), we mark it as infinity or None

    # we will first create these 6-tuples for each of the n 5x5 mundane rooms (0 expansion)
    # then we will expand once --> convert to mundane and use those n 6-tuples to create n new 6-tuples for the 25x25 rooms

    # we call them edges because we've abstracted away adjacent singe length block hops to integer hops from door to door
    # which will require a switch from bfs to dijkstra
    manager = RoomGraphManager(puzzle)
    # expand 8 times
    manager.expand()  # expand once to run the
    for _ in range(8):
        manager.expand()

    return manager.get_left_to_right_span()


def part2(puzzle: str): ...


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
