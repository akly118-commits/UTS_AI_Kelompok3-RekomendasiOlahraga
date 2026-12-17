import json

# ============================================================
# 1. BASIS PENGETAHUAN (dibaca dari aturan.json, terpisah dari mesin)
# ============================================================
with open("aturan.json", encoding="utf-8") as f:
    DATA = json.load(f)

GEJALA = DATA["gejala"]
KESIMPULAN = DATA["kesimpulan_antara"]
REKOMENDASI = DATA["rekomendasi"]
ATURAN = DATA["aturan"]


def nama(kode):
    """Teks yang mudah dibaca untuk sebuah kode fakta."""
    for kamus in (GEJALA, KESIMPULAN, REKOMENDASI):
        if kode in kamus:
            return f"{kode} ({kamus[kode].rstrip('?')})"
    return kode


# ============================================================
# 2. MESIN INFERENSI: FORWARD CHAINING
# ============================================================
def forward_chaining(fakta_awal):
    """Mulai dari fakta awal, terapkan aturan berulang sampai tidak ada yang baru."""
    fakta = set(fakta_awal)
    jejak = []  # aturan yang menghasilkan fakta baru (untuk penjelasan)
    berubah = True
    while berubah:
        berubah = False
        for r in ATURAN:
            if r["maka"] not in fakta and all(s in fakta for s in r["jika"]):
                fakta.add(r["maka"])
                jejak.append(r)
                berubah = True
    hasil = sorted(k for k in fakta if k in REKOMENDASI)
    return hasil, fakta, jejak


# ============================================================
# 3. FASILITAS PENJELASAN
# ============================================================
def mengapa(kode):
    """Jawaban 'Mengapa?': aturan yang memakai pertanyaan ini."""
    print("  Pertanyaan ini dipakai oleh aturan:")
    for r in ATURAN:
        if kode in r["jika"]:
            syarat = " DAN ".join(nama(s) for s in r["jika"])
            print(f"   {r['id']}: JIKA {syarat} MAKA {nama(r['maka'])}")


def jelaskan(kode, bukti, indent=""):
    """Jawaban 'Bagaimana?': telusuri aturan dan fakta pembuktinya."""
    r = bukti.get(kode)
    if r is None:
        print(f"{indent}{nama(kode)}: dijawab YA oleh pengguna")
        return
    print(f"{indent}{nama(kode)} <- {r['id']} (sumber: {r['sumber']})")
    for s in r["jika"]:
        jelaskan(s, bukti, indent + "    ")


# ============================================================
# 4. ANTARMUKA KONSOL
# ============================================================
def tanya(kode):
    while True:
        j = input(f"{GEJALA[kode]} (y/t/m) ").strip().lower()
        if j == "y":
            return True
        if j == "t":
            return False
        if j == "m":
            mengapa(kode)
        else:
            print("  Jawab y (ya), t (tidak), atau m (mengapa ditanyakan).")


def konsultasi():
    print("=" * 60)
    print(" SISTEM PAKAR REKOMENDASI OLAHRAGA")
    print(" Jawab y = ya, t = tidak, m = mengapa ditanyakan")
    print(" Catatan: ini rekomendasi umum, bukan saran medis.")
    print("=" * 60)

    fakta = set()

    # Waktu luang: cukup satu kategori
    for kode in ("G01", "G02", "G03"):
        if tanya(kode):
            fakta.add(kode)
            break

    # Alat: jika tidak punya alat, pertanyaan alat dilewati
    if tanya("G04"):
        fakta.add("G04")
    else:
        for kode in ("G05", "G06", "G07"):
            if tanya(kode):
                fakta.add(kode)

    for kode in ("G08", "G09"):
        if tanya(kode):
            fakta.add(kode)

    hasil, _, jejak = forward_chaining(fakta)
    bukti = {r["maka"]: r for r in jejak}

    print()
    if not hasil:
        print("Maaf, sistem tidak dapat menyimpulkan dari jawabanmu.")
        return
    for m in hasil:
        print("Rekomendasi :", REKOMENDASI[m])
        print("Bagaimana kesimpulan ini didapat?")
        jelaskan(m, bukti, "  ")
        print("-" * 60)


# ============================================================
# 5. PENGUJIAN OTOMATIS
# ============================================================
def uji():
    kasus = [
        ("T1", {"G01", "G04"}, {"M1"}),
        ("T2", {"G02", "G04"}, {"M2"}),
        ("T3", {"G02", "G05"}, {"M3"}),
        ("T4", {"G03", "G06"}, {"M4"}),
        ("T5", {"G03", "G08"}, {"M5"}),
        ("T6", {"G08", "G09"}, {"M7"}),
        ("T7", {"G03"}, set()),
        ("T8", {"G02", "G05", "G07"}, {"M3", "M6"}),
        ("T9", {"G04", "G09"}, {"M1"}),
    ]
    benar = 0
    for kode, fakta, harapan in kasus:
        hasil, _, _ = forward_chaining(fakta)
        sesuai = set(hasil) == harapan
        benar += sesuai
        teks_harapan = ", ".join(sorted(harapan)) or "tidak dapat menyimpulkan"
        teks_hasil = ", ".join(hasil) or "tidak dapat menyimpulkan"
        status = "Sesuai" if sesuai else "TIDAK sesuai"
        print(f"{kode} | masukan: {sorted(fakta)} | harapan: {teks_harapan} | hasil: {teks_hasil} | {status}")
    print(f"\nHasil: {benar} dari {len(kasus)} skenario sesuai.")


if __name__ == "__main__":
    pilihan = input("Ketik 1 untuk konsultasi, 2 untuk pengujian otomatis: ").strip()
    if pilihan == "2":
        uji()
    else:
        konsultasi()