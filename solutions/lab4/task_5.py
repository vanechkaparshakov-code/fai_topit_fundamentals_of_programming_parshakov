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


