import csv
import json
from pathlib import Path
from math import isfinite

from course_tracker import Student, Submission


def import_students(course, filename):
    accepted = 0
    rejected = 0
    errors = []

    with open(filename, 'r', encoding='utf-8-sig', newline='') as file:
        reader = csv.DictReader(file)

        for row in reader:
            try:
                student = Student(
                    row['student_id'].strip(),
                    row['name'].strip(),
                    row['group'].strip()
                )

                course.add_student(student)
                accepted += 1

            except (ValueError, KeyError, TypeError, AttributeError) as error:
                rejected += 1
                errors.append(
                    f'Строка {reader.line_num}: {error}'
                )

    return {
        'accepted': accepted,
        'rejected': rejected,
        'errors': errors
    }


def import_submissions(course, filename):
    accepted = 0
    rejected = 0
    errors = []

    with open(filename, 'r', encoding='utf-8-sig', newline='') as file:
        reader = csv.DictReader(file)

        for row in reader:
            try:
                student_id = row['student_id'].strip()
                work_id = row['work_id'].strip()
                result = float(row['result'])

                if not isfinite(result):
                    raise ValueError('Некорректный балл')

                student = course.get_student(student_id)

                if student is None:
                    raise ValueError('Студент не найден')

                submission = Submission(
                    student_id,
                    work_id,
                    result,
                    row['comments']
                )

                course.add_submission(student, submission)
                accepted += 1

            except (ValueError, KeyError, TypeError, AttributeError) as error:
                rejected += 1
                errors.append(
                    f'Строка {reader.line_num}: {error}'
                )

    return {
        'accepted': accepted,
        'rejected': rejected,
        'errors': errors
    }


def print_import_result(result):
    print(f"Принято записей: {result['accepted']}")
    print(f"Отклонено записей: {result['rejected']}")

    if result['errors']:
        print('Причины отклонения:')

        for error in result['errors']:
            print(error)


def iter_report(course):
    for student in course.students.values():
        for submission in student.works:
            work = course.get_work(submission.work_id)

            yield {
                'student_id': student.student_id,
                'student_name': student.name,
                'group': student.group,
                'work_id': submission.work_id,
                'work_name': work.name if work else '',
                'attempt_number': submission.attempt_number,
                'result': submission.result,
                'status': submission.status,
                'date': submission.date.isoformat(),
                'comments': submission.comments,
                'rejection_reason': getattr(
                    submission, 'rejection_reason', None
                )
            }


def export_json(course, filename):
    path = Path(filename)
    path.parent.mkdir(parents=True, exist_ok=True)

    with open(path, 'w', encoding='utf-8') as file:
        json.dump(
            list(iter_report(course)),
            file,
            ensure_ascii=False,
            indent=4,
            allow_nan=False
        )


def export_csv(course, filename):
    path = Path(filename)
    path.parent.mkdir(parents=True, exist_ok=True)

    fieldnames = [
        'student_id',
        'student_name',
        'group',
        'work_id',
        'work_name',
        'attempt_number',
        'result',
        'status',
        'date',
        'comments',
        'rejection_reason'
    ]

    with open(path, 'w', encoding='utf-8-sig', newline='') as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)

        writer.writeheader()
        writer.writerows(iter_report(course))