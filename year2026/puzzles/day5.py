import itertools
import re
from typing import Callable

from year2026.day2026 import Day2026


def octal(i: int) -> int:
    if i < 8:
        return i
    div, rem = divmod(i, 8)
    return octal(div) * 10 + rem


def button_to_func(button: str) -> Callable[[int], int]:
    if (match := re.fullmatch(r"([0-9])", button)) is not None:
        single_digit = int(match.group(1))
        return lambda i: 10 * i + single_digit
    if (match := re.fullmatch(r"\*([0-9])", button)) is not None:
        mult_digit = int(match.group(1))
        return lambda i: i * mult_digit
    if (match := re.fullmatch(r"/([0-9])", button)) is not None:
        div_digit = int(match.group(1))
        return lambda i: i // div_digit
    if (match := re.fullmatch(r"([0-9])->([0-9])", button)) is not None:
        a = match.group(1)
        b = match.group(2)
        return lambda i: int(str(i).replace(a, b))
    if button == "oct":
        return octal
    if button == "bksp":
        return lambda i: 0 if i < 10 else i // 10
    raise ValueError(f"Unknown button {button}")


def true_button_to_func(button: str) -> Callable[[int], int]:
    func = button_to_func(button)
    return lambda i: res if (res := func(i)) <= 9999 else i


class Day(Day2026):
    @property
    def num(self) -> int:
        return 5

    def get_data(self, example=False):
        line = super().get_data(example)[0]
        buttons = [button.strip("[]") for button in line.split(" ") if len(button) > 0]
        return buttons

    def puzzle1(self):
        data = self.get_data()
        button_funcs = [button_to_func(button) for button in data]
        possible_numbers = {0}
        new_nums = {0}
        for _ in range(3):
            new_poss = set()
            for num in new_nums:
                for idx, func in enumerate(button_funcs):
                    new_num = func(num)
                    new_poss.add(new_num)
                    # print(f"Applying {data[idx]} to {num} gives {new_num}")
            new_nums = new_poss - possible_numbers
            possible_numbers.update(new_poss)
            # print(f"{new_nums=}, all nums are {list(sorted(possible_numbers))}")
        print(sum(possible_numbers))

    def puzzle2(self):
        data = self.get_data()
        button_funcs = [true_button_to_func(button) for button in data]
        possible_numbers = {0}
        new_nums = {0}
        for i in itertools.count():
            new_poss = set()
            for num in new_nums:
                for idx, func in enumerate(button_funcs):
                    new_num = func(num)
                    new_poss.add(new_num)
                    # print(f"Applying {data[idx]} to {num} gives {new_num}")
            new_nums = new_poss - possible_numbers
            if len(new_nums) == 0:
                break
            possible_numbers.update(new_poss)
            # print(f"{new_nums=}, all nums are {list(sorted(possible_numbers))}")
        print(sum(possible_numbers))


def one_line():
    pass
