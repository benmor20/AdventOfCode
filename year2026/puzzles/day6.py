import re
from typing import Iterable

from year2026.day2026 import Day2026


def simplify_data(raw_data: dict[int, list[int]]) -> dict[int, set[int]]:
    res = {}
    for key, vals in raw_data.items():
        for val in vals:
            res.setdefault(key, set()).add(val)
            res.setdefault(val, set()).add(key)
    return res


def form_grid(raw_data: dict[int, list[int]]) -> list[list[int]]:
    data = simplify_data(raw_data)
    width = int(len(data) ** 0.5)
    grid = [[0 for _ in range(width)] for _ in range(width)]
    placed_ids = set()

    def place_random_id(candidates: Iterable[int], row: int, col: int):
        to_place = next(c for c in candidates if c not in placed_ids)
        grid[row][col] = to_place
        if to_place == 2026:
            print(row, col)
        placed_ids.add(to_place)

    place_random_id((k for k, v in data.items() if len(v) == 2), 0, 0)
    for diagonal in range(1, 2 * width - 1):
        for row in range(min(diagonal + 1, width)):
            col = diagonal - row
            if col >= width:
                continue
            if row == 0:
                place_random_id((k for k in data[grid[0][col - 1]] if len(data[k]) < 4), row, col)
            elif col == 0:
                place_random_id((k for k in data[grid[row - 1][0]] if len(data[k]) < 4), row, col)
            else:
                place_random_id(data[grid[row - 1][col]].intersection(data[grid[row][col - 1]]), row, col)
    return grid


class Day(Day2026):
    @property
    def num(self) -> int:
        return 6

    def get_data(self, example=False):
        lines = super().get_data(example)
        return {int((match := re.fullmatch(r"(\d+)-([\d,]+)", line)).group(1)): [int(i) for i in match.group(2).split(",")] for line in lines}

    def puzzle1(self):
        data = self.get_data()
        grid = form_grid(data)
        width = len(grid)
        print(grid[width // 2][width // 2])
        print("\n".join("\t".join(str(i) for i in row) for row in grid))

    def puzzle2(self):
        is_example = False
        data = self.get_data(is_example)
        if is_example:
            target_idxs = [None, 11 + 20 * 1j, 10 + 22 * 1j, 12 + 20 * 1j]
        else:
            target_idxs = [None, 47 + 30 * 1j, 29 + 59 * 1j, 56 + 35 * 1j]

        grid = form_grid(data)
        width = len(grid)
        key = {}
        for row in range(width):
            for col in range(width):
                key[grid[row][col]] = row + col * 1j

        target_diff_1_2 = target_idxs[2] - target_idxs[1]
        actual_diff_1_2 = key[2] - key[1]
        print(target_diff_1_2)
        print(actual_diff_1_2)

        actual_diff_1_2026 = key[2026] - key[1]
        target_diff_1_2026 = -actual_diff_1_2026.imag - actual_diff_1_2026.real * 1j  # hardcoded
        print(target_idxs[1] + target_diff_1_2026)


def one_line():
    pass
