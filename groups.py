"""Manajemen kelompok: buat, join via kode invite, anggota.

groups.csv : group_id, name, leader_id, invite_code
members.csv: group_id, user_id
"""
import secrets
import string

import auth
import storage
import ui

GROUPS_FILE = "groups.csv"
MEMBERS_FILE = "members.csv"


def _new_invite_code():
    alphabet = string.ascii_uppercase + string.digits
    existing = {r[3] for r in storage.read_rows(GROUPS_FILE)}
    while True:
        code = "".join(secrets.choice(alphabet) for _ in range(6))
        if code not in existing:
            return code


def _row_to_group(row):
    return {"id": row[0], "name": row[1], "leader_id": row[2], "invite_code": row[3]}


def create_group(user):
    """Pembuat otomatis menjadi ketua dan anggota pertama."""
    ui.header("Buat Grup")
    name = ui.ask("Nama grup: ")
    rows = storage.read_rows(GROUPS_FILE)
    group_id = storage.next_id(rows)
    code = _new_invite_code()
    storage.append_row(GROUPS_FILE, [group_id, name, user["id"], code])
    storage.append_row(MEMBERS_FILE, [group_id, user["id"]])
    print(f"\nGrup '{name}' berhasil dibuat. Anda adalah ketua.")
    print(f"Kode invite: {code}  (bagikan ke anggota)")


def join_group(user):
    ui.header("Gabung Grup")
    code = ui.ask("Masukkan kode invite: ").upper()
    for row in storage.read_rows(GROUPS_FILE):
        if row[3] == code:
            if is_member(row[0], user["id"]):
                print("Anda sudah menjadi anggota grup ini.")
                return
            storage.append_row(MEMBERS_FILE, [row[0], user["id"]])
            print(f"Berhasil bergabung ke grup '{row[1]}'!")
            return
    print("Kode invite tidak ditemukan.")


def is_member(group_id, user_id):
    return [str(group_id), str(user_id)] in storage.read_rows(MEMBERS_FILE)


def get_user_groups(user_id):
    ids = {r[0] for r in storage.read_rows(MEMBERS_FILE) if r[1] == str(user_id)}
    groups = [_row_to_group(r) for r in storage.read_rows(GROUPS_FILE) if r[0] in ids]
    for g in groups:
        g["is_leader"] = g["leader_id"] == str(user_id)
    return groups


def get_members(group_id):
    users = []
    for r in storage.read_rows(MEMBERS_FILE):
        if r[0] == str(group_id):
            u = auth.get_user(r[1])
            if u:
                users.append(u)
    return users


def show_members(group):
    ui.header(f"Anggota Grup: {group['name']}")

    members = get_members(group["id"])
    print(f"Jumlah anggota : {len(members)}")

    if not members:
        print("Anggota belum ditemukan dalam grup ini.")
        return
    
    for i, m in enumerate(members, start=1):
        role = " (Ketua)" if m["id"] == group["leader_id"] else ""
        print(f"  {i}. {m['username']}{role} - {m['email']}")


def show_invite_code(group):
    print(f"\nKode invite grup '{group['name']}': {group['invite_code']}")


def regenerate_invite(group):
    """Ketua dapat membuat kode invite baru (kode lama tidak berlaku)."""
    rows = storage.read_rows(GROUPS_FILE)
    new_code = _new_invite_code()
    for r in rows:
        if r[0] == group["id"]:
            r[3] = new_code
    storage.write_rows(GROUPS_FILE, rows)
    group["invite_code"] = new_code
    print(f"Kode invite baru: {new_code}")


def remove_member(group):
    members = [m for m in get_members(group["id"]) if m["id"] != group["leader_id"]]
    if not members:
        print("Belum ada anggota lain.")
        return
    for i, m in enumerate(members, start=1):
        print(f"  {i}. {m['username']}")
    choice = input("Nomor anggota yang dihapus (Enter untuk batal): ").strip()
    if not (choice.isdigit() and 1 <= int(choice) <= len(members)):
        return
    target = members[int(choice) - 1]
    if ui.confirm(f"Hapus {target['username']} dari grup?"):
        rows = [r for r in storage.read_rows(MEMBERS_FILE)
                if not (r[0] == group["id"] and r[1] == target["id"])]
        storage.write_rows(MEMBERS_FILE, rows)
        print("Anggota dihapus.")


def leave_group(group, user):
    """Anggota biasa keluar dari grup. Return True jika berhasil."""
    if not ui.confirm(f"Keluar dari grup '{group['name']}'?"):
        return False
    rows = [r for r in storage.read_rows(MEMBERS_FILE)
            if not (r[0] == group["id"] and r[1] == user["id"])]
    storage.write_rows(MEMBERS_FILE, rows)
    print("Anda telah keluar dari grup.")
    return True


def delete_group(group):
    """Ketua membubarkan grup. Return True jika berhasil."""
    if not ui.confirm(f"Bubarkan grup '{group['name']}'? Tindakan ini permanen"):
        return False
    storage.write_rows(GROUPS_FILE,
                       [r for r in storage.read_rows(GROUPS_FILE) if r[0] != group["id"]])
    storage.write_rows(MEMBERS_FILE,
                       [r for r in storage.read_rows(MEMBERS_FILE) if r[0] != group["id"]])
    print("Grup dibubarkan.")
    return True
