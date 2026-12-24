import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile
from course_tracker import Course


def save_course(course, filename='data.json'):
    target = Path(filename)
    state = course.to_dict()
    temporary_path = None
    try:
        with NamedTemporaryFile(
            mode='w',
            encoding='utf-8',
            dir=target.parent,
            prefix=f'.{target.name}.',
            suffix='.tmp',
            delete=False,
        ) as file:
            temporary_path = Path(file.name)
            json.dump(state, file, ensure_ascii=False, indent=4, allow_nan=False)
            file.flush()
            os.fsync(file.fileno())
        os.replace(temporary_path, target)
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)


def load_course(filename='data.json'):
    try:
        with open(filename, 'r', encoding='utf-8') as file:
            data = json.load(file)
    except FileNotFoundError:
        return Course()

    return Course.from_dict(data)