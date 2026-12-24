from datetime import date, datetime
from math import isfinite

class Student:
    def __init__(self, student_id, name, group):
        self.student_id = student_id
        self.name = name
        self.group = group
        self.registration_date = datetime.now()
        self.status = 'active'
        self.works = []
        self.validate()

    def validate(self):
        if not self.student_id or any(c.isspace() for c in self.student_id):
            raise ValueError("Некорректный ID студента")

        if not self.name.strip():
            raise ValueError("Имя не может быть пустым")

        if not self.group.strip():
            raise ValueError("Группа не может быть пустой")

    def average_score(self):
        if len(self.works) == 0:
            return 0
        sum_points = 0
        for work in self.works:
            sum_points += work.result
        return sum_points / len(self.works)

    def best_score(self):
        return max((work.result for work in self.works),default=0)

    def last_result(self, work_id):
        submissions = [
            submission
            for submission in self.works
            if submission.work_id == work_id
        ]
        if not submissions:
            return None
        last_submission = max(
            submissions,
            key=lambda submission: submission.attempt_number
        )
        return last_submission.result

    def attempts_count(self, work_id):
        attempts_count = 0
        for work in self.works:
            if work.work_id == work_id:
                attempts_count += 1
        return attempts_count

    def get_works_submissions(self):
        works_progress = {}
        for work in self.works:
            if work.work_id not in works_progress:
                works_progress[work.work_id] = []
            works_progress[work.work_id].append(work)
        return works_progress

    def works_progress(self, all_works):
        accepted_works = 0
        works_progress = self.get_works_submissions()
        for work_id, submissions in works_progress.items():
            for submission in submissions:
                if submission.status == 'accepted':
                    accepted_works += 1
                    break
        return f'Сдано {accepted_works} / {all_works} работ'

    def missing_works(self, all_works):
        missing_works = []
        works_submissions = self.get_works_submissions()
        for work_id in all_works:
            if work_id not in works_submissions:
                missing_works.append(work_id)
                continue
            submissions = works_submissions[work_id]
            if not any(submission.status == 'accepted' for submission in submissions):
                missing_works.append(work_id)
        return missing_works

    def deactivate_student(self):
        self.status = 'inactive'

    def activate_student(self):
        self.status = 'active'

    def to_dict(self):
        return {
            'student_id': self.student_id,
            'name': self.name,
            'group': self.group,
            'registration_date': self.registration_date.isoformat(),
            'status': self.status,
            'works': [
                submission.to_dict()
                for submission in self.works
            ]
        }

    @classmethod
    def from_dict(cls, data):
        student = cls(
            data['student_id'],
            data['name'],
            data['group']
        )
        student.registration_date = datetime.fromisoformat(data['registration_date'])
        student.status = data['status']
        if student.status not in ('active', 'inactive'):
            raise ValueError("Некорректный статус сохранённого студента")
        student.works = [Submission.from_dict(submission) for submission in data['works']]
        return student

class Work:
    def __init__(self, work_id, name, summary, max_score, deadline, tags):
        self.work_id = work_id
        self.name = name
        self.summary = summary
        self.max_score = max_score
        self.deadline = deadline
        self.tags = {tag.strip().lower() for tag in tags}
        self.validate()

    def validate(self):
        if not self.work_id or any(c.isspace() for c in self.work_id):
            raise ValueError("Некорректный ID работы")

        if not self.name.strip():
            raise ValueError("Название не может быть пустым")

        if not isfinite(self.max_score) or self.max_score <= 0:
            raise ValueError("Максимальный балл должен быть положительным")

        if '' in self.tags:
            raise ValueError("Тег не может быть пустым")

    def to_dict(self):
        return {
            'work_id': self.work_id,
            'name': self.name,
            'summary': self.summary,
            'max_score': self.max_score,
            'deadline': self.deadline.isoformat(),
            'tags': sorted(self.tags)
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            data['work_id'],
            data['name'],
            data['summary'],
            data['max_score'],
            date.fromisoformat(data['deadline']),
            data['tags']
        )

class Submission:
    def __init__(self, student_id, work_id, result, comments):
        self.student_id = student_id
        self.work_id = work_id
        self.attempt_number = 0
        self.result = result
        self.date = datetime.now()
        self.comments = comments
        self.rejection_reason = None
        self.status = 'submitted'
        self.validate()

    def validate(self):
        if self.attempt_number < 0:
            raise ValueError("Некорректный номер попытки")

        if not isfinite(self.result) or self.result < 0:
            raise ValueError("Балл должен быть конечным и неотрицательным")

        if self.status not in ['submitted', 'accepted', 'rejected']:
            raise ValueError("Некорректный статус попытки")

    def to_dict(self):
        return {
            'student_id': self.student_id,
            'work_id': self.work_id,
            'attempt_number': self.attempt_number,
            'result': self.result,
            'date': self.date.isoformat(),
            'comments': self.comments,
            'rejection_reason': self.rejection_reason,
            'status': self.status,
        }

    @classmethod
    def from_dict(cls, data):
        submission = cls(
            data['student_id'],
            data['work_id'],
            data['result'],
            data['comments']
        )
        submission.attempt_number = data['attempt_number']
        submission.date = datetime.fromisoformat(data['date'])
        submission.status = data['status']
        submission.rejection_reason = data.get(
            'rejection_reason',
            submission.comments if submission.status == 'rejected' else None,
        )
        if type(submission.attempt_number) is not int or submission.attempt_number < 1:
            raise ValueError("Некорректный номер сохранённой попытки")
        submission.validate()
        return submission

class Course:
    def __init__(self):
        self.students = {}
        self.works = {}

    def add_student(self, student):
            if student.student_id in self.students:
                raise ValueError("Студент с таким ID уже существует")
            self.students[student.student_id] = student

    def students_list(self, order=None):
        keys = {'name': 'name', 'group': 'group', 'id': 'student_id'}
        if order is None:
            return list(self.students.values())
        if order not in keys:
            raise ValueError("Допустимые поля сортировки: name, group, id")
        return sorted(
            self.students.values(),
            key=lambda student: (getattr(student, keys[order]).casefold(), student.student_id),
        )

    def add_work(self, work):
        if work.work_id in self.works:
            raise ValueError("Работа с таким ID уже существует")
        self.works[work.work_id] = work

    def works_list(self):
        return list(self.works.values())

    def get_student(self, student_id):
        return self.students.get(student_id)

    def add_submission(self, student, submission):
        if student.student_id not in self.students:
            raise ValueError("Такого студента не существует")
        if submission.work_id not in self.works:
            raise ValueError("Такой работы не существует")

        student = self.students[student.student_id]

        if student.status != 'active':
            raise ValueError("Студент неактивен")
        if submission.student_id != student.student_id:
            raise ValueError("Попытка принадлежит другому студенту")
        if not 0 <= submission.result <= self.works[submission.work_id].max_score:
            raise ValueError("Недопустимый балл за работу")

        submission.attempt_number = 1 + max(
            (attempt.attempt_number for attempt in student.works if attempt.work_id == submission.work_id),
            default=0,
        )
        submission.date = datetime.now()
        submission.status = 'submitted'
        student.works.append(submission)

    def get_submission(self, student_id, work_id, attempt_number):
        student = self.get_student(student_id)
        if student is None:
            return None
        for submission in student.works:
            if (submission.work_id == work_id
                    and submission.attempt_number == attempt_number):
                return submission
        return None

    def accept_submission(self, student_id, work_id, attempt_number):
        submission = self.get_submission(student_id, work_id, attempt_number)
        if submission is None:
            raise ValueError("Попытка не найдена")
        submission.status = 'accepted'
        submission.rejection_reason = None

    def reject_submission(self, student_id, work_id, attempt_number, reason):
        submission = self.get_submission(student_id, work_id, attempt_number)
        if submission is None:
            raise ValueError("Попытка не найдена")
        submission.status = 'rejected'
        submission.rejection_reason = reason

    def get_student_history(self, student_id):
        student = self.get_student(student_id)
        if student is None:
            raise ValueError("Студент не найден")
        return student.works

    def get_work_submissions(self, work_id):
        submissions = []
        for student in self.students.values():
            for submission in student.works:
                if submission.work_id == work_id:
                    submissions.append(submission)
        return submissions

    def results_range(self, work_id):
        results_range = {
            '0–60': 0,
            '>60–75': 0,
            '>75–90': 0,
            '>90': 0
        }
        for student in self.students.values():
            result = student.last_result(work_id)
            if result is None:
                continue
            if result <= 60:
                results_range['0–60'] += 1
            elif result <= 75:
                results_range['>60–75'] += 1
            elif result <= 90:
                results_range['>75–90'] += 1
            else:
                results_range['>90'] += 1
        return results_range

    def students_rating(self):
        rating = []
        for student in self.students.values():
            rating.append((student.student_id, student.average_score()))
        rating.sort(key=lambda student: student[1], reverse=True)
        return rating

    def top_students(self, count):
        if count < 1:
            raise ValueError("Количество студентов должно быть положительным")
        rating = self.students_rating()
        if count >= len(rating):
            return rating
        cutoff = rating[count - 1][1]
        return [entry for entry in rating if entry[1] >= cutoff]

    def group_students_rating(self, group):
        rating = []
        for student in self.students.values():
            if student.group == group:
                rating.append((student.student_id, student.average_score()))
        rating.sort(key=lambda student: student[1], reverse=True)
        return rating

    def work_rating(self, work_id):
        rating = []
        for student in self.students.values():
            result = student.last_result(work_id)
            if result is not None:
                rating.append((student.student_id, result))
        rating.sort(key=lambda student: student[1], reverse=True)
        return rating

    def work_average_score(self, work_id):
        total_score = 0
        submissions = self.get_work_submissions(work_id)
        count_submissions = len(submissions)
        for submission in submissions:
            total_score += submission.result
        if count_submissions == 0:
            return None
        return total_score / count_submissions

    def work_best_score(self, work_id):
        return max((work.result for work in self.get_work_submissions(work_id)),default=0)

    def get_work(self, work_id):
        return self.works.get(work_id)

    def search_students(self, name):
        result = []
        for student in self.students.values():
            if name.strip().lower() in student.name.lower():
                result.append(student)
        return result

    def search_works(self, query):
        query = query.strip().lower()
        found_works = []
        for work in self.works.values():
            if (query in work.name.lower()
                    or query in work.summary.lower()
                    or any(query in tag.lower() for tag in work.tags)):
                found_works.append(work)
        return found_works

    def student_report(self, student_id):
        student = self.get_student(student_id)
        if student is None:
            raise ValueError("Студент не найден")
        return {
            'student_id': student.student_id,
            'name': student.name,
            'group': student.group,
            'status': student.status,
            'average_score': student.average_score(),
            'best_score': student.best_score(),
            'progress': student.works_progress(len(self.works)),
            'missing_works': student.missing_works(self.works),
            'attempts_count': len(student.works)
        }

    def group_report(self, group):
        group_students = [student for student in self.students.values() if student.group == group]
        count_of_students = len(group_students)
        max_point = max((student.best_score() for student in group_students),default=0)
        all_works_students = sum(1 for student in group_students if not student.missing_works(self.works))
        group_rating = self.group_students_rating(group)
        return {
            'group': group,
            'count': count_of_students,
            'max_point': max_point,
            'all_works_students': all_works_students,
            'rating': group_rating
        }

    def groups_report(self):
        groups = sorted({student.group for student in self.students.values()})
        return [self.group_report(group) for group in groups]

    def work_report(self, work_id):
        work = self.get_work(work_id)
        if work is None:
            raise ValueError("Работа не найдена")
        return {
            'work_id': work_id,
            'results_range': self.results_range(work_id),
            'rating': self.work_rating(work_id),
            'submissions_count': len(self.get_work_submissions(work_id)),
            'average_score': self.work_average_score(work_id),
            'best_score': self.work_best_score(work_id)
        }

    def missing_report(self):
        missing_students = []
        count_missing = 0
        for student in self.students.values():
            missing_works = student.missing_works(self.works)
            if missing_works:
                missing_students.append({
                    'student_id': student.student_id,
                    'name': student.name,
                    'group': student.group,
                    'missing_works': missing_works,
                    'count_missing': len(missing_works)
                })
                count_missing += len(missing_works)
        return {
            'missing_students': missing_students,
            'count_missing': count_missing,
            'count_missing_students': len(missing_students)
        }

    def to_dict(self):
        return {
            'students': {
                student_id: student.to_dict()
                for student_id, student in self.students.items()
            },
            'works': {
                work_id: work.to_dict()
                for work_id, work in self.works.items()
            }
        }

    @classmethod
    def from_dict(cls, data):
        course = cls()
        for work_data in data['works'].values():
            work = Work.from_dict(work_data)
            course.add_work(work)
        for student_data in data['students'].values():
            student = Student.from_dict(student_data)
            attempts = set()
            for submission in student.works:
                work = course.get_work(submission.work_id)
                if submission.student_id != student.student_id or work is None:
                    raise ValueError("Сохранённая попытка ссылается на другого студента или неизвестную работу")
                if submission.result > work.max_score:
                    raise ValueError("Недопустимый балл сохранённой попытки")
                key = (submission.work_id, submission.attempt_number)
                if key in attempts:
                    raise ValueError("Повторный номер сохранённой попытки")
                attempts.add(key)
            course.add_student(student)
        return course


if __name__ == '__main__':
    from cli import main

    raise SystemExit(main())
