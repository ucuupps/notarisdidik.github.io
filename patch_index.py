#!/usr/bin/env python3
"""
patch_index.py - netralkan index.html notarisdidik.com (versi "papan pengumuman digital").

Yang dilakukan:
  1. Hapus semua tombol/link WhatsApp (wa.me) + teks "WhatsApp" di footer & honorarium
  2. Hapus seksi logo klien ("Our Partners" / "Trusted by Leading Companies")
  3. Ganti slogan & kalimat superlatif jadi deskriptif netral
  4. Ganti heading ajakan ("Konsultasi & Janji Temu") jadi informasi kantor
  5. Audit sisa kata rawan (termasuk versi EN) dengan nomor baris

Pakai:
  python patch_index.py index.html --dry-run   # cek dulu, tidak menulis file
  python patch_index.py index.html             # terapkan (backup otomatis ke index.html.bak)
"""
import re
import sys
from pathlib import Path

args = [a for a in sys.argv[1:] if not a.startswith("--")]
DRY = "--dry-run" in sys.argv
path = Path(args[0] if args else "index.html")

if not path.exists():
    sys.exit(f"File tidak ditemukan: {path}")

html = path.read_text(encoding="utf-8")
original = html
log = []


def flex(text):
    """Pola regex dari teks; spasi/baris baru dianggap sama."""
    return r"\s+".join(re.escape(p) for p in text.split())


def replace_text(old, new, label):
    global html
    html, n = re.subn(flex(old), lambda m: new, html)
    log.append(("OK " if n else "-- ") + f"{label}" + (f" ({n}x)" if n else " : tidak ketemu"))


def replace_regex(pattern, new, label, flags=re.DOTALL | re.IGNORECASE):
    global html
    html, n = re.subn(pattern, lambda m: new, html, flags=flags)
    log.append(("OK " if n else "-- ") + f"{label}" + (f" ({n}x)" if n else " : tidak ketemu"))


# ---------------------------------------------------------------- 1. WhatsApp
replace_regex(
    r'<a\b[^>]*href=["\']https?://(?:wa\.me|api\.whatsapp\.com|wa\.link)[^"\']*["\'][^>]*>.*?</a>',
    "",
    "Hapus semua link/tombol WhatsApp",
)
replace_regex(
    r"\s*(?:·|&middot;|&#183;|&#xB7;)\s*WhatsApp:\s*0812[\s\-]*8666[\s\-]*400",
    "",
    "Hapus 'WhatsApp: 0812...' di footer",
)
replace_text("melalui telepon atau WhatsApp", "melalui telepon", "Honorarium: hanya telepon")

# ---------------------------------------------------------------- 2. Logo klien
replace_regex(
    r"<section\b[^>]*>(?:(?!</section>).)*?(?:Our\s+Partners|Trusted\s+by\s+Leading\s+Companies)(?:(?!</section>).)*?</section>",
    "",
    "Hapus seksi logo klien/partners",
)

# ---------------------------------------------------------------- 3. Superlatif -> netral
replace_text(
    "Kecepatan, Ketepatan, dan Transparansi — Tiga Pilar Pelayanan Kami",
    "Layanan Kenotariatan dan PPAT di Wilayah Bekasi",
    "Slogan 'Tiga Pilar'",
)
replace_text(
    "dengan standar profesionalisme tertinggi",
    "sesuai ketentuan peraturan perundang-undangan",
    "'standar profesionalisme tertinggi'",
)
replace_text(
    "Memberikan kepastian hukum melalui akta autentik yang sah, cermat, dan dapat dipertanggungjawabkan.",
    "Pembuatan akta autentik sesuai UU Jabatan Notaris dan peraturan jabatan PPAT.",
    "Subjudul hero",
)
replace_text(
    "Memberikan kepastian hukum melalui akta autentik yang profesional, terpercaya, dan bertanggung jawab di wilayah",
    "Informasi layanan pembuatan akta autentik Notaris & PPAT di wilayah",
    "Meta description",
)
replace_text(
    "hadir sebagai mitra hukum terpercaya yang memberikan kepastian dan perlindungan hukum bagi setiap klien. "
    "Dengan pengalaman lebih dari satu dekade, kami melayani perorangan, pelaku usaha, dan korporasi "
    "di wilayah Bekasi dengan penuh dedikasi dan integritas.",
    "menjalankan jabatan Notaris dan PPAT di wilayah Kota dan Kabupaten Bekasi, "
    "melayani perorangan, pelaku usaha, dan korporasi sesuai ketentuan peraturan perundang-undangan.",
    "Paragraf profil 'mitra hukum terpercaya'",
)
replace_text(
    "Setiap dokumen hukum yang kami hasilkan disusun dengan ketelitian tinggi, berlandaskan",
    "Setiap akta disusun berlandaskan",
    "'ketelitian tinggi'",
)
replace_text(
    "Kantor kami berlokasi strategis di Tambun Utara",
    "Kantor kami berlokasi di Tambun Utara",
    "'berlokasi strategis'",
)
replace_text(
    ", sehingga dapat melayani kebutuhan hukum Anda secara komprehensif",
    "",
    "'secara komprehensif'",
)
replace_text(
    "Kami berkomitmen menginformasikan estimasi waktu secara transparan sejak awal konsultasi.",
    "Estimasi waktu diinformasikan sejak awal proses.",
    "'berkomitmen ... transparan'",
)
replace_text(
    "Kerahasiaan merupakan kewajiban hukum dan etis yang kami junjung tinggi.",
    "Kerahasiaan merupakan kewajiban hukum dan etis Notaris.",
    "'kami junjung tinggi'",
)

# ---------------------------------------------------------------- 4. Heading ajakan -> informasi
replace_text("Konsultasi & Janji Temu", "Informasi Kantor", "Heading 'Konsultasi & Janji Temu'")
replace_text("Konsultasi &amp; Janji Temu", "Informasi Kantor", "Heading (versi &amp;)")
replace_text(
    "Kami menganjurkan untuk menghubungi kantor terlebih dahulu sebelum berkunjung, "
    "guna memastikan kelengkapan dokumen dan kesiapan layanan yang optimal bagi Anda.",
    "Untuk kunjungan ke kantor, kelengkapan dokumen dapat dipastikan terlebih dahulu melalui telepon.",
    "Paragraf pengantar kontak",
)
# Label seksi "Hubungi Kami" (tombol hero sudah terhapus di langkah 1)
replace_regex(r"(?<![\w-])Hubungi\s+Kami(?![\w-])", "Kontak Kantor", "'Hubungi Kami' -> 'Kontak Kantor'")

# ---------------------------------------------------------------- Simpan
changed = html != original
print("\n".join(log))
print()

if not changed:
    print("Tidak ada perubahan (cek apakah pathnya benar / teks sudah pernah diganti).")
elif DRY:
    print("[DRY-RUN] Tidak ada file yang ditulis.")
else:
    path.with_name(path.name + ".bak").write_text(original, encoding="utf-8")
    path.write_text(html, encoding="utf-8")
    print(f"Tersimpan: {path}  (backup: {path.name}.bak)")

# ---------------------------------------------------------------- 5. Audit sisa kata rawan
RISKY = [
    "terpercaya", "tertinggi", "tiga pilar", "mitra hukum", "profesionalisme",
    "trusted", "partners", "leading compan", "pillars", "highest", "reliable", "premier", "best ",
    "unilever", "savoria", "magnum", "logos metrolink", "digital hyperspace", "bekasi fajar",
    "whatsapp", "wa.me", "wa.link",
]
print("\n=== AUDIT: sisa kata rawan (cek manual, termasuk versi EN) ===")
hits = 0
for i, line in enumerate(html.splitlines(), 1):
    low = line.lower()
    found = [w for w in RISKY if w in low]
    if found:
        hits += 1
        snippet = line.strip()
        print(f"baris {i}: [{', '.join(found)}] {snippet[:140]}")
if not hits:
    print("Bersih.")
else:
    print(f"\n{hits} baris masih mengandung kata rawan. Kalau itu teks EN / data JS, kirim ke Claude untuk dibenerin.")
    print("Catatan: file gambar logo klien (assets/img) dan CSS marquee-nya perlu dihapus manual dari repo.")
