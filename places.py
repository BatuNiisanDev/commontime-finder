"""Rekomendasi tempat kerja kelompok via Google Places API (New) - Text Search.

API key dibaca dari environment variable GOOGLE_MAPS_API_KEY atau file .env
(berisi baris: GOOGLE_MAPS_API_KEY=xxxx). Jika tidak ada, user diminta mengisi
untuk sesi ini. Aktifkan "Places API (New)" di Google Cloud Console.
"""
import json
import os
import urllib.error
import urllib.request

import ui

ENDPOINT = "https://places.googleapis.com/v1/places:searchText"
FIELD_MASK = ",".join([
    "places.displayName", "places.formattedAddress", "places.rating",
    "places.userRatingCount", "places.googleMapsUri",
])
CATEGORIES = {
    "1": "cafe nyaman untuk kerja kelompok",
    "2": "perpustakaan atau ruang belajar",
    "3": "coworking space",
    "4": "tempat makan dengan meja besar dan wifi",
}


def _load_dotenv():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            for line in f:
                if "=" in line and not line.strip().startswith("#"):
                    k, v = line.strip().split("=", 1)
                    os.environ.setdefault(k.strip(), v.strip().strip('"\''))


def get_api_key():
    _load_dotenv()
    key = os.environ.get("GOOGLE_MAPS_API_KEY", "").strip()
    if not key:
        print("API key Google belum diatur (env GOOGLE_MAPS_API_KEY atau file .env).")
        key = input("Masukkan API key untuk sesi ini (Enter untuk batal): ").strip()
        if key:
            os.environ["GOOGLE_MAPS_API_KEY"] = key
    return key


def search_places(query, api_key, max_results=8):
    body = json.dumps({"textQuery": query, "languageCode": "id",
                       "maxResultCount": max_results}).encode("utf-8")
    req = urllib.request.Request(ENDPOINT, data=body, method="POST", headers={
        "Content-Type": "application/json",
        "X-Goog-Api-Key": api_key,
        "X-Goog-FieldMask": FIELD_MASK,
    })
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return json.load(resp).get("places", [])
    except urllib.error.HTTPError as e:
        try:
            msg = json.load(e).get("error", {}).get("message", "")
        except Exception:
            msg = ""
        raise RuntimeError(f"Google API error {e.code}: {msg}") from None
    except urllib.error.URLError as e:
        raise RuntimeError(f"Tidak dapat terhubung ke Google API: {e.reason}") from None


def recommend_places():
    ui.header("Cari Tempat Kerja Kelompok")
    key = get_api_key()
    if not key:
        return

    area = ui.ask("Area / lokasi (contoh: Dago, Bandung): ")
    print("\nJenis tempat:")
    for k, v in CATEGORIES.items():
        print(f"  {k}. {v}")
    kind = input("Pilih jenis [1]: ").strip()
    category = CATEGORIES.get(kind, CATEGORIES["1"])

    print("\nMencari...")
    try:
        places = search_places(f"{category} di {area}", key)
    except RuntimeError as err:
        print(err)
        return
    if not places:
        print("Tidak ada tempat ditemukan.")
        return

    places.sort(key=lambda p: (p.get("rating", 0), p.get("userRatingCount", 0)), reverse=True)
    print(f"\n--- Rekomendasi tempat di {area} ---")
    for i, p in enumerate(places, start=1):
        name = p.get("displayName", {}).get("text", "(tanpa nama)")
        rating = p.get("rating")
        rating_txt = f"{rating} ({p.get('userRatingCount', 0)} ulasan)" if rating else "belum ada rating"
        print(f"\n{i}. {name}\n   Rating : {rating_txt}\n   Alamat : {p.get('formattedAddress', '-')}"
              f"\n   Maps   : {p.get('googleMapsUri', '-')}")
