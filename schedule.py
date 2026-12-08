"""Input jam sibuk per anggota.

busy.csv: busy_id, user_id, day (0=Senin..6=Minggu), start_min, end_min
Waktu disimpan dalam menit sejak 00:00.
"""
import re

import storage
import ui

BUSY_FILE = "busy.csv"
DAYS = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]


def parse_time(text):
    """'8:00', '08.30', '1730' -> menit. None jika tidak valid."""
    m = re.fullmatch(r"(\d{1,2})[:.]?(\d{2})", text.strip())
    if not m:
        return None
    h, mi = int(m.group(1)), int(m.group(2))
    return h * 60 + mi if h < 24 and mi < 60 else None


def fmt(minutes):
    return f"{minutes // 60:02d}:{minutes % 60:02d}"


def get_busy(user_id):
    """List (busy_id, day, start, end) milik user, terurut."""
    items = [(int(r[0]), int(r[2]), int(r[3]), int(r[4]))
             for r in storage.read_rows(BUSY_FILE) if r[1] == str(user_id)]
    return sorted(items, key=lambda x: (x[1], x[2]))


def busy_by_day(user_id):
    """{day: [(start, end), ...]} untuk satu user."""
    result = {}
    for _, day, s, e in get_busy(user_id):
        result.setdefault(day, []).append((s, e))
    return result


def view_busy(user):
    ui.header("Jam Sibuk Saya")
    items = get_busy(user["id"])
    if not items:
        print("Belum ada jam sibuk yang dimasukkan.")
        return
    for i, (_, day, s, e) in enumerate(items, start=1):
        print(f"  {i}. {DAYS[day]:<7} {fmt(s)} - {fmt(e)}")


def add_busy(user):
    ui.header("Tambah Jam Sibuk")
    print("Hari: " + ", ".join(f"{i}={d}" for i, d in enumerate(DAYS, start=1)))
    print("Contoh jam: 08:00, 13.30, 1700. Ketik 'selesai' pada hari untuk berhenti.\n")
    rows = storage.read_rows(BUSY_FILE)
    new_id = storage.next_id(rows)
    while True:
        day_in = ui.ask("Hari (1-7 / nama hari / selesai): ").lower()
        if day_in == "selesai":
            break
        if day_in.isdigit() and 1 <= int(day_in) <= 7:
            day = int(day_in) - 1
        elif day_in.capitalize() in DAYS:
            day = DAYS.index(day_in.capitalize())
        else:
            print("Hari tidak valid.")
            continue

        start = parse_time(ui.ask("Jam mulai sibuk : "))
        end = parse_time(ui.ask("Jam selesai sibuk: "))
        if start is None or end is None or start >= end:
            print("Jam tidak valid (format HH:MM, jam mulai harus < jam selesai).")
            continue

        storage.append_row(BUSY_FILE, [new_id, user["id"], day, start, end])
        print(f"  + {DAYS[day]} {fmt(start)}-{fmt(end)} tersimpan.")
        new_id += 1


def delete_busy(user):
    view_busy(user)
    items = get_busy(user["id"])
    if not items:
        return
    choice = input("\nNomor yang dihapus (Enter untuk batal): ").strip()
    if choice.isdigit() and 1 <= int(choice) <= len(items):
        target = items[int(choice) - 1][0]
        rows = [r for r in storage.read_rows(BUSY_FILE) if int(r[0]) != target]
        storage.write_rows(BUSY_FILE, rows)
        print("Jam sibuk dihapus.")
