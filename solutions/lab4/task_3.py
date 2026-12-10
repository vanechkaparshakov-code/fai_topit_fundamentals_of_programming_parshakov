from collections import deque
import tracemalloc


def read_measurements(lines):
    for line in lines:
        try:
            yield float(line)
        except ValueError:
            continue


def filter_range(values, minimum: float, maximum: float):
    for value in values:
        if minimum <= value <= maximum:
            yield value
        else:
            continue

def moving_average(values, window_size: int):
    if window_size <= 0:
        raise ValueError("Размер окна должен быть положительным")

    window = deque()
    total = 0

    for value in values:
        window.append(value)
        total += value

        if len(window) > window_size:
            total -= window.popleft()

        if len(window) == window_size:
            yield total / window_size

# raw_lines = ["10.0", "", "12.5", "100.0", "11.5", "13.0", "9.5"]
# numbers = read_measurements(raw_lines)
# filter_numbers = filter_range(numbers, 9.9, 90.0)
# moving_average_numbers = moving_average(filter_numbers, 2)
# print(next(moving_average_numbers))
# print(next(moving_average_numbers))
# list_numbers = list(moving_average_numbers)
# print(list_numbers)
# # print(next(moving_average_numbers))
# numbers_2 = read_measurements(raw_lines)
# filter_numbers_2 = filter_range(numbers_2, 9.9, 90.0)
# moving_average_numbers_2 = moving_average(filter_numbers_2, 2)
# print(next(moving_average_numbers_2))



def take(n, iterable):
    iterator = iter(iterable)
    for i in range(n):
        yield next(iterator, None)

def drop(n, iterable):
    iterator = iter(iterable)
    for i in range(n):
        next(iterator, None)
    while True:
        try:
            yield next(iterator)
        except StopIteration:
            break

def batch(iterable, size):
    current_group = []
    for i in iterable:
        current_group.append(i)
        if len(current_group) == size:
            yield current_group
            current_group = []
    if len(current_group) != 0:
        yield current_group

# raw_lines = ["10.0", "", "12.5", "100.0", "11.5", "13.0", "9.5", '11.2', '33.0']
# numbers = read_measurements(raw_lines)
# filter_numbers = filter_range(numbers, 9.9, 90.0)
# moving_average_numbers = moving_average(filter_numbers, 2)
# skipped_numbers = drop(2, moving_average_numbers)
# need_numbers = take(3, skipped_numbers)
# batches = batch(need_numbers, 2)
# print(*list(batches))




# strs = ['efsdfs', 'sfrf', '']
# even_square = [x**2 for x in range(1,21)]
# strings = {len(s) for s in strs if len(s) > 0}
# squares_dict = {x: x**2 for x in range(1,11)}
# sum_squares = sum(x**2 for x in range(1,10000))



# 100 000 исходных измерений
raw_lines = [str(i % 100 + 1) for i in range(100_000)]


# Ленивый конвейер
def lazy_pipeline():
    numbers = read_measurements(raw_lines)
    filtered = filter_range(numbers, 10, 90)
    averages = moving_average(filtered, 2)
    skipped = drop(2, averages)
    selected = take(1000, skipped)
    result = batch(selected, 2)

    # Полностью обрабатываем генератор
    for _ in result:
        pass


# Конвейер со списками
def list_pipeline():
    numbers = [float(x) for x in raw_lines]

    filtered = [
        x for x in numbers
        if 10 <= x <= 90
    ]

    averages = [
        sum(filtered[i - 1:i + 1]) / 2
        for i in range(1, len(filtered))
    ]

    skipped = averages[2:]
    selected = skipped[:1000]

    result = [
        selected[i:i + 2]
        for i in range(0, len(selected), 2)
    ]


# Функция измерения памяти
def measure_memory(function):
    tracemalloc.start()

    function()

    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    return peak / 1024 / 1024


lazy_memory = measure_memory(lazy_pipeline)
list_memory = measure_memory(list_pipeline)

print(f"Пиковая память ленивого конвейера: {lazy_memory:.3f} МБ")
print(f"Пиковая память конвейера со списками: {list_memory:.3f} МБ")
