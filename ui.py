"""Helper tampilan CLI (pengganti IPython clear_output)."""
import os


def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


def header(title):
    line = "=" * (len(title) + 12)
    print(f"{line}\n====== {title} ======\n{line}")


def pause():
    input("\nTekan Enter untuk melanjutkan...")


def ask(prompt, allow_empty=False):
    while True:
        value = input(prompt).strip()
        if value or allow_empty:
            return value
        print("Input tidak boleh kosong.")


def confirm(prompt):
    return input(f"{prompt} (y/n): ").strip().lower() in ("y", "ya", "yes")


def menu(title, options, prompt="Masukkan pilihan: "):
    """Tampilkan menu bernomor, kembalikan nomor pilihan (1-based)."""
    header(title)
    for i, opt in enumerate(options, start=1):
        print(f"  {i}. {opt}")
    print()
    while True:
        choice = input(prompt).strip()
        if choice.isdigit() and 1 <= int(choice) <= len(options):
            return int(choice)
        print("Input tidak valid, silakan coba lagi.")
