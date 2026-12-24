from copy import deepcopy


class SnapshotManager:
    def __init__(self):
        self.history = []
        self.snapshot = None

    def remember(self, course):
        self.history.append(deepcopy(course))

    def undo(self):
        if not self.history:
            raise ValueError('Нет изменений для отмены')

        return self.history.pop()

    def create_snapshot(self, course):
        self.snapshot = deepcopy(course)

    def restore_snapshot(self):
        if self.snapshot is None:
            raise ValueError('Снимок ещё не создан')

        return deepcopy(self.snapshot)