from year2026.day2026 import Day2026


def find_num_instructions(barcode):
    # print(barcode)
    for num_instructions in range(1, len(barcode) + 1):
        # print(f"Testing {num_instructions}...")
        is_possible = True
        for start_idx in range(num_instructions):
            colors = set(barcode[i] for i in range(start_idx, len(barcode), num_instructions))
            # print(f"Starting from {start_idx}, found {colors}")
            if not (len(colors) == 1 or (len(colors) == 2 and "?" in colors)):
                is_possible = False
        if is_possible:
            # print(f"{barcode} can be done in {num_instructions} instructions")
            return num_instructions


class Day(Day2026):
    @property
    def num(self) -> int:
        return 4

    def puzzle1(self):
        data = self.get_data()
        total_instructions = 0
        for barcode in data:
            total_instructions += find_num_instructions(barcode)
        print(total_instructions)

    def puzzle2(self):
        data = self.get_data()
        print(find_num_instructions("".join(data)))


def one_line():
    pass
