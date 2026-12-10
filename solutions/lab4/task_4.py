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







