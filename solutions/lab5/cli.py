import shlex
from course_tracker import Student, Work, Submission
from storage import save_course, load_course
from datetime import date
from pprint import pprint
from import_export import (
    import_students,
    import_submissions,
    print_import_result,
    export_json,
    export_csv
)
import tracemalloc
from memory import memory_report, memory_profile
from snapshots import SnapshotManager
from copy import deepcopy
import csv

def is_mutating_command(args):
    if not args:
        return False

    command = tuple(args[:2])

    mutating_commands = {
        ('student', 'add'),
        ('student', 'activate'),
        ('student', 'deactivate'),
        ('lab', 'add'),
        ('submission', 'accept'),
        ('submission', 'reject'),
        ('import', 'students'),
        ('import', 'submissions'),
        ('snapshot', 'restore')
    }

    return args[0] == 'submit' or command in mutating_commands



def run(course, snapshot_manager):
    print('CourseTracker 1.0')
    print('Введите help для просмотра команд.')
    while True:
        previous_state = None
        end_of_input = False
        try:
            try:
                command = input('course-tracker> ')
            except EOFError:
                command = 'exit'
                end_of_input = True
            args = shlex.split(command)

            if not args:
                continue

            if is_mutating_command(args):
                previous_state = deepcopy(course)

            if args[0] == 'exit':
                if len(args) != 1:
                    raise ValueError('Использование: exit')
                save_course(course)
                print('Данные сохранены')
                break

            elif args[0] == 'import':
                if len(args) != 3:
                    raise ValueError('Использование: import <students/submissions> <filename>')

                match args[1]:
                    case 'students':
                        print_import_result(import_students(course, args[2]))

                    case 'submissions':
                        print_import_result(import_submissions(course, args[2]))

                    case _:
                        raise ValueError('Неизвестный тип импорта')

            elif args[0] == 'export':
                if len(args) != 3:
                    raise ValueError('Использование: export <json/csv> <filename>')

                match args[1]:
                    case 'json':
                        export_json(course, args[2])

                    case 'csv':
                        export_csv(course, args[2])

                    case _:
                        raise ValueError('Неизвестный формат экспорта')

                print('Отчёт успешно экспортирован')

            elif args[0] == 'save':
                if len(args) != 1:
                    raise ValueError('Использование: save')
                save_course(course)
                print('Данные успешно сохранены')

            elif args[0] == 'snapshot':
                if len(args) != 2:
                    raise ValueError('Использование: snapshot <create/restore>')

                match args[1]:
                    case 'create':
                        snapshot_manager.create_snapshot(course)
                        print('Снимок состояния создан')

                    case 'restore':
                        course = snapshot_manager.restore_snapshot()
                        print('Состояние восстановлено')

                    case _:
                        raise ValueError('Неизвестная подкоманда snapshot')


            elif args[0] == 'undo':
                if len(args) != 1:
                    raise ValueError('Использование: undo')
                course = snapshot_manager.undo()
                print('Последнее изменение отменено')

            elif args[0] == 'memory':
                if len(args) == 1:
                    memory_report(course)

                elif len(args) == 2 and args[1] == 'profile':
                    memory_profile(course)

                else:
                    raise ValueError('Использование: memory [profile]')


            elif args[0] == 'help':
                if len(args) != 1:
                    raise ValueError('Использование: help')
                print("""
            ========== CourseTracker ==========

            Управление студентами:
              student add <id> <name> <group>       Добавить студента
              student list [name/group/id]        Список студентов
              student show <id>                   Информация о студенте
              student activate <id>               Активировать студента
              student deactivate <id>             Деактивировать студента
              student search <query>              Поиск студентов

            Управление лабораторными работами:
              lab add <id> <name> [summary] <max_score> <deadline> <tags>
                                                  Добавить работу
              lab list                            Список работ
              lab show <id>                       Информация о работе
              lab search <query>                  Поиск работ

            Управление попытками:
              submit <student_id> <work_id> <result> <comment>
                                                  Зарегистрировать попытку
              submission accept <student_id> <work_id> <attempt_number>
                                                  Принять попытку
              submission reject <student_id> <work_id> <attempt_number> <reason>
                                                  Отклонить попытку
              history <student_id>                История попыток

            Отчёты:
              report student <id>                 Отчёт по студенту
              report group [group]                Отчёты по группам
              report lab <id>                     Отчёт по работе (также report work)
              top <n>                             Рейтинг с учётом равных баллов
              exit                                Сохранить и завершить работу
              report missing                      Отчёт по задолженностям

            Импорт и экспорт:
              import students <filename>          Импорт студентов из CSV
              import submissions <filename>       Импорт попыток из CSV
              export json <filename>              Экспорт отчёта в JSON
              export csv <filename>               Экспорт отчёта в CSV
              save                                Сохранить данные
            
            История и отмена:
              snapshot create                     Создать снимок состояния
              snapshot restore                    Восстановить снимок
              undo                                Отменить последнее изменение
            
            Анализ памяти:
              memory                              Информация о памяти
              memory profile                      Сравнение списка и генератора

            Примечания:
              Аргументы с пробелами заключаются в кавычки.
              Дата указывается в формате YYYY-MM-DD.
              Теги перечисляются через запятую без пробелов.

            ===================================
            """)

            elif args[0] == 'student':
                if len(args) < 2:
                    raise ValueError('Не указана подкоманда student')
                match args[1]:

                    case 'add':
                        if len(args) != 5:
                            raise ValueError('Использование: student add <id> <name> <group>')
                        student = Student(args[2], args[3], args[4])
                        course.add_student(student)
                        print('Студент успешно добавлен')

                    case 'list':
                        if len(args) not in (2, 3):
                            raise ValueError('Использование: student list [name/group/id]')
                        students_list = course.students_list(args[2] if len(args) == 3 else 'name')
                        if not students_list:
                            print('Список студентов пуст')
                        else:
                            print('Список студентов:')
                            for student in students_list:
                                print(f'{student.student_id} | {student.name} | {student.group} | {student.status}')

                    case 'show':
                        if len(args) != 3:
                            raise ValueError('Использование: student show <id>')
                        student = course.get_student(args[2])
                        if student is None:
                            raise ValueError('Студент не найден')
                        print(f'ID: {student.student_id}')
                        print(f'Имя: {student.name}')
                        print(f'Группа: {student.group}')
                        print(f'Дата регистрации: {student.registration_date}')
                        print(f'Статус: {student.status}')

                    case 'deactivate':
                        if len(args) != 3:
                            raise ValueError('Использование: student deactivate <id>')
                        student = course.get_student(args[2])
                        if student is None:
                            raise ValueError('Студент не найден')
                        student.deactivate_student()
                        print('Студент деактивирован')

                    case 'activate':
                        if len(args) != 3:
                            raise ValueError('Использование: student activate <id>')
                        student = course.get_student(args[2])
                        if student is None:
                            raise ValueError('Студент не найден')
                        student.activate_student()
                        print('Студент активирован')

                    case 'search':
                        if len(args) != 3:
                            raise ValueError('Использование: student search <arg>')
                        search_result = course.search_students(args[2])
                        if not search_result:
                            print('Ничего не найдено')
                        else:
                            print('Результаты поиска:')
                            for student in search_result:
                                print(f'{student.student_id} | {student.name} | {student.group} | {student.status}')

                    case _:
                        raise ValueError('Неизвестная подкоманда student')

            elif args[0] == 'lab':

                if len(args) < 2:
                    raise ValueError('Не указана подкоманда lab')

                match args[1]:

                    case 'add':
                        if len(args) not in (7, 8):
                            raise ValueError(
                                'Использование: lab add <id> <name> [summary] <max_score> <deadline> <tags>'
                            )
                        score, deadline, tags = args[-3:]
                        work = Work(
                            args[2],
                            args[3],
                            args[4] if len(args) == 8 else '',
                            float(score),
                            date.fromisoformat(deadline),
                            tags.split(',')
                        )
                        course.add_work(work)
                        print('Работа успешно добавлена')

                    case 'list':
                        if len(args) != 2:
                            raise ValueError('Использование: lab list')
                        works_list = course.works_list()
                        if not works_list:
                            print('Список работ пуст')
                        else:
                            print('Список работ:')
                            for work in works_list:
                                print(f'{work.work_id} | {work.name} | {work.summary} | {work.max_score} | {work.deadline} | {", ".join(sorted(work.tags))}')

                    case 'show':
                        if len(args) != 3:
                            raise ValueError('Использование: lab show <id>')
                        work = course.get_work(args[2])
                        if work is None:
                            raise ValueError('Работа не найдена')
                        print(f'ID: {work.work_id}')
                        print(f'Название: {work.name}')
                        print(f'Описание: {work.summary}')
                        print(f'Максимальный балл: {work.max_score}')
                        print(f'Дедлайн: {work.deadline}')
                        print(f'Теги: {", ".join(sorted(work.tags))}')

                    case 'search':
                        if len(args) != 3:
                            raise ValueError('Использование: lab search <tag>')
                        search_result = course.search_works(args[2])
                        if not search_result:
                            print('Ничего не найдено')
                        else:
                            print('Результаты поиска:')
                            for work in search_result:
                                print(f'{work.work_id} | {work.name} | {work.summary} | {work.max_score} | {work.deadline} | {", ".join(sorted(work.tags))}')

                    case _:
                        raise ValueError('Неизвестная подкоманда lab')


            elif args[0] == 'submit':
                if len(args) != 5:
                    raise ValueError('Использование: submit <student_id> <work_id> <result> <comment>')
                student = course.get_student(args[1])
                if student is None:
                    raise ValueError('Студент не найден')
                submission = Submission(args[1], args[2], float(args[3]), args[4])
                course.add_submission(student, submission)
                print(f'Попытка №{submission.attempt_number} успешно зарегистрирована')


            elif args[0] == 'submission':
                if len(args) < 2:
                    raise ValueError('Не указана подкоманда submission')

                match args[1]:
                    case 'accept':
                        if len(args) != 5:
                            raise ValueError('Использование: submission accept <student_id> <work_id> <attempt_number>')
                        course.accept_submission(args[2], args[3], int(args[4]))
                        print('Попытка принята')

                    case 'reject':
                        if len(args) != 6:
                            raise ValueError('Использование: submission reject <student_id> <work_id> <attempt_number> <reason>')
                        course.reject_submission(args[2], args[3], int(args[4]), args[5])
                        print('Попытка отклонена')

                    case _:
                        raise ValueError('Неизвестная подкоманда submission')

            elif args[0] == 'history':
                if len(args) != 2:
                    raise ValueError('Использование: history <student_id>')
                history = course.get_student_history(args[1])
                if not history:
                    print('История попыток пуста')
                else:
                    print('История попыток:')
                    for submission in history:
                        print(
                            f'{submission.work_id} | '
                            f'Попытка №{submission.attempt_number} | '
                            f'Балл: {submission.result} | '
                            f'Дата: {submission.date} | '
                            f'Статус: {submission.status} | '
                            f'Комментарий: {submission.comments}'
                        )
                        if submission.rejection_reason:
                            print(f'Причина отклонения: {submission.rejection_reason}')


            elif args[0] == 'report':
                if len(args) < 2:
                    raise ValueError('Не указана подкоманда report')
                match args[1]:
                    case 'student':
                        if len(args) != 3:
                            raise ValueError('Использование: report student <id>')
                        report = course.student_report(args[2])
                        pprint(report, sort_dicts=False)

                    case 'group':
                        if len(args) not in (2, 3):
                            raise ValueError('Использование: report group [group]')
                        report = course.group_report(args[2]) if len(args) == 3 else course.groups_report()
                        pprint(report, sort_dicts=False)

                    case 'lab' | 'work':
                        if len(args) != 3:
                            raise ValueError('Использование: report lab <id>')
                        report = course.work_report(args[2])
                        pprint(report, sort_dicts=False)

                    case 'missing':
                        if len(args) != 2:
                            raise ValueError('Использование: report missing')
                        report = course.missing_report()
                        pprint(report, sort_dicts=False)

                    case _:
                        raise ValueError('Неизвестная подкоманда report')

            elif args[0] == 'top':
                if len(args) != 2:
                    raise ValueError('Использование: top <n>')
                for student_id, score in course.top_students(int(args[1])):
                    print(f'{student_id} | {score:.2f}')

            else:
                print('Неизвестная команда')

            if previous_state is not None:
                if previous_state.to_dict() != course.to_dict():
                    snapshot_manager.history.append(previous_state)

        except (ValueError, OSError, csv.Error) as error:
            if previous_state is not None:
                course = previous_state
            print(f'Ошибка: {error}')
            if end_of_input:
                return 1
    return 0


def main():
    try:
        course = load_course()
    except (ValueError, OSError, KeyError, TypeError) as error:
        print(f'Не удалось загрузить данные: {error}')
        return 1

    tracing_started = not tracemalloc.is_tracing()
    if tracing_started:
        tracemalloc.start()
    try:
        return run(course, SnapshotManager())
    except KeyboardInterrupt:
        print('\nРабота прервана.')
        return 130
    finally:
        if tracing_started:
            tracemalloc.stop()


if __name__ == '__main__':
    raise SystemExit(main())
