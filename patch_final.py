#!/usr/bin/env python3
"""
patch_final.py - satu skrip untuk menetralkan index.html notarisdidik.com.
Menggantikan patch_index.py + patch_index_2.py. Aman dijalankan berulang (idempotent),
baik file sudah kena tahap 2 maupun belum.

  python patch_final.py index.html --dry-run     # cek dulu, tidak menulis
  python patch_final.py index.html               # terapkan (backup: index.html.bak_final)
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
F = re.DOTALL | re.IGNORECASE
STR = r"'(?:[^'\\\n]|\\.)*'"          # string JS kutip tunggal
DASH = r"(?:—|&mdash;|&#8212;|&#x2014;)"
AMP = r"(?:&amp;|&)"


def report(n, label):
    log.append(("OK " if n else "-- ") + label + (f" ({n}x)" if n else " : tidak ketemu"))


def sub(pattern, new, label, text=None, flags=F):
    """Ganti pola; kalau text diberikan, kembalikan teks baru (untuk bagian file)."""
    global html
    src = html if text is None else text
    out, n = re.subn(pattern, lambda m: new, src, flags=flags)
    report(n, label)
    if text is None:
        html = out
        return None
    return out


def flex(s):
    return r"\s+".join(re.escape(p) for p in s.split())


def phrase(old, new, label):
    sub(flex(old), new, label)


def set_inner(data_id, new_inner, label=None):
    """Ganti isi elemen ber-data-id (teks versi Indonesia di HTML)."""
    global html
    pat = rf'(<(?P<t>\w+)\b[^>]*\bdata-id="{re.escape(data_id)}"[^>]*>)(.*?)(</(?P=t)>)'
    html, n = re.subn(pat, lambda m: m.group(1) + new_inner + m.group(4), html, flags=F)
    report(n, label or f"Elemen data-id='{data_id}'")


# ======================================================================
# 1. HAPUS WHATSAPP
# ======================================================================
sub(
    r'<a\b[^>]*href=["\']https?://(?:wa\.me|api\.whatsapp\.com|wa\.link)[^"\']*["\'][^>]*>.*?</a>',
    "",
    "Hapus semua link/tombol WhatsApp",
)
sub(
    r"(?:&nbsp;|\s)*(?:·|&middot;|&#183;|&#xB7;)(?:&nbsp;|\s)*WhatsApp:\s*0812[\s\-]*8666[\s\-]*400",
    "",
    "Footer: hapus 'WhatsApp: 0812...'",
)

# ======================================================================
# 2. HAPUS BLOK LOGO KLIEN (cari elemen pembungkus terkecil, dengan pengaman)
# ======================================================================
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}


def mask(s):
    blank = lambda m: re.sub(r"[^\n]", " ", m.group(0))
    s = re.sub(r"<!--.*?-->", blank, s, flags=re.S)
    s = re.sub(r"<script\b.*?</script>", blank, s, flags=re.S | re.I)
    s = re.sub(r"<style\b.*?</style>", blank, s, flags=re.S | re.I)
    return s


def element_spans(m):
    spans, stack = [], []
    for t in re.finditer(r"<(/?)([a-zA-Z][\w-]*)\b[^>]*?(/?)>", m):
        closing, tag, selfc = t.group(1), t.group(2).lower(), t.group(3)
        if closing:
            for i in range(len(stack) - 1, -1, -1):
                if stack[i][0] == tag:
                    spans.append((stack[i][1], t.end()))
                    del stack[i:]
                    break
        elif not selfc and tag not in VOID:
            stack.append((tag, t.start()))
    return spans


def remove_partners():
    global html
    M = mask(html)
    pts = [m.start() for p in (r"Our\s+Partners", r'data-id="partners-title"', r'class="klien-item"')
           for m in re.finditer(p, M)]
    if not pts:
        log.append("-- Hapus blok logo klien : tidak ketemu (mungkin sudah terhapus)")
        return
    lo, hi = min(pts), max(pts)
    cands = [(e - s, s, e) for s, e in element_spans(M) if s <= lo and e > hi]
    if cands:
        _, s, e = min(cands)
        inner = M[s:e]
        if e - s < 9000 and not re.search(
            r'<(?:footer|header|nav)\b|id="(?:layanan|profil|faq|kontak)"', inner, re.I
        ):
            html = html[:s] + html[e:]
            log.append(f"OK Hapus blok logo klien (satu elemen pembungkus, {e - s} karakter)")
            return
    # Fallback: hapus bagian-bagiannya satu per satu
    before = html
    html = re.sub(
        r'<div\s+class="klien-item">\s*<div\s+class="dot">\s*</div>\s*<span>.*?</span>\s*</div>',
        "", html, flags=F)
    html = re.sub(r'<(\w+)\b[^>]*>\s*Our\s+Partners\s*</\1>', "", html, flags=F)
    html = re.sub(r'<(\w+)\b[^>]*\bdata-id="partners-title"[^>]*>.*?</\1>', "", html, flags=F)
    log.append(("OK " if html != before else "-- ") +
               "Hapus blok logo klien (mode cadangan: item, label, judul dihapus satuan)")


remove_partners()
sub(r"<section\b[^>]*>\s*</section>", "", "Hapus <section> kosong sisa blok logo klien")

# ======================================================================
# 3. TEKS INDONESIA DI HTML
# ======================================================================
sub(rf"Kecepatan,\s*Ketepatan,\s*dan\s*Transparansi\s*{DASH}\s*Tiga\s*Pilar\s*Pelayanan\s*Kami",
    "Layanan Kenotariatan dan PPAT di Wilayah Bekasi", "Slogan 'Tiga Pilar'")
phrase("Memberikan kepastian hukum melalui akta autentik yang profesional, terpercaya, dan bertanggung jawab di wilayah",
       "Informasi layanan pembuatan akta autentik Notaris &amp; PPAT di wilayah", "Meta description")

set_inner("hero-desc",
          "\n      Pembuatan akta autentik sesuai UU Jabatan Notaris dan peraturan jabatan PPAT.\n"
          "      Melayani perorangan, korporasi, dan institusi di wilayah Kota &amp; Kabupaten Bekasi\n"
          "      sesuai ketentuan peraturan perundang-undangan.\n    ",
          "Teks hero (ID)")
set_inner("about-p1",
          "Kantor Notaris &amp; PPAT Didik Budi Prasetyo, S.H., M.Kn. menjalankan jabatan Notaris dan PPAT "
          "di wilayah Kota dan Kabupaten Bekasi, melayani perorangan, pelaku usaha, dan korporasi "
          "sesuai ketentuan peraturan perundang-undangan.",
          "Paragraf profil (ID)")
set_inner("about-p3",
          "Setiap akta disusun berlandaskan Undang-Undang Nomor 2 Tahun 2014 tentang Jabatan Notaris dan "
          "Peraturan Pemerintah Nomor 37 Tahun 1998 tentang Jabatan PPAT, dengan mengutamakan keabsahan hukum "
          "dan kerahasiaan.", "Paragraf 3 profil (ID)")
set_inner("fee-cta",
          "Untuk informasi lebih lanjut mengenai honorarium, silakan menghubungi kantor melalui telepon.",
          "Info honorarium (ID)")
set_inner("contact-title", "Informasi Kantor", "Judul kontak (ID)")

phrase("Kami menganjurkan untuk menghubungi kantor terlebih dahulu sebelum berkunjung, guna memastikan "
       "kelengkapan dokumen dan kesiapan layanan yang optimal bagi Anda.",
       "Untuk kunjungan ke kantor, kelengkapan dokumen dapat dipastikan terlebih dahulu melalui telepon.",
       "Pengantar kontak")
phrase("Kantor kami berlokasi strategis di Tambun Utara", "Kantor kami berlokasi di Tambun Utara", "'berlokasi strategis'")
phrase(", sehingga dapat melayani kebutuhan hukum Anda secara komprehensif", "", "'secara komprehensif'")
phrase("Kami berkomitmen menginformasikan estimasi waktu secara transparan sejak awal konsultasi.",
       "Estimasi waktu diinformasikan sejak awal proses.", "'berkomitmen ... transparan'")
phrase("Kerahasiaan merupakan kewajiban hukum dan etis yang kami junjung tinggi.",
       "Kerahasiaan merupakan kewajiban hukum dan etis Notaris.", "'kami junjung tinggi'")
phrase("Setiap dokumen hukum yang kami hasilkan disusun dengan ketelitian tinggi, berlandaskan",
       "Setiap akta disusun berlandaskan", "'ketelitian tinggi' (cadangan)")
sub(rf"Konsultasi\s*{AMP}\s*Janji\s*Temu", "Informasi Kantor", "'Konsultasi & Janji Temu'")
sub(r"(?<![\w-])Hubungi\s+Kami(?![\w-])", "Kontak Kantor", "'Hubungi Kami' -> 'Kontak Kantor'")

# ======================================================================
# 4. KAMUS TERJEMAHAN JS
# ======================================================================
# 4a. berlaku di seluruh file (ID maupun EN)
html = re.sub(r"('wa-btn-text'\s*:\s*)" + STR, lambda m: m.group(1) + "''", html)
html = re.sub(r"('partners-title'\s*:\s*)" + STR, lambda m: m.group(1) + "''", html)
html = re.sub(r"('[\w-]+'\s*:\s*)'(?:[^'\\\n]|\\.)*(?:Our Partners|Mitra Kami)(?:[^'\\\n]|\\.)*'",
              lambda m: m.group(1) + "''", html, flags=F)
log.append("OK Kamus: judul/label logo klien dikosongkan")

# 4b. khusus bagian bahasa Inggris
first_script = html.lower().find("<script")
en = re.search(r"""['"]?\ben['"]?\s*:\s*\{""", html[first_script:] if first_script >= 0 else "")
if en:
    cut = first_script + en.start()
    head, tail = html[:cut], html[cut:]

    def set_key(key, value):
        global tail
        tail, n = re.subn(rf"('{re.escape(key)}'\s*:\s*)" + STR,
                          lambda m: m.group(1) + "'" + value + "'", tail)
        report(n, f"Kamus EN '{key}'")

    set_key("hero-desc", "Authentic deeds drawn up in accordance with the Notary Position Act and PPAT regulations. "
                         "Serving individuals, corporations, and institutions in Bekasi City and Bekasi Regency.")
    set_key("about-p1", "The Office of Notary & PPAT Didik Budi Prasetyo, S.H., M.Kn. performs the office of Notary "
                        "and PPAT in Bekasi City and Bekasi Regency, serving individuals, business actors, and "
                        "corporations in accordance with the applicable laws and regulations.")
    set_key("about-p3", "Every deed is drafted on the basis of Law No. 2 of 2014 on the Notary Position and "
                        "Government Regulation No. 37 of 1998 on the PPAT Position, with due regard to legal "
                        "validity and confidentiality.")
    set_key("fee-cta", "For further information regarding fees, please contact the office by phone.")
    set_key("contact-title", "Office Information")
    tail, n = re.subn(r"('[\w-]+'\s*:\s*)'(?:[^'\\\n]|\\.)*Pillars(?:[^'\\\n]|\\.)*'",
                      lambda m: m.group(1) + "'Notary & PPAT Services in the Bekasi Area'", tail)
    report(n, "Kamus EN: slogan 'Pillars'")
    tail, n = re.subn(r"('[\w-]+'\s*:\s*)'Consultation\s*(?:&amp;|&)\s*Appointment'",
                      lambda m: m.group(1) + "'Office Information'", tail)
    report(n, "Kamus EN: 'Consultation & Appointment'")
    tail, n = re.subn(r"('[\w-]+'\s*:\s*)'Contact Us'",
                      lambda m: m.group(1) + "'Office Contact'", tail)
    report(n, "Kamus EN: 'Contact Us'")
    html = head + tail
else:
    log.append("-- Kamus EN tidak terdeteksi: teks bahasa Inggris tidak diubah (cek audit)")

# ======================================================================
# SIMPAN
# ======================================================================
print("\n".join(log))
print()
if html == original:
    print("Tidak ada perubahan.")
elif DRY:
    print("[DRY-RUN] Tidak ada file yang ditulis.")
else:
    path.with_name(path.name + ".bak_final").write_text(original, encoding="utf-8")
    path.write_text(html, encoding="utf-8")
    print(f"Tersimpan: {path}  (backup: {path.name}.bak_final)")

# ======================================================================
# AUDIT
# ======================================================================
RISKY = [r"terpercaya", r"tertinggi", r"tiga pilar", r"mitra hukum", r"profesionalisme", r"komprehensif",
         r"strategis", r"trusted", r"\bpartners\b", r"leading compan", r"pillars", r"highest", r"reliable",
         r"premier", r"strategic", r"comprehensive", r"utmost", r"unilever", r"savoria", r"magnum",
         r"logos metrolink", r"digital hyperspace", r"bekasi fajar", r"whatsapp", r"wa\.me", r"wa\.link",
         r"klien-item"]
print("\n=== AUDIT: sisa kata rawan ===")
hits = 0
for i, line in enumerate(html.splitlines(), 1):
    body = re.sub(r"'[\w-]+'\s*:", "", line.lower())
    found = [w for w in RISKY if re.search(w, body)]
    if found:
        hits += 1
        print(f"baris {i}: [{', '.join(found)}] {line.strip()[:140]}")
print("Bersih." if not hits else f"\n{hits} baris tersisa (CSS .klien-item/.btn-wa boleh diabaikan). Tempel ke chat bila perlu.")
