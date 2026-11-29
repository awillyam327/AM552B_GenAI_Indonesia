"""Membuat diagram siklus DSLC (CRISP-DM) 7 tahap proyek AM552."""

import math
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT_DIR = os.path.join(ROOT_DIR, "06_deployment_reporting", "figures")
OUT_PATH = os.path.join(OUT_DIR, "dslc_cycle_crisp_dm.png")

STAGES = [
    ("Business\nUnderstanding", "Project charter, 8 aplikasi,\n4 aspek ABSA (A1–A4)"),
    ("Pengumpulan\nData", "Scraping Google Play Store\n71.221 ulasan unik"),
    ("Exploratory\nData Analysis", "Kualitas data, sebaran rating,\nRating-Text Discrepancy"),
    ("Data\nPreparation", "Normalisasi slang & typo,\nlabel 3 kelas, split 80:20"),
    ("Modeling", "TF-IDF + Logistic Regression,\nLDA Topic Modeling, ABSA"),
    ("Evaluasi", "Macro F1 0,650 · ROC-AUC 0,883\n6 gerbang audit forensik"),
    ("Deployment", "Prototipe web Streamlit\nCloud (4 menu)"),
]

FILL_COLORS = ["#1E3A5F", "#234569", "#2B547E", "#33608C", "#3B6998", "#2B547E", "#1E3A5F"]
RADIUS = 4.65
BOX_W, BOX_H = 2.95, 1.48


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    fig, ax = plt.subplots(figsize=(13.5, 13.5))
    ax.set_xlim(-6.8, 6.8)
    ax.set_ylim(-6.6, 7.0)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.patch.set_facecolor("white")

    n = len(STAGES)
    centers = []
    for i in range(n):
        ang = math.radians(90 - i * 360 / n)
        centers.append((RADIUS * math.cos(ang), RADIUS * math.sin(ang)))

    # Lingkaran tengah (diperkecil sedikit agar koridor panah lega)
    ax.add_patch(Circle((0, 0), 1.80, facecolor="#E8F0F8", edgecolor="#9BB8D4", linewidth=2.0, zorder=1))
    ax.text(0, 0.56, "DATA SCIENCE\nLIFE CYCLE", ha="center", va="center",
            fontsize=17.5, fontweight="bold", color="#1E3A5F", zorder=2, linespacing=1.18)
    ax.text(0, -0.26, "(CRISP-DM)", ha="center", va="center",
            fontsize=12.5, fontweight="bold", color="#3B6998", zorder=2)
    ax.text(0, -0.92, "ABSA & Topic Modeling\nGenerative AI Indonesia", ha="center", va="center",
            fontsize=9.8, color="#334155", zorder=2, linespacing=1.3)

    # Kotak tahapan
    boxes = []
    for i, ((title, desc), (cx, cy)) in enumerate(zip(STAGES, centers)):
        box = FancyBboxPatch(
            (cx - BOX_W / 2, cy - BOX_H / 2), BOX_W, BOX_H,
            boxstyle="round,pad=0.02,rounding_size=0.22",
            facecolor=FILL_COLORS[i], edgecolor="#0F243E", linewidth=1.4, zorder=3,
        )
        ax.add_patch(box)
        boxes.append(box)

        badge = Circle((cx - BOX_W / 2 + 0.08, cy + BOX_H / 2 - 0.08), 0.30,
                       facecolor="#9BB8D4", edgecolor="#0F243E", linewidth=1.2, zorder=6)
        ax.add_patch(badge)
        ax.text(cx - BOX_W / 2 + 0.08, cy + BOX_H / 2 - 0.08, str(i + 1), ha="center", va="center",
                fontsize=12, fontweight="bold", color="#0F243E", zorder=7)

        ax.text(cx, cy + 0.25, title, ha="center", va="center", fontsize=12.2,
                fontweight="bold", color="white", zorder=4, linespacing=1.06)
        ax.text(cx, cy - 0.43, desc, ha="center", va="center", fontsize=8.5,
                color="#DCE8F4", zorder=4, linespacing=1.25)

    # Panah alur utama (searah jarum jam, kepala panah tegas dan tidak terpotong)
    for i in range(n):
        j = (i + 1) % n
        arrow = FancyArrowPatch(
            centers[i], centers[j], patchA=boxes[i], patchB=boxes[j],
            arrowstyle="-|>", mutation_scale=22,
            connectionstyle="arc3,rad=-0.18", color="#3B6998", linewidth=2.6, zorder=5,
            shrinkA=7, shrinkB=7,
        )
        ax.add_patch(arrow)

    # Panah iterasi perbaikan (Evaluasi [6] -> Data Preparation [4]) melewati koridor terbuka
    # antara lingkaran tengah (y=-1.80) dan kotak bawah (top y~-3.45)
    eval_cx, eval_cy = centers[5]
    prep_cx, prep_cy = centers[3]
    iter_start = (eval_cx + BOX_W / 2 + 0.08, eval_cy - 0.12)
    iter_end = (prep_cx - 0.35, prep_cy + BOX_H / 2 + 0.10)
    iter_arrow = FancyArrowPatch(
        iter_start, iter_end,
        arrowstyle="-|>", mutation_scale=18,
        connectionstyle="arc3,rad=0.22", color="#C85A5A", linewidth=2.0,
        linestyle=(0, (6, 4)), zorder=5,
    )
    ax.add_patch(iter_arrow)
    ax.text(
        -0.35, -2.52, "iterasi perbaikan", ha="center", va="center",
        fontsize=9.5, fontstyle="italic", fontweight="bold", color="#B94A4A", zorder=6,
        bbox=dict(boxstyle="round,pad=0.26", facecolor="white", edgecolor="#E2E8F0", linewidth=0.9),
    )

    ax.text(0, 6.55, "Siklus DSLC Proyek AM552 – Data Science of IS", ha="center", va="center",
            fontsize=17.5, fontweight="bold", color="#0F243E")
    ax.text(0, -6.20,
            "Analisis Komparatif Sentimen Berbasis Aspek (ABSA) dan Pemodelan Topik Pengalaman Pengguna\n"
            "terhadap Aplikasi Mobile Generative AI di Indonesia",
            ha="center", va="center", fontsize=10.2, color="#475569", linespacing=1.35)

    fig.savefig(OUT_PATH, dpi=240, bbox_inches="tight", pad_inches=0.25, facecolor="white")
    print(f"[OK] Diagram tersimpan: {OUT_PATH}")


if __name__ == "__main__":
    main()
