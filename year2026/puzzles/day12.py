import itertools
import re
from dataclasses import dataclass, field
from typing import Iterable

from utils.search import Searcher, complex_neighbor_gen, complex_manhattan_dist
from year2026.day2026 import Day2026


DIRECTIONS = [1, -1, 1j, -1j]
SEARCHER = Searcher[complex]()


@dataclass
class Room:
    name: str
    recursive: list[str]
    mundane_free_spaces: set[complex]
    num_rows: int = -1
    num_cols: int = -1

    SIDES = {"l", "r", "t", "b"}
    OPPOSITE_SIDE = {"l": "r", "r": "l", "t": "b", "b": "t"}
    SIDE_DIRECTION = {"l": -1j, "r": 1j, "t": -1, "b": 1}

    def get_recursive_room(self, square: complex) -> str | None:
        row = int(square.real)
        col = int(square.imag)
        if row < 0 or row >= self.num_rows or col < 0 or col >= self.num_cols:
            return None
        return self.recursive[row][col]

    def generate_mundane_weights(self) -> dict[str, float | None]:
        # recursive is assumed to be rectangular and the same size as mundane
        self.num_rows = len(self.recursive)
        self.num_cols = len(self.recursive[0])
        bottom_row = self.num_rows - 1
        right_col = (self.num_cols - 1) * 1j

        left = next(r for r in range(self.num_rows) if r in self.mundane_free_spaces)
        right = next(r + right_col for r in range(self.num_rows) if r + right_col in self.mundane_free_spaces)
        top = next(c * 1j for c in range(self.num_cols) if c * 1j in self.mundane_free_spaces)
        bottom = next(bottom_row + c * 1j for c in range(self.num_cols) if bottom_row + c * 1j in self.mundane_free_spaces)
        dests = {"l": left, "r": right, "t": top, "b": bottom}
        small_res = {sn + dn: c for (sn, s), (dn, d) in itertools.combinations(dests.items(), r=2) if (c := SEARCHER.astar_cost(s, d, complex_neighbor_gen(self.mundane_free_spaces), complex_manhattan_dist(d))) is not None}
        full_res = {}
        for key, val in small_res.items():
            # make it work both directions
            full_res[key] = val
            full_res[key[::-1]] = val
        return full_res

    def generate_recursive_weights(self, prev_level: dict[str, dict[str, float | None]], cur_level_num: int) -> dict[str, float | None]:
        # okay gonna make a big assumption here:
        # i will assume that the only valid path(s) start at halfway through each side
        # and i will assume that this holds for every level of recursion
        # cause i could totally see some inductive proof here and it seems to hold in the example for one level
        # (and idk how to do the problem otherwise)

        # welp, it worked lol

        def neighbor_gen(state: tuple[complex, str]) -> Iterable[tuple[tuple[complex, str], float]]:
            sq, side = state
            room_name = self.get_recursive_room(sq)
            if room_name is None:
                return
            room_map = prev_level[room_name]
            rem_sides = self.SIDES - {side}
            for rem in rem_sides:
                key = side + rem
                res_sq = sq + self.SIDE_DIRECTION[rem]
                if key not in room_map:
                    continue
                cost = room_map[key]
                if self.get_recursive_room(res_sq) is None:
                    res = sq, rem
                else:
                    res = res_sq, self.OPPOSITE_SIDE[rem]
                    cost += 1
                yield res, cost

        res = {}
        searcher = Searcher[tuple[complex, str]]()
        left = self.num_rows // 2
        right = left + (self.num_cols - 1) * 1j
        top = self.num_cols // 2 * 1j
        bottom = self.num_rows - 1 + top
        endpoints = [(left, "l"), (right, "r"), (top, "t"), (bottom, "b")]

        for idx, end in enumerate(endpoints):
            end_sq, end_side = end
            def heuristic(state: tuple[complex, str]) -> float:
                sq, side = state
                rows = abs(end_sq.real - sq.real)
                cols = abs(end_sq.imag - sq.imag)
                res = ((rows - 1) * self.num_rows ** cur_level_num + rows
                       + (cols - 1) * self.num_cols ** cur_level_num + cols)
                return res

            for start in endpoints[idx+1:]:
                cost = searcher.astar_cost(start, end, neighbor_gen, heuristic)
                if cost is not None:
                    key = start[1] + end_side
                    res[key] = cost
                    res[key[::-1]] = cost
        return res


class Day(Day2026):
    @property
    def num(self) -> int:
        return 12

    def get_data(self, example=False):
        lines = super().get_raw_data(example)
        rooms = {}
        for room_text in lines.split("\n\n\n"):
            room_text = room_text.strip()
            name_text, recursive_text, mundane_text = room_text.split("\n\n")
            name = re.fullmatch(r'Room "([a-zA-Z\d])":', name_text.strip()).group(1)
            recursive = [line.strip() for line in recursive_text.strip().split()]
            mundane_free = set()
            for i, line in enumerate(mundane_text.strip().split()):
                for j, c in enumerate(line.strip()):
                    if c == ".":
                        mundane_free.add(i + j * 1j)
            rooms[name] = Room(name, recursive, mundane_free)
        return rooms

    def puzzle1(self):
        rooms: dict[str, Room] = self.get_data()
        # one map per level of recursion, maps room names to their costs going in each direction
        # index of list gives # of times recursion has been done
        costs: list[dict[str, dict[str, float | None]]] = []
        costs.append({n: r.generate_mundane_weights() for n, r in rooms.items()})
        for level in range(1, 10):
            prev_level = costs[-1]
            costs.append({n: r.generate_recursive_weights(prev_level, level) for n, r in rooms.items()})
        print(costs[-1]["T"]["lr"])

    def puzzle2(self):
        pass  # last day!


def one_line():
    pass
