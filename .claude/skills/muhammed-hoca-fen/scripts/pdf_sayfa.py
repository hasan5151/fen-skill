#!/usr/bin/env python3
"""PDF sayfasını PNG'ye çevirir (çıkmış soruları resim olarak okumak için).

Kullanım: python pdf_sayfa.py <dosya.pdf> <sayfa_no | 3-6> [--olcek 2] [--cikti klasör]
Gerekli: pip install pypdfium2
"""
import argparse
import os
import sys


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf")
    ap.add_argument("sayfalar", help="1 tabanlı: 5 ya da 3-6")
    ap.add_argument("--olcek", type=float, default=2.0)
    ap.add_argument("--cikti", default=None)
    a = ap.parse_args()
    try:
        import pypdfium2 as pdfium
    except ImportError:
        sys.exit("pip install pypdfium2")
    pdf = pdfium.PdfDocument(a.pdf)
    if "-" in a.sayfalar:
        bas, son = (int(x) for x in a.sayfalar.split("-"))
    else:
        bas = son = int(a.sayfalar)
    d = a.cikti or os.path.splitext(a.pdf)[0] + "_sayfalar"
    os.makedirs(d, exist_ok=True)
    for n in range(bas, min(son, len(pdf)) + 1):
        img = pdf[n - 1].render(scale=a.olcek).to_pil()
        yol = os.path.join(d, f"sayfa_{n:02d}.png")
        img.save(yol)
        print(yol)


if __name__ == "__main__":
    main()
