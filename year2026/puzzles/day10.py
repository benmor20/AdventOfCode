import heapq
import itertools
from collections import deque
from dataclasses import dataclass
from typing import Iterable

import numpy as np

from utils.search import Searcher, complex_neighbor_gen, complex_manhattan_dist, COMPLEX_DIRECTIONS
from year2026.day2026 import Day2026


def manhattan_dist(a: complex, b: complex) -> int:
    return int(abs(a.real - b.real)) + int(abs(a.imag - b.imag))


@dataclass
class Region:
    free_spaces: set[complex]
    robots: tuple[complex, ...]
    goals: tuple[complex, ...]

    def num_rows(self) -> int:
        return int(max(s.real for s in self.free_spaces)) + 1

    def num_cols(self) -> int:
        return int(max(s.imag for s in self.free_spaces)) + 1

    def all_squares(self) -> Iterable[complex]:
        yield from (r + c * 1j for r, c in itertools.product(range(self.num_rows() + 1), range(self.num_cols() + 1)))

    def heuristic(self, current_robot_state: tuple[complex, ...]) -> int:
        return sum(min(manhattan_dist(robot, goal) for goal in self.goals) for robot in current_robot_state)

    def get_subregions(self) -> list['Region']:
        max_row = self.num_rows() - 1
        max_col = self.num_cols() - 1
        borders = []
        for col in range(max_col + 2):
            if not any((r + col * 1j) in self.free_spaces for r in range(max_row + 1)):
                borders.append(col)

        subregions = []
        for idx, lo in enumerate(borders[:-1]):
            hi = borders[idx + 1]
            subregions.append(Region(
                {s for s in self.free_spaces if lo < s.imag < hi},
                tuple(s for s in self.robots if lo < s.imag < hi),
                tuple(s for s in self.goals if lo < s.imag < hi)
            ))
            # print(f"{idx}: {subregions[-1].robots}, {subregions[-1].goals}")
        return subregions


DIRECTIONS = [1, -1, 1j, -1j]
INFINITY = float("inf")


class Day(Day2026):
    @property
    def num(self) -> int:
        return 10

    def get_data(self, example=False):
        lines = super().get_raw_data(example)
        region_strs = lines.split("\n\n")
        regions = []
        for region_str in region_strs:
            free_spaces = set()
            robots = []
            goals = []
            for i, line in enumerate(region_str.split("\n")):
                line = line.strip()
                for j, c in enumerate(line):
                    # if j > 24:
                    #     break
                    square = i + j * 1j
                    if c != "#":
                        free_spaces.add(square)
                    if c == "@":
                        robots.append(square)
                    elif c == "S":
                        goals.append(square)
            regions.append(Region(free_spaces, tuple(robots), tuple(goals)))
        return regions

    def puzzle1(self):
        # i decided to write a general A* after solving this part, not gonna switch this over
        regions = self.get_data()
        prod = 1
        for region_idx, region in enumerate(regions):
            total = 0
            for subregion_idx, subregion in enumerate(region.get_subregions()):
                success = False
                start_state = tuple(subregion.robots)
                g_score = {start_state: 0}
                f_score = {start_state: subregion.heuristic(start_state)}
                open_set = []
                heapq.heappush(open_set, (f_score[start_state], np.random.rand(), start_state))
                while len(open_set) > 0:
                    _, _, current = heapq.heappop(open_set)
                    if set(current) == set(subregion.goals):
                        total += g_score[current]
                        success = True
                        break
                    for robot_idx in range(len(subregion.robots)):
                        for drctn in DIRECTIONS:
                            neighbor = list(current)
                            neighbor[robot_idx] += drctn
                            if neighbor[robot_idx] not in subregion.free_spaces:
                                continue
                            neighbor = tuple(neighbor)
                            tentative_g_score = g_score[current] + 1
                            if tentative_g_score < g_score.get(neighbor, INFINITY):
                                g_score[neighbor] = tentative_g_score
                                f_score[neighbor] = tentative_g_score + subregion.heuristic(neighbor)
                                if neighbor not in open_set:
                                    heapq.heappush(open_set, (f_score[neighbor], np.random.rand(), neighbor))
                if not success:
                    raise RuntimeError(f"Could not find path for region {region_idx} sub {subregion_idx}")
            prod *= total
        print(prod)

    def puzzle2(self):
        regions = self.get_data()
        prod = 1
        searcher = Searcher[tuple[complex, ...]]()
        for region_idx, region in enumerate(regions):
            neighbor_gen = lambda s: ((n, 1) for d in (1, -1, 1j, -1j) if (n := tuple((c + d if c + d in region.free_spaces else c) for c in s)) != s)
            heuristic = lambda s: max(complex_manhattan_dist(g)(c) for g, c in zip(region.goals, s))
            res = searcher.astar(tuple(region.robots), tuple(region.goals), neighbor_gen, heuristic)
            assert res is not None, f"Could not find solution for region {region_idx}"
            length, path = res
            prod *= length
        print(prod)


def one_line():
    pass
