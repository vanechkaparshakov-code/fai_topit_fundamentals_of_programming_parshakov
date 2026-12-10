values = [10, 20, 30]
iterator = iter(values)

print(iterator is values)
print(iter(iterator) is iterator)
print(next(iterator))
print(next(iterator))
print(next(iterator))
# print(next(iterator))

def consume(iterable) -> list:
    iterator = iter(iterable)
    result_iter = []
    while True:
        try:
            result_iter.append(next(iterator))
        except StopIteration:
            break
    return result_iter

arr = [1,2,3]
iterr = iter(arr)
# print(iterr)
arr_0 = next(iterr)
#
print(consume([1,2,3]))
print(consume((1,2,3)))
print(consume('123'))
print(consume(range(1,4)))
print(consume(iterr))

print(consume([1,2,3]))
print(consume(iterr))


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

print(list(my_enumerate([1,2], 0)))
print(list(my_enumerate('12', 0)))
print(list(my_enumerate([x for x in range(2)], 0)))

print(list(my_zip([1,2], [3,4])))
print(list(my_zip('12', '34')))
print(list(my_zip([x for x in range(2)], [y for y in range(3,6)])))
