"""Registrasi & login pengguna.

Dikembangkan dari main.py (referensi awal: Bryan Randle @BryanJR - BatuNiisanDev 2026).
Perubahan: password di-hash (PBKDF2 + salt), username unik, ID berurutan,
password disembunyikan saat diketik, tanpa dependensi IPython/pandas.

Format users.csv: user_id, username, email, salt, password_hash
"""
import getpass
import hashlib
import secrets

import storage
import ui

USERS_FILE = "users.csv"


def _hash(password, salt_hex):
    return hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), bytes.fromhex(salt_hex), 100_000
    ).hex()


def _find_user(username):
    for row in storage.read_rows(USERS_FILE):
        if row[1].lower() == username.lower():
            return row
    return None


def get_user(user_id):
    for row in storage.read_rows(USERS_FILE):
        if row[0] == str(user_id):
            return {"id": row[0], "username": row[1], "email": row[2]}
    return None


def register_user():
    ui.header("Registrasi Pengguna Baru")
    username = ui.ask("Masukkan Username: ")
    if _find_user(username):
        print("Username sudah dipakai, silakan pilih yang lain.")
        return False

    email = ui.ask("Masukkan Email: ")
    if "@" not in email or "." not in email.split("@")[-1]:
        print("Format email tidak valid.")
        return False

    password = getpass.getpass("Masukkan Password (min. 6 karakter): ")
    if len(password) < 6:
        print("Password terlalu pendek.")
        return False
    if getpass.getpass("Ulangi Password: ") != password:
        print("Password tidak cocok.")
        return False

    rows = storage.read_rows(USERS_FILE)
    salt = secrets.token_hex(16)
    storage.append_row(
        USERS_FILE, [storage.next_id(rows), username, email, salt, _hash(password, salt)]
    )
    print("Berhasil registrasi pengguna baru! Silakan login.")
    return True


def login_user():
    """Kembalikan dict {'id','username','email'} jika berhasil, None jika gagal."""
    ui.header("Login Pengguna")
    username = ui.ask("Masukkan Username: ")
    password = getpass.getpass("Masukkan Password: ")

    row = _find_user(username)
    if row and secrets.compare_digest(_hash(password, row[3]), row[4]):
        print(f"Selamat datang, {row[1]}!")
        return {"id": row[0], "username": row[1], "email": row[2]}
    print("Username atau Password salah.")
    return None
