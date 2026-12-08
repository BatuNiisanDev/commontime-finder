"""Common Time Finder - aplikasi CLI utama yang menggabungkan semua modul.

Jalankan:  python app.py
"""
import auth
import finder
import groups
import places
import schedule
import ui


def group_menu(group, user):
    """Menu untuk satu grup. Return saat user kembali / keluar dari grup."""
    while True:
        # refresh data grup (kode invite bisa berubah)
        group = next((g for g in groups.get_user_groups(user["id"]) if g["id"] == group["id"]), None)
        if group is None:
            return
        leader = group["is_leader"]
        role = "Ketua" if leader else "Anggota"
        options = ["Lihat anggota", "Cari waktu kosong bersama", "Cari tempat kerja kelompok"]
        if leader:
            options += ["Lihat kode invite", "Buat kode invite baru", "Hapus anggota", "Bubarkan grup"]
        else:
            options += ["Keluar dari grup"]
        options.append("Kembali")

        ui.clear_screen()
        choice = options[ui.menu(f"Grup: {group['name']} [{role}]", options) - 1]
        ui.clear_screen()

        if choice == "Lihat anggota":
            groups.show_members(group)
        elif choice == "Cari waktu kosong bersama":
            finder.recommend(group)
        elif choice == "Cari tempat kerja kelompok":
            places.recommend_places()
        elif choice == "Lihat kode invite":
            groups.show_invite_code(group)
        elif choice == "Buat kode invite baru":
            groups.regenerate_invite(group)
        elif choice == "Hapus anggota":
            groups.remove_member(group)
        elif choice == "Bubarkan grup":
            if groups.delete_group(group):
                ui.pause()
                return
        elif choice == "Keluar dari grup":
            if groups.leave_group(group, user):
                ui.pause()
                return
        else:  # Kembali
            return
        ui.pause()


def select_group(user):
    my_groups = groups.get_user_groups(user["id"])
    if not my_groups:
        print("Anda belum tergabung di grup mana pun.")
        ui.pause()
        return
    options = [f"{g['name']} ({'Ketua' if g['is_leader'] else 'Anggota'})" for g in my_groups]
    options.append("Kembali")
    ui.clear_screen()
    idx = ui.menu("Pilih Grup", options)
    if idx <= len(my_groups):
        group_menu(my_groups[idx - 1], user)


def schedule_menu(user):
    while True:
        ui.clear_screen()
        choice = ui.menu("Jam Sibuk Saya",
                         ["Lihat jam sibuk", "Tambah jam sibuk", "Hapus jam sibuk", "Kembali"])
        ui.clear_screen()
        if choice == 1:
            schedule.view_busy(user)
        elif choice == 2:
            schedule.add_busy(user)
        elif choice == 3:
            schedule.delete_busy(user)
        else:
            return
        ui.pause()


def main():
    user = None
    while True:
        ui.clear_screen()
        if user is None:
            choice = ui.menu("Common Time Finder", ["Login", "Register", "Quit"])
            ui.clear_screen()
            if choice == 1:
                user = auth.login_user()
                ui.pause()
            elif choice == 2:
                auth.register_user()
                ui.pause()
            else:
                break
        else:
            ui.header(f"Halo, {user['username']}")
            choice = ui.menu("Menu Utama", [
                "Buat Grup", "Gabung Grup (kode invite)", "Lihat / Pilih Grup",
                "Jam Sibuk Saya", "Logout", "Quit",
            ])
            ui.clear_screen()
            if choice == 1:
                groups.create_group(user)
                ui.pause()
            elif choice == 2:
                groups.join_group(user)
                ui.pause()
            elif choice == 3:
                select_group(user)
            elif choice == 4:
                schedule_menu(user)
            elif choice == 5:
                user = None
                print("Berhasil logout!")
                ui.pause()
            else:
                break
    print("Terima kasih telah menggunakan Common Time Finder!")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nSampai jumpa!")
