#!/usr/bin/env python3
"""
patch_index_2.py - tahap 2 untuk index.html notarisdidik.com.
Menangani sisa yang lolos dari tahap 1: entitas &mdash;/&nbsp; dan dictionary terjemahan JS (ID/EN).
Berdiri sendiri: aman dijalankan sebelum atau sesudah patch_index.py.

  python patch_index_2.py index.html --dry-run
  python patch_index_2.py index.html          (backup otomatis: index.html.bak2)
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

# nilai string JS dalam kutip tunggal, boleh ada escape (\')
STR = r"'(?:[^'\\\n]|\\.)*'"


def sub(pattern, new, label, flags=re.DOTALL | re.IGNORECASE):
    global html
    html, n = re.subn(pattern, lambda m: m.group(1) + new if m.groups() else new, html, flags=flags)
    log.append(("OK " if n else "-- ") + label + (f" ({n}x)" if n else " : tidak ketemu"))


def set_key(key, value, label=None):
    """Ganti nilai entri dictionary 'key': '...' (semua kemunculan, ID maupun EN)."""
    sub(rf"('{re.escape(key)}'\s*:\s*)" + STR, f"'{value}'", label or f"Dictionary '{key}'")


# ---------------------------------------------------------- HTML: slogan & footer
DASH = r"(?:—|&mdash;|&#8212;|&#x2014;)"
sub(
    rf"Kecepatan,\s*Ketepatan,\s*dan\s*Transparansi\s*{DASH}\s*Tiga\s*Pilar\s*Pelayanan\s*Kami",
    "Layanan Kenotariatan dan PPAT di Wilayah Bekasi",
    "Slogan 'Tiga Pilar' (HTML/dictionary ID)",
)
sub(
    r"(?:&nbsp;|\s)*(?:·|&middot;|&#183;|&#xB7;)(?:&nbsp;|\s)*WhatsApp:\s*0812[\s\-]*8666[\s\-]*400",
    "",
    "Footer: hapus 'WhatsApp: 0812...'",
)

# ---------------------------------------------------------- Dictionary i18n (kosongkan / netralkan)
set_key("wa-btn-text", "", "Dictionary: teks tombol WhatsApp (ID & EN) dikosongkan")
set_key("partners-title", "", "Dictionary: judul logo klien (ID & EN) dikosongkan")
sub(
    r"('[\w-]+'\s*:\s*)'(?:[^'\\\n]|\\.)*(?:Our Partners|Mitra Kami)(?:[^'\\\n]|\\.)*'",
    "''",
    "Dictionary: label 'Our Partners' dikosongkan",
)
sub(
    r"('[\w-]+'\s*:\s*)'(?:[^'\\\n]|\\.)*Pillars(?:[^'\\\n]|\\.)*'",
    "'Notary & PPAT Services in the Bekasi Area'",
    "Dictionary EN: slogan 'Pillars'",
)

set_key(
    "hero-desc",
    "Authentic deeds drawn up in accordance with the Notary Position Act and PPAT regulations. "
    "Serving individuals, corporations, and institutions in Bekasi City and Bekasi Regency.",
)
set_key(
    "about-p1",
    "The Office of Notary & PPAT Didik Budi Prasetyo, S.H., M.Kn. performs the office of Notary and PPAT "
    "in Bekasi City and Bekasi Regency, serving individuals, business actors, and corporations "
    "in accordance with the applicable laws and regulations.",
)
set_key(
    "about-p3",
    "Every deed is drafted on the basis of Law No. 2 of 2014 on the Notary Position and Government "
    "Regulation No. 37 of 1998 on the PPAT Position, with due regard to legal validity and confidentiality.",
)
set_key(
    "fee-cta",
    "For further information regarding fees, please contact the office by phone.",
)

# ---------------------------------------------------------- Simpan
print("\n".join(log))
print()
if html == original:
    print("Tidak ada perubahan.")
elif DRY:
    print("[DRY-RUN] Tidak ada file yang ditulis.")
else:
    path.with_name(path.name + ".bak2").write_text(original, encoding="utf-8")
    path.write_text(html, encoding="utf-8")
    print(f"Tersimpan: {path}  (backup: {path.name}.bak2)")

# ---------------------------------------------------------- Audit
RISKY = [
    r"terpercaya", r"tertinggi", r"tiga pilar", r"mitra hukum", r"profesionalisme",
    r"trusted", r"\bpartners\b", r"leading compan", r"pillars", r"highest", r"reliable", r"premier",
    r"unilever", r"savoria", r"magnum", r"logos metrolink", r"digital hyperspace", r"bekasi fajar",
    r"whatsapp", r"wa\.me", r"wa\.link",
]
print("\n=== AUDIT: sisa kata rawan ===")
hits = 0
for i, line in enumerate(html.splitlines(), 1):
    body = re.sub(r"'[\w-]+'\s*:", "", line.lower())  # abaikan nama key
    found = [w for w in RISKY if re.search(w, body)]
    if found:
        hits += 1
        print(f"baris {i}: [{', '.join(found)}] {line.strip()[:140]}")
print("Bersih." if not hits else f"\n{hits} baris tersisa. Tempel ke chat bila perlu.")
