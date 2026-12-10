class StepRange:
    def __init__(self, start, stop, step):
        assert step != 0

        self.start = start
        self.stop = stop
        self.step = step

    def __iter__(self):
        return StepRangeIterator(self.start, self.stop, self.step)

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

print(list(StepRange(0, 5, 1)),
list(StepRange(5, 0, -1)),
list(StepRange(0, 0, 1)),
list(StepRange(0, 5, -1)))

step_range = StepRange(1, 10, 2)

it1 = iter(step_range)
it2 = iter(step_range)
print(next(it1))
print(next(it2))
print(next(it1))
print(next(it2))
print(next(it1))
print(next(it2))







