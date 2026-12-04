"""Penyimpanan data berbasis CSV yang dipakai semua modul."""
import csv
import os

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")


def _path(filename):
    os.makedirs(DATA_DIR, exist_ok=True)
    return os.path.join(DATA_DIR, filename)


def read_rows(filename):
    path = _path(filename)
    if not os.path.exists(path):
        return []
    with open(path, mode="r", newline="", encoding="utf-8") as f:
        return [row for row in csv.reader(f) if row]


def write_rows(filename, rows):
    with open(_path(filename), mode="w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows(rows)


def append_row(filename, row):
    with open(_path(filename), mode="a", newline="", encoding="utf-8") as f:
        csv.writer(f).writerow(row)


def next_id(rows):
    """ID berikutnya (kolom pertama, integer, auto increment)."""
    return max((int(r[0]) for r in rows), default=0) + 1
