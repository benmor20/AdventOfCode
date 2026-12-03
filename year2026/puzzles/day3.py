import itertools

from year2026.day2026 import Day2026


class Day(Day2026):
    @property
    def num(self) -> int:
        return 3

    def get_data(self, example=False):
        lines = super().get_data(example)
        data = set()
        for i, line in enumerate(lines):
            row = []
            for j, c in enumerate(line):
                if c == '#':
                    data.add(i + j * 1j)
        return data, len(lines), len(lines[0])

    def puzzle1(self):
        trees, num_rows, num_cols = self.get_data()
        num_squares = 0
        for size in range(2, max(num_rows, num_cols) + 1):
            sizem1 = size - 1
            for start_row in range(num_rows - sizem1):
                for start_col in range(num_cols - sizem1):
                    start = start_row + 1j * start_col
                    to_check = [start, start + sizem1, start + sizem1 * 1j, start + sizem1 + sizem1 * 1j]
                    if all(s in trees for s in to_check):
                        num_squares += 1
                        # print(f"Size {size} square starting at {start_row}, {start_col}")
        print(num_squares)

    def puzzle2(self):
        trees, num_rows, num_cols = self.get_data()
        num_squares = 0
        for a1, a2 in itertools.product(range(num_rows), range(num_cols)):
            if a2 == 0:
                print(f"{a1}/{num_rows}")
            for b1, b2 in itertools.product(range(a1, num_rows), range(num_cols)):
                a = a1 + a2 * 1j
                b = b1 + b2 * 1j
                if a == b:
                    continue
                diff = b - a
                c = b + diff * -1j
                d = c - diff
                # if a == 1j and b == 1 + 4j:
                #     print(a in trees)
                #     print(b in trees)
                #     print(diff)
                #     print(c in trees)
                #     print(d in trees)
                #     print(a, b, c, d)
                if all(s in trees and s.real >= a.real for s in [a, b, c, d]) and all(s.imag >= a.imag for s in [a, b, c, d] if s.real == a.real):
                    num_squares += 1
        print(num_squares)


def one_line():
    pass
