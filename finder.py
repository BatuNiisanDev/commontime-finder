"""Mesin rekomendasi waktu kosong bersama untuk satu grup."""
import groups
import schedule
import ui


def merge_intervals(intervals):
    merged = []
    for s, e in sorted(intervals):
        if merged and s <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], e))
        else:
            merged.append((s, e))
    return merged


def free_slots(busy, win_start, win_end, min_len):
    """Slot kosong dalam [win_start, win_end] dengan durasi >= min_len (menit)."""
    slots, cursor = [], win_start
    for s, e in merge_intervals(busy):
        s, e = max(s, win_start), min(e, win_end)
        if e <= win_start or s >= win_end:
            continue
        if s - cursor >= min_len:
            slots.append((cursor, s))
        cursor = max(cursor, e)
    if win_end - cursor >= min_len:
        slots.append((cursor, win_end))
    return slots


def find_common_free_time(member_ids, win_start, win_end, min_len):
    """{day: [(start, end), ...]} waktu di mana SEMUA anggota kosong."""
    per_user = [schedule.busy_by_day(uid) for uid in member_ids]
    result = {}
    for day in range(7):
        all_busy = [iv for u in per_user for iv in u.get(day, [])]
        slots = free_slots(all_busy, win_start, win_end, min_len)
        if slots:
            result[day] = slots
    return result


def _ask_time(prompt, default):
    raw = input(f"{prompt} [{schedule.fmt(default)}]: ").strip()
    if not raw:
        return default
    parsed = schedule.parse_time(raw)
    return parsed if parsed is not None else default


def recommend(group):
    """Tanya parameter, hitung, dan tampilkan rekomendasi waktu kosong."""
    ui.header(f"Waktu Kosong Bersama: {group['name']}")
    members = groups.get_members(group["id"])
    if len(members) < 2:
        print("Catatan: baru ada 1 anggota di grup ini.\n")

    empty = [m["username"] for m in members if not schedule.get_busy(m["id"])]
    if empty:
        print("Peringatan: anggota berikut belum memasukkan jam sibuk "
              "(dianggap kosong sepanjang waktu):")
        print("  - " + ", ".join(empty) + "\n")

    win_start = _ask_time("Jam paling awal bertemu", 8 * 60)
    win_end = _ask_time("Jam paling akhir bertemu", 21 * 60)
    dur_raw = input("Durasi minimal (menit) [60]: ").strip()
    min_len = int(dur_raw) if dur_raw.isdigit() and int(dur_raw) > 0 else 60
    if win_start >= win_end:
        print("Rentang jam tidak valid.")
        return None

    result = find_common_free_time([m["id"] for m in members], win_start, win_end, min_len)
    if not result:
        print("\nTidak ada waktu kosong yang cocok untuk semua anggota. "
              "Coba perlebar rentang jam atau perkecil durasi.")
        return None

    print("\n--- Semua slot kosong bersama ---")
    for day, slots in result.items():
        text = ", ".join(f"{schedule.fmt(s)}-{schedule.fmt(e)}" for s, e in slots)
        print(f"  {schedule.DAYS[day]:<7}: {text}")

    ranked = sorted(((e - s, day, s, e) for day, sl in result.items() for s, e in sl),
                    reverse=True)[:3]
    print("\n--- Rekomendasi terbaik (slot terpanjang) ---")
    for i, (dur, day, s, e) in enumerate(ranked, start=1):
        print(f"  {i}. {schedule.DAYS[day]} {schedule.fmt(s)}-{schedule.fmt(e)} "
              f"({dur // 60} jam {dur % 60} menit)")
    return result
