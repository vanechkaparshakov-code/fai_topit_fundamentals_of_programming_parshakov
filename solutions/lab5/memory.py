import sys
import tracemalloc

from import_export import iter_report


def format_memory(size):
    return f'{size / 1024:.2f} КБ'


def memory_report(course):
    students_count = len(course.students)
    works_count = len(course.works)

    submissions_count = sum(
        len(student.works)
        for student in course.students.values()
    )

    students_size = sys.getsizeof(course.students)
    works_size = sys.getsizeof(course.works)

    submissions_size = sum(
        sys.getsizeof(student.works)
        for student in course.students.values()
    )

    tags_size = sum(
        sys.getsizeof(work.tags)
        for work in course.works.values()
    )

    current, peak = tracemalloc.get_traced_memory()

    print('========== Анализ памяти ==========')

    print('\nКоличество объектов:')
    print(f'Студенты: {students_count}')
    print(f'Работы: {works_count}')
    print(f'Попытки: {submissions_count}')

    print('\nРазмер внешних коллекций:')
    print(f'Словарь студентов: {format_memory(students_size)}')
    print(f'Словарь работ: {format_memory(works_size)}')
    print(f'Списки попыток: {format_memory(submissions_size)}')
    print(f'Множества тегов: {format_memory(tags_size)}')

    total_size = (
        students_size
        + works_size
        + submissions_size
        + tags_size
    )

    print(f'Суммарный размер коллекций: {format_memory(total_size)}')

    print('\nПамять tracemalloc:')
    print(f'Текущая память: {format_memory(current)}')
    print(f'Пиковая память: {format_memory(peak)}')


def memory_profile(course):
    # Измерение памяти при создании списка
    tracemalloc.reset_peak()
    baseline, _ = tracemalloc.get_traced_memory()

    report_list = list(iter_report(course))

    _, list_peak = tracemalloc.get_traced_memory()

    list_memory = max(0, list_peak - baseline)
    list_size = sys.getsizeof(report_list)
    list_count = len(report_list)

    del report_list

    # Измерение памяти при использовании генератора
    tracemalloc.reset_peak()
    baseline, _ = tracemalloc.get_traced_memory()

    report_generator = iter_report(course)

    generator_size = sys.getsizeof(report_generator)

    generator_count = sum(
        1 for _ in report_generator
    )

    _, generator_peak = tracemalloc.get_traced_memory()

    generator_memory = max(0, generator_peak - baseline)

    del report_generator

    print('========== Профилирование памяти ==========')

    print('\nОтчёт списком:')
    print(f'Количество записей: {list_count}')
    print(f'Размер списка: {format_memory(list_size)}')
    print(f'Дополнительная пиковая память: {format_memory(list_memory)}')

    print('\nОтчёт генератором:')
    print(f'Количество записей: {generator_count}')
    print(f'Размер генератора: {format_memory(generator_size)}')
    print(f'Дополнительная пиковая память: {format_memory(generator_memory)}')

    if list_memory > 0:
        difference = (
            (list_memory - generator_memory)
            / list_memory * 100
        )

        print(f'\nЭкономия памяти: {difference:.2f}%')