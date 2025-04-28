import os

from Config.CheminIcons import base_path


def load_qss(filename):
    path = os.path.join(base_path, "..", "Config","Qss" ,filename)
    with open(path, "r") as f:
        return f.read()  # static function

