import math
from collections import Counter

from year2026.day2026 import Day2026


class Day(Day2026):
    @property
    def num(self) -> int:
        return 1

    def get_data(self, example=False):
        return [int(i) for i in super().get_data(example)]

    def puzzle1(self):
        data = self.get_data()
        count = Counter(data)
        print(math.prod(k for k, v in count.most_common(3)))

    def puzzle2(self):
        data = self.get_data()
        count = Counter(data)
        total = count.total()
        rev_count = Counter({k: total - v for k, v in count.items()})
        print(math.prod(k for k, v in rev_count.most_common(3)))


def one_line():
    pass
