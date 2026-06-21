import json
import os
import tempfile
from pathlib import Path


CAMP_TYPES = ["生存技能", "团队协作", "自然探索", "领导力", "综合"]
DATA_FILE = str(Path.home() / ".adventure_base.json")


def get_default_data():
    return {
        "camps": {},
        "enrollments": {},
        "logs": {}
    }


def load_data():
    if not os.path.exists(DATA_FILE):
        return get_default_data()
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        for key in get_default_data():
            if key not in data:
                data[key] = get_default_data()[key]
        return data
    except (json.JSONDecodeError, IOError):
        return get_default_data()


def save_data(data):
    dir_name = os.path.dirname(DATA_FILE)
    if dir_name and not os.path.exists(dir_name):
        os.makedirs(dir_name, exist_ok=True)
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


class Transaction:
    def __init__(self):
        self.data = None
        self.committed = False

    def __enter__(self):
        self.data = load_data()
        return self.data

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is None and not self.committed:
            save_data(self.data)
            self.committed = True
        return False
