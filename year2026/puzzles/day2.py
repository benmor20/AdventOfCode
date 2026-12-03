from collections import Counter

from year2026.day2026 import Day2026


MAP = {c: i for i, c in enumerate("roygbv")}


def dist_between(start: str, end: str) -> int:
    dist = (MAP[end] - MAP[start]) % 6
    if dist == 0:
        dist = 6
    return dist


class Day(Day2026):
    @property
    def num(self) -> int:
        return 2

    def get_data(self, example=False):
        return super().get_data(example)[0]

    def puzzle1(self):
        data = self.get_data()
        current_color = "r"
        total_dist = 0
        for next_color in data:
            total_dist += dist_between(current_color, next_color)
            current_color = next_color
        print(total_dist)

    def puzzle2(self):
        data = self.get_data()
        count = Counter(data)
        total_dist = 0
        current_color = "r"
        while len(count) > 0:
            color = max(count, key=lambda c: dist_between(current_color, c))
            dist = dist_between(current_color, color)
            dist += 6 * (count[color] - 1)
            total_dist += dist
            # print(color, dist, dist_between(current_color, color))
            current_color = color
            del count[color]
        print(total_dist)


def one_line():
    pass
