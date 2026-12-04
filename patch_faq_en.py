#!/usr/bin/env python3
"""
patch_faq_en.py - bereskan sisa kata rawan di FAQ bahasa Inggris (faq2-a, faq4-a, faq5-a).
Hanya mengganti frasa yang bermasalah, sisa kalimat FAQ tidak disentuh.

  python patch_faq_en.py index.html --dry-run
  python patch_faq_en.py index.html            (backup: index.html.bak_faq)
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
F = re.IGNORECASE
log = []


def sub(pattern, new, label):
    global html
    html, n = re.subn(pattern, new, html, flags=F)
    log.append(("OK " if n else "-- ") + label + (f" ({n}x)" if n else " : tidak ketemu"))
    return n


# faq4-a: "...obligation we uphold with the utmost seriousness."
sub(r"(?:that\s+)?we\s+uphold\s+with\s+the\s+utmost\s+seriousness", "that applies to Notaries",
    "faq4-a: 'utmost seriousness'")

# faq5-a: "Our office is strategically located in ..."
sub(r"\bstrategically\s+located\b", "located", "faq5-a: 'strategically located'")

# faq2-a: 'comprehensive' -> coba hapus anak kalimatnya dulu, kalau tidak cocok hapus katanya saja
n = sub(r",\s*(?:so\s+that|allowing|enabling|thus|therefore)\s+[^.'\\\n]*?comprehensive(?:ly)?(?=\s*\.)", "",
        "faq2-a: anak kalimat 'comprehensive(ly)'")
if not n:
    sub(r"\s+comprehensively(?=[\s.,])", "", "faq2-a (cadangan): hapus 'comprehensively'")
    sub(r"\bcomprehensive\s+", "", "faq2-a (cadangan): hapus 'comprehensive'")

print("\n".join(log))
print()
if html == original:
    print("Tidak ada perubahan.")
elif DRY:
    print("[DRY-RUN] Tidak ada file yang ditulis.")
else:
    path.with_name(path.name + ".bak_faq").write_text(original, encoding="utf-8")
    path.write_text(html, encoding="utf-8")
    print(f"Tersimpan: {path}  (backup: {path.name}.bak_faq)")

print("\n=== AUDIT ===")
hits = 0
for i, line in enumerate(html.splitlines(), 1):
    body = re.sub(r"'[\w-]+'\s*:", "", line.lower())
    found = [w for w in ("comprehensive", "utmost", "strategic", "trusted", "reliable", "highest", "premier") if w in body]
    if found:
        hits += 1
        print(f"baris {i}: [{', '.join(found)}] {line.strip()[:200]}")
print("Bersih." if not hits else f"{hits} baris tersisa. Tempel baris lengkapnya ke chat.")
