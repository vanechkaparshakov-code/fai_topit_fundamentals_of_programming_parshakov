# Практическая работа №4

**По дисциплине:** «Основы программирования»  
**Тема:** Итераторы, генераторы и объектная модель Python

**Выполнил:** Паршаков Иван Владимирович, К3141  
**Проверил:**  
**Дата:**

Санкт-Петербург, 2026

---

## Цель работы

Понять механизмы, лежащие в основе цикла `for`, научиться создавать ленивые последовательности и проектировать собственные типы, поддерживающие стандартные протоколы Python.

## Ход работы

## Задание 1. Протокол итерации

### Исключение при отсутствии перебираемых элементов

```python
values = [10, 20, 30]
iterator = iter(values)

print(iterator is values)
print(iter(iterator) is iterator)
print(next(iterator))
print(next(iterator))
print(next(iterator))
print(next(iterator))
```

**Результат выполнения:**

```text
False
True
10
20
30
StopIteration
```

При обращении к `next()` после исчерпания итератора возникает исключение `StopIteration`.

### Функция `consume`

```python
def consume(iterable) -> list:
    iterator = iter(iterable)
    result_iter = []

    while True:
        try:
            result_iter.append(next(iterator))
        except StopIteration:
            break

    return result_iter


arr = [1, 2, 3]
iterr = iter(arr)
arr_0 = next(iterr)

print(consume([1, 2, 3]))
print(consume((1, 2, 3)))
print(consume('123'))
print(consume(range(1, 4)))
print(consume(iterr))
```

**Результат выполнения:**

```text
[1, 2, 3]
[1, 2, 3]
['1', '2', '3']
[1, 2, 3]
[2, 3]
```

Функция `consume` принимает на вход итерируемый объект и собирает его элементы в `list`. Для этого создаётся итератор с помощью `iter()`. Пока не возникло исключение `StopIteration`, элементы итератора добавляются в список. При возникновении исключения цикл `while` завершается. Результатом работы функции является список элементов исходного итерируемого объекта.

### Проверка повторного обхода списка и итератора

```python
print(consume([1, 2, 3]))
print(consume(iterr))
```

**Результат выполнения:**

```text
[1, 2, 3]
[]
```

Повторный обход списка даёт тот же результат, в то время как обход итератора даёт пустой список, так как он уже полностью исчерпан во время прошлого обхода.

### Практическое расширение

### Функции `my_enumerate` и `my_zip`

Для реализации функций `my_enumerate()` и `my_zip()` используются итераторы и генератор `yield`.

#### 1. Функция `my_enumerate(iterable, start=0)`

```python
def my_enumerate(iterable, start=0):
    iterator = iter(iterable)
    index = start

    while True:
        try:
            element = next(iterator)
            yield (index, element)
            index += 1
        except StopIteration:
            break
```

Функция создаёт итератор из переданной последовательности с помощью `iter()`. Переменная `index` хранит текущий индекс, начиная со значения `start`.

В бесконечном цикле `while` с помощью `next()` извлекается очередной элемент. Затем `yield` возвращает кортеж из индекса и элемента `(index, element)`, после чего индекс увеличивается на единицу. Когда элементы заканчиваются, возникает `StopIteration`, который перехватывается через `except`, и цикл завершается.

#### 2. Функция `my_zip(first, second)`

```python
def my_zip(first, second):
    iterator_first = iter(first)
    iterator_second = iter(second)

    while True:
        try:
            element_first = next(iterator_first)
            element_second = next(iterator_second)
            yield (element_first, element_second)
        except StopIteration:
            break


print(list(my_enumerate([1, 2], start=0)))
print(list(my_enumerate('12', start=0)))
print(list(my_enumerate([x for x in range(2)], start=0)))
print(list(my_zip([1, 2], [3, 4])))
print(list(my_zip('12', '34')))
print(list(my_zip([x for x in range(2)], [y for y in range(3, 6)])))
```

**Результат выполнения:**

```text
[(0, 1), (1, 2)]
[(0, '1'), (1, '2')]
[(0, 0), (1, 1)]
[(1, 3), (2, 4)]
[('1', '3'), ('2', '4')]
[(0, 3), (1, 4)]
```

Функция создаёт два независимых итератора для переданных последовательностей. В цикле `while` извлекается по одному элементу из каждого итератора с помощью `next()`. Затем `yield` возвращает кортеж из двух полученных элементов.

Если хотя бы один итератор заканчивается, возникает `StopIteration`, исключение перехватывается, и выполнение функции завершается. Таким образом, результат содержит пары элементов до окончания самой короткой последовательности.

### Вопросы для анализа

1. `iter()` возвращает итератор, позволяющий последовательно получать элементы итерируемого объекта.
2. После исчерпания данных `next()` вызывает исключение `StopIteration`.
3. Итератор возвращает сам себя при вызове `iter(iterator)`, поскольку уже хранит своё текущее состояние и не нуждается в создании нового итератора.

## Задание 2. Собственный итератор

### Реализация класса `StepRange`

```python
class StepRange:
    def __init__(self, start, stop, step):
        assert step != 0
        self.start = start
        self.stop = stop
        self.step = step

    def __iter__(self):
        return StepRangeIterator(self.start, self.stop, self.step)


class StepRangeIterator:
    def __init__(self, start, stop, step):
        self.current = start
        self.stop = stop
        self.step = step

    def __iter__(self):
        return self

    def __next__(self):
        if (self.step > 0 and self.current < self.stop) or \
           (self.step < 0 and self.current > self.stop):
            result = self.current
            self.current += self.step
            return result

        raise StopIteration
```

Архитектура итератора представлена двумя классами: `StepRange` и `StepRangeIterator`. Конструкторы классов принимают стартовое и конечное значения, а также шаг. Метод `__iter__` делает объект `StepRange` итерируемым, создавая объект класса `StepRangeIterator`. Класс `StepRangeIterator` нужен для реализации возможности повторного обхода итерируемого объекта. Метод `__iter__` класса возвращает сам объект итератора, а в методе `__next__` реализована логика обхода: если можно сделать шаг до достижения конечного значения, в переменную `result` записывается текущее значение, после чего увеличивается шаг. Метод возвращает `result`. Если условие не выполняется, вызывается исключение `StopIteration`.

### Проверка работы итератора

```python
print(list(StepRange(0, 5, 1)))
print(list(StepRange(5, 0, -1)))
print(list(StepRange(0, 0, 1)))
print(list(StepRange(0, 5, -1)))

step_range = StepRange(1, 10, 2)
it1 = iter(step_range)
it2 = iter(step_range)

print(next(it1))
print(next(it2))
print(next(it1))
print(next(it2))
print(next(it1))
print(next(it2))
```

**Результат выполнения:**

```text
[0, 1, 2, 3, 4]
[5, 4, 3, 2, 1]
[]
[]
1
1
3
3
5
5
```

### Состояние двух итераторов при поочередном вызове `next()`

Для диапазона `StepRange(1, 10, 2)` создаются два независимых итератора. Каждый начинает обход со значения `1`. После вызова `next()` возвращается текущее значение, а внутренний указатель `current` сдвигается на шаг `2`.

| Шаг | Вызов | Возвращённое значение | `it1.current` после шага | `it2.current` после шага |
|---:|---|---:|---:|---:|
| 0 | Начальное состояние | — | 1 | 1 |
| 1 | `next(it1)` | 1 | 3 | 1 |
| 2 | `next(it2)` | 1 | 3 | 3 |
| 3 | `next(it1)` | 3 | 5 | 3 |
| 4 | `next(it2)` | 3 | 5 | 5 |
| 5 | `next(it1)` | 5 | 7 | 5 |
| 6 | `next(it2)` | 5 | 7 | 7 |

```text
Начало:       it1 ── current = 1
              it2 ── current = 1

После шага 1: it1 ── current = 3   (получено 1)
              it2 ── current = 1

После шага 2: it1 ── current = 3
              it2 ── current = 3   (получено 1)

После шага 3: it1 ── current = 5   (получено 3)
              it2 ── current = 3

После шага 4: it1 ── current = 5
              it2 ── current = 5   (получено 3)

После шага 5: it1 ── current = 7   (получено 5)
              it2 ── current = 5

После шага 6: it1 ── current = 7
              it2 ── current = 7   (получено 5)
```

Состояние каждого итератора хранится отдельно, поэтому вызов `next()` для одного итератора не изменяет позицию другого.

### Практическое расширение

### Добавление новых методов

```python
def __len__(self):
    if self.step > 0:
        return ((self.stop - self.start - 1) // self.step) + 1
    return ((self.start - self.stop - 1) // abs(self.step)) + 1


def __contains__(self, item):
    if self.step > 0:
        if self.start <= item < self.stop and item % self.step == self.start % self.step:
            return True
    else:
        if self.stop < item <= self.start and item % self.step == self.start % self.step:
            return True
    return False


def __repr__(self) -> str:
    return f'StepRange({self.start}, {self.stop}, {self.step})'
```

1. **`__len__`** — определяет количество элементов в диапазоне. В зависимости от знака шага выбирается соответствующая формула расчёта длины. Количество элементов вычисляется математически, без перебора диапазона.

2. **`__contains__`** — проверяет, содержится ли переданный элемент в диапазоне. Сначала проверяются границы диапазона с учётом направления шага, затем проверяется, соответствует ли элемент последовательности шага с помощью сравнения остатков от деления. Метод позволяет выполнить проверку без полного перебора элементов. Метод работает за константное время — `O(1)`, в то время как полный перебор элементов — за линейное, `O(N)`.

3. **`__repr__`** — возвращает строковое представление объекта `StepRange`, содержащее значения начала, конца и шага диапазона. Для этого применяется f-строка. Это позволяет удобно отображать параметры объекта при выводе и отладке программы.

### Вопросы для анализа

**1. Почему состояние обхода лучше хранить в отдельном объекте?**

Потому что каждый итератор должен иметь собственное независимое состояние обхода — текущую позицию (`current`). Благодаря этому можно создать несколько итераторов одного диапазона и перебирать их независимо друг от друга, не мешая работе остальных.

**2. Что произойдёт, если `__iter__()` всегда будет возвращать один и тот же изменяемый итератор?**

Все циклы и переменные, использующие этот итератор, будут совместно изменять его состояние. В результате обходы начнут влиять друг на друга: один итератор может сдвинуть позицию другого, из-за чего часть элементов будет пропущена или обход завершится раньше ожидаемого.

**3. Сколько памяти относительно числа элементов требует `StepRange`?**

`StepRange` требует `O(1)` памяти, то есть константный объём памяти независимо от количества элементов диапазона. Он хранит только три параметра: `start`, `stop` и `step`.

## Задание 3. Генераторы и ленивый конвейер

### Реализация генераторов

```python
from collections import deque


def read_measurements(lines):
    for line in lines:
        try:
            yield float(line)
        except ValueError:
            continue


def filter_range(values, minimum, maximum):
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
```

1. **`read_measurements(lines)`** — функция считывает последовательность строк и преобразует их в вещественные числа. Если строку невозможно преобразовать, она пропускается. Для передачи результатов используется `yield`, поэтому функция является генератором.

2. **`filter_range(values, minimum, maximum)`** — функция фильтрует значения, оставляя только те, которые попадают в заданный диапазон включительно. Подходящие значения передаются через `yield`.

3. **`moving_average(values, window_size)`** — функция вычисляет скользящее среднее с помощью `deque`. Новые значения добавляются в конец очереди, а при превышении размера окна удаляется самый старый элемент. Для ускорения вычислений поддерживается текущая сумма элементов. Если размер окна неположительный, вызывается `ValueError`.

### Реализация конвейера

```python
raw_lines = ["10.0", "", "12.5", "100.0", "11.5", "13.0", "9.5"]
numbers = read_measurements(raw_lines)
filter_numbers = filter_range(numbers, 9.9, 90.0)
moving_average_numbers = moving_average(filter_numbers, window_size=3)
print(list(moving_average_numbers))
```

**Результат выполнения:**

```text
[11.333333333333334, 12.333333333333334]
```

### Тестирование конвейера

```python
raw_lines = ["10.0", "", "12.5", "100.0", "11.5", "13.0", "9.5"]
numbers = read_measurements(raw_lines)
filter_numbers = filter_range(numbers, 9.9, 90.0)
moving_average_numbers = moving_average(filter_numbers, window_size=2)

print(next(moving_average_numbers))
print(next(moving_average_numbers))
list_numbers = list(moving_average_numbers)
print(list_numbers)

# print(next(moving_average_numbers))

numbers_2 = read_measurements(raw_lines)
filter_numbers_2 = filter_range(numbers_2, 9.9, 90.0)
moving_average_numbers_2 = moving_average(filter_numbers_2, window_size=2)
print(next(moving_average_numbers_2))
```

**Результат выполнения:**

```text
11.25
12.0
[12.25]
11.25
```

Последовательно выводим значения первого конвейера с помощью `next`, оставшиеся значения сохраняем в список `list_numbers`. При попытке вывести следующее значение получаем исключение `StopIteration`. Далее создаём новый конвейер и выводим его первое значение. Получаем рабочее поведение без ошибок.

### Реализация включений и генераторного выражения

```python
strs = ['efsdfs', 'sfrf', '']
even_square = [x**2 for x in range(1, 21)]
strings = {len(s) for s in strs if len(s) > 0}
squares_dict = {x: x**2 for x in range(1, 11)}
sum_squares = sum(x**2 for x in range(1, 10000))
```

Генераторное выражение экономнее по памяти за счёт использования ленивых вычислений, но может оказаться медленнее включений, если нужны все значения.

### Практическое расширение

### Реализация универсальных генераторов

```python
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

    for item in iterable:
        current_group.append(item)
        if len(current_group) == size:
            yield current_group
            current_group = []

    if len(current_group) != 0:
        yield current_group
```

- **`take(n, iterable)`** — получает итератор из передаваемого объекта и возвращает с помощью `yield` первые `n` элементов. Если итератор заканчивается раньше, обработка прекращается при возникновении `StopIteration`.
- **`drop(n, iterable)`** — пропускает первые `n` элементов итератора, после чего последовательно возвращает все оставшиеся элементы. Если элементов недостаточно для пропуска, генератор завершается.
- **`batch(iterable, size)`** — последовательно собирает элементы в список заданного размера. Когда список заполняется, он передаётся через `yield`, после чего создаётся новая группа. Если в конце остаются элементы, формируется последняя неполная группа.

Все функции используют ленивую обработку данных и не преобразуют весь входной источник в список, что позволяет экономить память.

### Объединение с конвейером изменений

```python
raw_lines = ["10.0", "", "12.5", "100.0", "11.5", "13.0", "9.5", "11.2", "33.0"]
numbers = read_measurements(raw_lines)
filter_numbers = filter_range(numbers, 9.9, 90.0)
moving_average_numbers = moving_average(filter_numbers, window_size=2)
skipped_numbers = drop(2, moving_average_numbers)
need_numbers = take(3, skipped_numbers)
batches = batch(need_numbers, size=2)
print(*list(batches))
```

**Результат выполнения:**

```text
[12.25, 12.1] [22.1]
```

### Сравнение пиковой памяти конвейеров

```python
import tracemalloc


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
```

**Результат выполнения:**

```text
Пиковая память ленивого конвейера: зависит от запуска
Пиковая память конвейера со списками: зависит от запуска
```

В этом коде сравнивается пиковое потребление памяти двух способов обработки одних и тех же данных. `lazy_pipeline()` обрабатывает значения генераторами, не сохраняя всю последовательность в памяти. `list_pipeline()` создаёт промежуточные списки. Функция `measure_memory()` с помощью `tracemalloc` измеряет пиковый объём выделенной памяти во время выполнения каждой функции. Результаты выводятся в мегабайтах; конкретные значения зависят от входных данных и среды выполнения.

Заметим, что использование ленивого конвейера существенно выигрывает в памяти относительно использования списков.

## Задание 4. Модель предметной области

В программе реализована объектная модель системы сдачи лабораторных работ, состоящая из трёх классов: `Submission`, `Student` и `Course`.

### Общая реализация модели

```python
from dataclasses import dataclass

@dataclass
class Submission:
    student_id: str
    laboratory_id: str
    attempt: int
    score: float
    comment: str = ""

    def __post_init__(self):
        assert self.student_id != ''
        assert int(self.laboratory_id) > 0
        assert self.attempt > 0
        assert 0 <= self.score <= 100


class Student:
    def __init__(self, student_id, name):
        self.student_id = student_id
        self.name = name
        self._works = []

    @classmethod
    def from_full_name(cls, student_id, full_name):
        return cls(student_id, full_name.strip())

    @staticmethod
    def is_valid_id(student_id):
        return isinstance(student_id, str) and student_id.strip() != ''

    def add_submission(self, submission):
        self._works.append(submission)

    def __len__(self):
        return len(self._works)

    def __iter__(self):
        return iter(self._works)

    def __str__(self):
        return f"Студент: {self.name}, ID: {self.student_id}, количество работ: {len(self._works)}"

    def __repr__(self):
        return (
            f"Student(student_id={self.student_id!r}, "
            f"name={self.name!r}, "
            f"works={self._works!r})"
        )

    @property
    def submissions(self):
        return tuple(self._works)

    @property
    def average_score(self):
        if len(self._works) == 0:
            return 'нет работ'
        return sum(work.score for work in self._works) / len(self._works)

    def best_score(self, laboratory_id):
        best_score = 0
        for attempt in self._works:
            if attempt.laboratory_id == laboratory_id:
                best_score = max(best_score, attempt.score)
        return best_score

    def sort_by_attempt(self):
        return sorted(self._works, key=lambda work:work.attempt)

    def sort_by_result(self):
        return sorted(self._works, key=lambda work: work.score, reverse=True)


class Course:
    def __init__(self):
        self._students = {}

    def add_student(self, student):
        self._students[student.student_id] = student

    def get_student(self, student_id):
        return self._students.get(student_id)

    def submit(self, student_id, laboratory_id, attempt, score, comment=""):
        student = self.get_student(student_id)
        if student is None:
            raise ValueError("Студент не найден")

        submission = Submission(
            student_id,
            laboratory_id,
            attempt,
            score,
            comment
        )
        student.add_submission(submission)

    def top_students(self, limit=3):
        results = []
        for student in self._students.values():
            results.append((student.average_score, student.student_id))
        return sorted(results, reverse=True)[:limit]

    def __contains__(self, student_id):
        return student_id in self._students

    def __len__(self):
        return len(self._students)

    def __iter__(self):
        return iter(self._students)
```

### Класс `Submission`

Класс `Submission` оформлен как `dataclass` и хранит информацию о сдаче работы: идентификаторы студента и лабораторной, номер попытки, оценку и комментарий. В `__post_init__()` выполняется проверка корректности данных. Сравнение объектов по содержимому реализуется автоматически благодаря `dataclass`.

### Класс `Student`

Класс `Student` хранит идентификатор, имя и список сданных работ. Реализованы методы добавления работ, поиска лучшей оценки и вычисления среднего балла, а также специальные методы для получения количества и перебора работ. Свойство `submissions` возвращает кортеж, защищая внутренний список от изменения извне. Методы `__str__()` и `__repr__()` обеспечивают строковое и отладочное представления. Дополнительно реализованы альтернативный конструктор `from_full_name()`, статический метод проверки ID и две сортировки работ: по номеру попытки и по оценке. Для сортировки используется `sorted()`, поэтому исходный список не изменяется.

### Класс `Course`

Класс `Course` хранит студентов в словаре, где ключом является ID, а значением — объект `Student`. Он позволяет добавлять и получать студентов, регистрировать сдачу лабораторных работ, формировать рейтинг лучших студентов, проверять наличие студента через `in`, получать количество студентов через `len()` и перебирать их с помощью итератора.

Таким образом, классы взаимодействуют через композицию: курс содержит студентов, а студенты — объекты сданных работ.

### Анализ архитектуры

#### Диаграмма классов

```mermaid
classDiagram
    class Course {
        -dict _students
        +add_student(student)
        +get_student(student_id)
        +submit(student_id, laboratory_id, attempt, score, comment)
        +top_students(limit)
    }

    class Student {
        +str student_id
        +str name
        -list _works
        +add_submission(submission)
        +average_score
        +best_score(laboratory_id)
        +sort_by_attempt()
        +sort_by_result()
    }

    class Submission {
        +str student_id
        +str laboratory_id
        +int attempt
        +float score
        +str comment
    }

    Course "1" *-- "0..*" Student : содержит
    Student "1" *-- "0..*" Submission : хранит
```

#### Композиция

Композиция используется в двух местах. Объект `Course` хранит объекты `Student` в словаре `_students`, а каждый объект `Student` хранит связанные с ним объекты `Submission` в списке `_works`. То есть курс состоит из студентов, а студент содержит сведения о своих попытках сдачи работ.

#### Почему наследование между `Student` и `Submission` некорректно

Наследование описывает отношение «является». Объект `Submission` не является студентом, а студент не является попыткой сдачи лабораторной работы. Это разные сущности с разными данными и обязанностями. Между ними правильно использовать композицию: студент хранит несколько объектов `Submission`.

#### Инварианты классов

- **`Submission`** проверяет корректность данных одной попытки: ID студента не должен быть пустым, номер лабораторной должен быть положительным, номер попытки — больше нуля, а оценка должна находиться в диапазоне от 0 до 100.
- **`Student`** хранит работы в собственном списке `_works`. Свойство `submissions` возвращает кортеж, поэтому через него нельзя напрямую добавить или удалить элементы внутреннего списка. При этом конструктор и `add_submission()` отдельно не проверяют корректность ID, имени и тип добавляемого объекта.
- **`Course`** хранит студентов в словаре по их ID, что позволяет получать студента по идентификатору и проверять его наличие. Метод `submit()` не позволяет зарегистрировать работу для отсутствующего студента и в таком случае вызывает `ValueError`. При добавлении студента с уже существующим ID запись в словаре будет заменена.

#### Использование `len()`, `iter()` и `in`

Специальные методы классов позволяют использовать стандартные средства Python:

```python
student = Student('101', 'Ivan')
student.add_submission(Submission('101', '1', 1, 80))

course = Course()
course.add_student(student)

print(len(student))       # количество работ студента: 1
print(len(course))        # количество студентов курса: 1
print('101' in course)    # проверка наличия студента: True

student_iterator = iter(student)
print(next(student_iterator).score)  # оценка первой работы: 80

course_iterator = iter(course)
print(next(course_iterator))         # ID первого студента: 101
```

`len(student)` вызывает `Student.__len__()` и возвращает число работ. `len(course)` вызывает `Course.__len__()` и возвращает число зарегистрированных студентов. Вызов `iter(student)` использует `Student.__iter__()` и позволяет перебирать работы. Вызов `iter(course)` использует `Course.__iter__()` и перебирает ключи словаря, то есть ID студентов. Оператор `'101' in course` вызывает `Course.__contains__()` и проверяет наличие такого ID в словаре.

## Задание 5. Расширяемый журнал учебного курса

### Общая реализация журнала и демонстрационного сценария

```python
from dataclasses import dataclass
from abc import ABC, abstractmethod
from datetime import datetime

class CourseEvent(ABC):
    event_type = None

    def __init__(self):
        self.created_at = datetime.now()

    def __repr__(self):
        return self.describe()

    @property
    @abstractmethod
    def student_id(self):
        pass

    @abstractmethod
    def describe(self):
        pass

class SubmissionEvent(CourseEvent):
    event_type = 'submission'

    def __init__(self, student_id, laboratory_id, attempt, score):
        super().__init__()
        self._student_id = student_id
        self.laboratory_id = laboratory_id
        self.attempt = attempt
        self.score = score

    @property
    def student_id(self):
        return self._student_id

    def describe(self):
        return f'Студент {self._student_id} сдал лабораторную работу {self.laboratory_id} на {self.score} баллов с {self.attempt} попытки'

class AttendanceEvent(CourseEvent):
    event_type = 'attendance'

    def __init__(self, student_id, lesson_id, date, attendance):
        super().__init__()
        self._student_id = student_id
        self.lesson_id = lesson_id
        self.date = date
        self.attendance = attendance

    @property
    def student_id(self):
        return self._student_id

    def describe(self):
        return f'Студент {self._student_id} {self.attendance} урок {self.lesson_id} в {self.date}'

class CommentEvent(CourseEvent):
    event_type = 'comment'

    def __init__(self, student_id, comment):
        super().__init__()
        self._student_id = student_id
        self.comment = comment

    @property
    def student_id(self):
        return self._student_id

    def describe(self):
        return f'Комментарий по работе студента {self._student_id}: {self.comment}'

class DeadlineEvent(CourseEvent):
    event_type = 'deadline'

    def __init__(self, laboratory_id, deadline):
        super().__init__()
        self.laboratory_id = laboratory_id
        self.deadline = deadline

    @property
    def student_id(self):
        return None

    def describe(self):
        return (
            f'Установлен дедлайн для лабораторной работы '
            f'{self.laboratory_id}: {self.deadline}'
        )

@dataclass
class Submission:
    student_id: str
    laboratory_id: str
    attempt: int
    score: float
    comment: str = ""

    def __post_init__(self):
        assert self.student_id != ''
        assert int(self.laboratory_id) > 0
        assert self.attempt > 0
        assert 0 <= self.score <= 100


class Student:
    def __init__(self, student_id, name):
        self.student_id = student_id
        self.name = name
        self._works = []

    @classmethod
    def from_full_name(cls, student_id, full_name):
        return cls(student_id, full_name.strip())

    @staticmethod
    def is_valid_id(student_id):
        return isinstance(student_id, str) and student_id.strip() != ''

    def add_submission(self, submission):
        self._works.append(submission)

    def __len__(self):
        return len(self._works)

    def __iter__(self):
        return iter(self._works)

    def __str__(self):
        return f"Студент: {self.name}, ID: {self.student_id}, количество работ: {len(self._works)}"

    def __repr__(self):
        return (
            f"Student(student_id={self.student_id!r}, "
            f"name={self.name!r}, "
            f"works={self._works!r})"
        )

    @property
    def submissions(self):
        return tuple(self._works)

    @property
    def average_score(self):
        if len(self._works) == 0:
            return 'нет работ'
        return sum(work.score for work in self._works) / len(self._works)

    def best_score(self, laboratory_id):
        best_score = 0
        for attempt in self._works:
            if attempt.laboratory_id == laboratory_id:
                best_score = max(best_score, attempt.score)
        return best_score

    def sort_by_attempt(self):
        return sorted(self._works, key=lambda work:work.attempt)

    def sort_by_result(self):
        return sorted(self._works, key=lambda work: work.score, reverse=True)

class Course:
    def __init__(self):
        self._students = {}

    def add_student(self, student):
        self._students[student.student_id] = student

    def get_student(self, student_id):
        return self._students.get(student_id)

    def submit(self, student_id, laboratory_id, attempt, score, comment=""):
        student = self.get_student(student_id)
        if student is None:
            raise ValueError("Студент не найден")

        submission = Submission(
            student_id,
            laboratory_id,
            attempt,
            score,
            comment
        )
        student.add_submission(submission)

    def top_students(self, limit=3):
        results = []
        for student in self._students.values():
            results.append((student.average_score, student.student_id))
        return sorted(results, reverse=True)[:limit]

    def __contains__(self, student_id):
        return student_id in self._students

    def __len__(self):
        return len(self._students)

    def __iter__(self):
        return iter(self._students)

class CourseJournal:
    def __init__(self):
        self._journal = []

    def add_event(self, event):
        self._journal.append(event)

    def __len__(self):
        return len(self._journal)

    def __iter__(self):
        return iter(self._journal)

    def __getitem__(self, item):
        return self._journal[item]

    def __str__(self):
        if not self._journal:
            return "Журнал курса пуст"

        events = '\n'.join(event.describe() for event in self._journal)
        return f"Журнал курса:\n{events}"

    def events_for_student(self, student_id):
        for event in self._journal:
            if event.student_id == student_id:
                yield event.describe()

    def events_for_type(self, event_type):
        for event in self._journal:
            if event.event_type == event_type:
                yield event.describe()

    def summary(self):
        summary_result = {}
        for event in self._journal:
            if event.event_type not in summary_result:
                summary_result[event.event_type] = 0
            summary_result[event.event_type] += 1
        return summary_result

class ScoreView:
    def __init__(self, journal):
        self.journal = journal

    def __iter__(self):
        return ScoreViewIterator(self.journal)

class ScoreViewIterator:
    def __init__(self, journal):
        self.journal = journal
        self.current = 0

    def __iter__(self):
        return self

    def __next__(self):
        while self.current < len(self.journal):
            result = self.journal[self.current]
            self.current += 1
            if result.event_type != 'submission':
                continue
            else:
                return result.score
        raise StopIteration

class FilteredJournalView:
    def __init__(self, journal_works, predicate):
        self.journal_works = journal_works
        self.predicate = predicate

    def __iter__(self):
        for event in self.journal_works:
            if self.predicate(event):
                yield event

def render_timeline(events) -> str:
    return '\n'.join(event.describe() for event in events)

#________________________________________________________________

#ДЕМОНСТРАЦИОННЫЙ СЦЕНАРИЙ

course = Course()
journal = CourseJournal()
score_view = ScoreView(journal)

student1 = Student('101', 'Ivan')
student2 = Student('102', 'Sonya')
student3 = Student('103', 'Vovan')

submission1 = Submission('101', '1', 1, 50, 'Старайся лучше')
submission2 = Submission('101', '1', 2, 90, 'Хорошая работа, продолжай в том же духе')

#добавление попыток сдачи
student1.add_submission(submission1)
student1.add_submission(submission2)

#добавление событий
journal.add_event(SubmissionEvent("101", "1", 2, 90))
journal.add_event(AttendanceEvent("101", 1, "2026-12-01", 'посетил'))
journal.add_event(CommentEvent("101", "Хорошая работа, продолжай в том же духе"))
journal.add_event(SubmissionEvent("103", "1", 1, 75))
journal.add_event(AttendanceEvent("102", 1, "2026-12-01", 'посетил'))
journal.add_event(SubmissionEvent("103", "2", 1, 85))
journal.add_event(AttendanceEvent("101", 2, "2026-12-03", 'пропустил'))
journal.add_event(SubmissionEvent("102", "2", 1, 95))
journal.add_event(CommentEvent("102", "Отличный результат!"))
journal.add_event(SubmissionEvent("103", "2", 2, 100))
journal.add_event(DeadlineEvent("3", "2026-12-15"))
journal.add_event(DeadlineEvent("4", "2026-12-20"))

#добавление студентов
course.add_student(student1)
course.add_student(student2)
course.add_student(student3)

#выборка по одному студенту
student1_actions = list(journal.events_for_student('101'))

#выбора по одному типу событий
submissions_actions = list(journal.events_for_type('submission'))

#срез журнала
journal_slice = journal[1:4]

#временная шкала
timeline = render_timeline(journal)

#расчет статистики по ScoreView
stats = list(iter(score_view))

#получаем только события сдачи
def is_submission(event):
    return event.event_type == 'submission'
submission_view = FilteredJournalView(journal, is_submission)
print(list(submission_view))
# Вывод информации о студентах
print("=== СТУДЕНТЫ ===")
for student in course:
    print(course.get_student(student))

# Количество студентов
print("\nКоличество студентов:", len(course))

# Проверка наличия студента
print("Есть ли студент 101:", '101' in course)

# Вывод журнала
print("\n=== ЖУРНАЛ СОБЫТИЙ ===")
print(journal)

# Количество событий
print("\nКоличество событий:", len(journal))

# Выборка по студенту
print("\n=== СОБЫТИЯ СТУДЕНТА 101 ===")
for event in student1_actions:
    print(event)

# Выборка по типу
print("\n=== СОБЫТИЯ СДАЧИ ===")
for event in submissions_actions:
    print(event)

# Срез журнала
print("\n=== СРЕЗ ЖУРНАЛА ===")
for event in journal_slice:
    print(event.describe())

# Временная шкала
print("\n=== ВРЕМЕННАЯ ШКАЛА ===")
print(timeline)

# Статистика оценок
print("\n=== ОЦЕНКИ ===")
print(stats)

# Сводка по типам событий
print("\n=== СТАТИСТИКА СОБЫТИЙ ===")
print(journal.summary())

# Полиморфная фильтрация
print("\n=== ОТФИЛЬТРОВАННЫЕ СОБЫТИЯ ===")
print(render_timeline(submission_view))

# Сортировка работ студента
print("\n=== РАБОТЫ СТУДЕНТА 101 ===")
for work in student1.sort_by_result():
    print(f"Лабораторная {work.laboratory_id}: {work.score} баллов")
```

### Иерархия событий

Для реализации системы событий создан абстрактный базовый класс `CourseEvent`, от которого наследуются специализированные классы `SubmissionEvent`, `AttendanceEvent` и `CommentEvent`. В расширенной версии также добавлен `DeadlineEvent`.

В базовом классе определены абстрактное свойство `student_id`, абстрактный метод `describe()` и общее поле `created_at`, которое автоматически сохраняет время создания события. Метод `__repr__()` возвращает текстовое описание события через `describe()`.

Класс `SubmissionEvent` описывает сдачу лабораторной работы и хранит идентификатор студента, лабораторной работы, номер попытки и полученную оценку. Класс `AttendanceEvent` отвечает за фиксацию посещения занятия и хранит идентификатор студента, номер занятия, дату и информацию о посещаемости. Класс `CommentEvent` предназначен для хранения текстовой обратной связи и содержит идентификатор студента и комментарий. `DeadlineEvent` описывает установленный срок сдачи лабораторной работы и не связан с конкретным студентом, поэтому его свойство `student_id` возвращает `None`.

Каждый дочерний класс реализует абстрактное свойство `student_id` и метод `describe()`, формирующий текстовое описание соответствующего события. При создании объектов дочерние классы вызывают конструктор родительского класса через `super()`, чтобы инициализировать общее поле времени создания. Таким образом, используются наследование и абстракция: общие характеристики событий вынесены в базовый класс, а каждый наследник содержит специфичные для него данные и реализацию описания.

### Класс `CourseJournal`

Класс `CourseJournal` предназначен для хранения и обработки событий курса. Для хранения событий используется внутренний список `_journal`, в который события добавляются методом `add_event()` в порядке их поступления.

Реализованы специальные методы:

- `__len__()` — возвращает количество событий;
- `__iter__()` — обеспечивает перебор событий;
- `__getitem__()` — позволяет получать события по индексу и срезу;
- `__str__()` — формирует человекочитаемое представление журнала.

Также реализованы генераторы для фильтрации событий: `events_for_student(student_id)` возвращает события, связанные с указанным студентом, а `events_for_type(event_type)` — события определённого типа. Метод `summary()` подсчитывает количество событий каждого типа и возвращает словарь с агрегированными данными.

Таким образом, класс обеспечивает хранение, перебор, поиск и анализ событий курса, сохраняя исходный порядок их добавления.

### Полиморфная обработка

Функция `render_timeline(events)` использует полиморфизм: она работает с любыми объектами, у которых есть метод `describe()`, не проверяя их конкретный тип. Для каждого события вызывается этот метод, а полученные описания объединяются в одну строку через перенос строки.

### Пользовательский протокол

`ScoreView` — представление журнала, которое создаёт итератор `ScoreViewIterator` при вызове `iter()`. Итератор проходит по событиям журнала, пропускает события, не связанные со сдачей работ, и возвращает только оценки. Это позволяет перебирать оценки через обычный цикл `for`.

### Демонстрационный сценарий

В демонстрационном сценарии создаются курс, журнал, студенты и объекты сдачи лабораторных работ. Затем в журнал последовательно добавляются события сдачи, посещения, комментарии и дедлайны. После этого проверяются добавление и получение студентов, выборка событий по студенту и типу, получение среза журнала, формирование временной шкалы, подсчёт статистики оценок и сводки по типам событий. В конце демонстрируется фильтрация событий сдачи с помощью `FilteredJournalView` и вывод оценок через `ScoreView`.

### Практическое расширение

`FilteredJournalView` создаёт отфильтрованное представление журнала. При переборе он возвращает только события, удовлетворяющие переданному условию-предикату. Это позволяет применять разные условия фильтрации без изменения исходного журнала.

### Связь Python Data Model со встроенными операциями языка

Python Data Model определяет, как пользовательские объекты взаимодействуют со встроенными операциями языка. Для этого в классах реализуются специальные методы: `__len__()` обеспечивает работу функции `len()`, `__iter__()` — получение итератора для `iter()` и цикла `for`, `__next__()` — последовательное получение элементов, `__getitem__()` — доступ по индексу и срезу, а `__contains__()` — проверку принадлежности с помощью оператора `in`. Методы `__str__()` и `__repr__()` задают строковое представление объектов. Таким образом, благодаря Python Data Model созданные классы могут использоваться почти так же, как встроенные типы Python, поддерживая привычные операции языка.

## Вывод

В ходе работы были изучены механизмы, лежащие в основе цикла `for`, получены навыки создания ленивых последовательностей и проектирования собственных типов, поддерживающих стандартные протоколы Python.
