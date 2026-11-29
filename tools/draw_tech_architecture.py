"""Membuat diagram Arsitektur Teknologi Prototipe proyek AM552."""

import os
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT_DIR = os.path.join(ROOT_DIR, "06_deployment_reporting", "figures")
OUT_PATH = os.path.join(OUT_DIR, "arsitektur_teknologi_prototipe.png")

NAVY_DARK = "#0F243E"
NAVY_PRIMARY = "#1E3A5F"
NAVY_MID = "#2B547E"
STEEL_BLUE = "#3B6998"
SOFT_BG = "#EEF4FA"
CARD_BG = "#FFFFFF"
BORDER_SOFT = "#9BB8D4"
TEXT_DARK = "#1E293B"
TEXT_MUTED = "#475569"


def draw_box(ax, x, y, w, h, facecolor, edgecolor, lw=1.2, radius=0.14, zorder=2):
    patch = FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0.02,rounding_size={radius}",
        facecolor=facecolor, edgecolor=edgecolor, linewidth=lw, zorder=zorder,
    )
    ax.add_patch(patch)
    return patch


def draw_layer_container(ax, y, h, num_label, title, tech_badge):
    # Outer container
    draw_box(ax, 0.4, y, 15.2, h, SOFT_BG, BORDER_SOFT, lw=1.4, radius=0.18, zorder=1)
    # Header bar
    draw_box(ax, 0.4, y + h - 0.56, 15.2, 0.56, NAVY_PRIMARY, NAVY_PRIMARY, lw=1.0, radius=0.14, zorder=2)
    ax.text(0.70, y + h - 0.28, f"{num_label}  {title}", ha="left", va="center",
            fontsize=11.0, fontweight="bold", color="white", zorder=3)
    ax.text(15.30, y + h - 0.28, tech_badge, ha="right", va="center",
            fontsize=9.0, fontweight="bold", color="#BFD7ED", zorder=3)


def draw_arrow(ax, x1, y1, x2, y2, color=STEEL_BLUE, style="-|>", ms=16, lw=2.0):
    arr = FancyArrowPatch(
        (x1, y1), (x2, y2),
        arrowstyle=style, mutation_scale=ms,
        color=color, linewidth=lw, zorder=6,
    )
    ax.add_patch(arr)


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    fig, ax = plt.subplots(figsize=(15.5, 11.2))
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 11.8)
    ax.axis("off")
    fig.patch.set_facecolor("white")

    # Judul Utama
    ax.text(8.0, 11.40, "Arsitektur Teknologi Prototipe Web — GenAI Indonesia ABSA & Discrepancy Analyzer",
            ha="center", va="center", fontsize=15.5, fontweight="bold", color=NAVY_DARK)
    ax.text(8.0, 10.98, "Mata Kuliah AM552 - Data Science of IS · Program Studi S1 Sistem Informasi, FTI UKSW",
            ha="center", va="center", fontsize=10.2, color=TEXT_MUTED)

    # =========================================================================
    # LAPISAN 1: PRESENTATION LAYER (y = 8.20 .. 10.55)
    # =========================================================================
    y1, h1 = 8.25, 2.35
    draw_layer_container(
        ax, y1, h1, "LAPISAN 1", "ANTARMUKA & VISUALISASI (prototype/app.py)",
        "Streamlit · Plotly · HTML/CSS · Font Awesome 6",
    )
    l1_cards = [
        ("1. Dashboard Komparasi", "Filter rentang tanggal, Heatmap\n8x4 ABSA, koreksi rating,\nprioritas perbaikan & keluhan"),
        ("2. Analisis Ulasan Tunggal", "Prediksi real-time, sentimen per\naspek (ABSA), auto-koreksi typo,\nslider Top-N Feature Attribution"),
        ("3. Prediksi Batch (CSV)", "Upload file CSV, filter kolom\ntanggal, kartu KPI discrepancy,\nprioritas ABSA & ekspor .csv"),
        ("4. Detail Metodologi", "Kartu Macro F1 & ROC-AUC,\nmetrik pelengkap, 4 aspek ABSA,\n6 gerbang audit forensik"),
    ]
    cw1, gap1 = 3.45, 0.25
    start_x1 = 0.72
    for idx, (ctitle, cdesc) in enumerate(l1_cards):
        cx = start_x1 + idx * (cw1 + gap1)
        draw_box(ax, cx, y1 + 0.22, cw1, 1.40, CARD_BG, STEEL_BLUE, lw=1.2, radius=0.12, zorder=3)
        # Left accent strip
        draw_box(ax, cx, y1 + 0.22, 0.09, 1.40, NAVY_MID, NAVY_MID, lw=0.5, radius=0.04, zorder=4)
        ax.text(cx + 0.22, y1 + 1.36, ctitle, ha="left", va="center",
                fontsize=9.6, fontweight="bold", color=NAVY_PRIMARY, zorder=5)
        ax.text(cx + 0.22, y1 + 0.72, cdesc, ha="left", va="center",
                fontsize=8.3, color=TEXT_DARK, zorder=5, linespacing=1.32)

    # Panah Lapisan 1 <-> Lapisan 2
    draw_arrow(ax, 6.2, y1 - 0.04, 6.2, 7.66, style="-|>", ms=15, lw=2.0)
    ax.text(6.02, 7.95, "Input Teks / CSV / Filter Tanggal", ha="right", va="center",
            fontsize=8.3, fontweight="bold", color=NAVY_MID)
    draw_arrow(ax, 9.8, 7.66, 9.8, y1 - 0.04, style="-|>", ms=15, lw=2.0)
    ax.text(9.98, 7.95, "Prediksi, Skor ABSA & Data Grafik", ha="left", va="center",
            fontsize=8.3, fontweight="bold", color=NAVY_MID)

    # =========================================================================
    # LAPISAN 2: INFERENCE & NLP ENGINE (y = 5.30 .. 7.62)
    # =========================================================================
    y2, h2 = 5.32, 2.30
    draw_layer_container(
        ax, y2, h2, "LAPISAN 2", "MESIN NLP & INFERENSI ML (core_predictor.py)",
        "Python 3 · scikit-learn · Pandas · NumPy · Regex",
    )
    l2_steps = [
        ("1. Validasi &\nNormalisasi", "Cek input kosong/noise,\nhapus URL, reduksi huruf,\nkamus slang Indonesia"),
        ("2. Koreksi\nTypo OOV", "Damerau-Levenshtein\n+ guardrail merek AI\n(akursi -> akurasi)"),
        ("3. TF-IDF &\nKlasifikasi ML", "TF-IDF 1–2 Gram (15k)\n+ Tuned Logistic\nRegression (Balanced)"),
        ("4. Clause-Level\nABSA (A1–A4)", "Pecah klausa kontras\n(tapi/namun) + polaritas\nspesifik per aspek"),
        ("5. Discrepancy\n& XAI Log-Odds", "Deteksi paradoks rating\n+ bobot kontribusi kata\n(pendorong vs penahan)"),
    ]
    cw2, gap2 = 2.66, 0.31
    start_x2 = 0.72
    for idx, (stitle, sdesc) in enumerate(l2_steps):
        sx = start_x2 + idx * (cw2 + gap2)
        draw_box(ax, sx, y2 + 0.22, cw2, 1.38, NAVY_MID, NAVY_DARK, lw=1.2, radius=0.12, zorder=3)
        ax.text(sx + cw2 / 2, y2 + 1.24, stitle, ha="center", va="center",
                fontsize=9.1, fontweight="bold", color="white", zorder=4, linespacing=1.12)
        ax.text(sx + cw2 / 2, y2 + 0.58, sdesc, ha="center", va="center",
                fontsize=7.9, color="#DCE8F4", zorder=4, linespacing=1.28)
        if idx < len(l2_steps) - 1:
            draw_arrow(ax, sx + cw2 + 0.03, y2 + 0.91, sx + cw2 + gap2 - 0.03, y2 + 0.91,
                       color=NAVY_PRIMARY, style="-|>", ms=13, lw=1.9)

    # Panah Lapisan 3 -> Lapisan 2
    draw_arrow(ax, 8.0, 4.74, 8.0, y2 - 0.04, style="-|>", ms=15, lw=2.0)
    ax.text(8.22, 5.02, "Memuat Artefak Model, Kamus Slang & Pra-Agregasi Harian (Cached)", ha="left", va="center",
            fontsize=8.3, fontweight="bold", color=NAVY_MID)

    # =========================================================================
    # LAPISAN 3: DATA & MODEL ARTIFACT LAYER (y = 2.55 .. 4.70)
    # =========================================================================
    y3, h3 = 2.55, 2.15
    draw_layer_container(
        ax, y3, h3, "LAPISAN 3", "LAPISAN DATA & ARTEFAK MODEL (Storage & Artifacts)",
        "joblib · JSON · CSV · google-play-scraper",
    )
    l3_cards = [
        ("Artefak Model Produksi", "models/genai_absa_pipeline.joblib\nUkuran ~1,2 MB · CPU < 5 ms/ulasan"),
        ("Korpus & Kamus Slang", "71.221 ulasan Google Play Store ID\n+ slang_dictionary_id.json"),
        ("Ringkasan Evaluasi & Audit", "modeling_results_summary.json\n+ 05_evaluation/audit_results.json"),
        ("Pra-Agregasi Harian Ringan", "dashboard_daily_metrics.csv (315 KB)\n+ dashboard_dated_complaints.csv"),
    ]
    for idx, (ctitle, cdesc) in enumerate(l3_cards):
        cx = start_x1 + idx * (cw1 + gap1)
        draw_box(ax, cx, y3 + 0.22, cw1, 1.20, CARD_BG, BORDER_SOFT, lw=1.2, radius=0.12, zorder=3)
        ax.text(cx + cw1 / 2, y3 + 1.10, ctitle, ha="center", va="center",
                fontsize=9.3, fontweight="bold", color=NAVY_PRIMARY, zorder=4)
        ax.text(cx + cw1 / 2, y3 + 0.58, cdesc, ha="center", va="center",
                fontsize=8.1, color=TEXT_DARK, zorder=4, linespacing=1.35)

    # Panah Lapisan 4 -> Lapisan 3
    draw_arrow(ax, 8.0, 1.98, 8.0, y3 - 0.04, style="-|>", ms=15, lw=2.0)
    ax.text(8.22, 2.25, "Sinkronisasi Otomatis & Eksekusi Kontainer Cloud", ha="left", va="center",
            fontsize=8.3, fontweight="bold", color=NAVY_MID)

    # =========================================================================
    # LAPISAN 4: DEPLOYMENT & INFRASTRUCTURE LAYER (y = 0.20 .. 1.94)
    # =========================================================================
    y4, h4 = 0.22, 1.72
    draw_layer_container(
        ax, y4, h4, "LAPISAN 4", "INFRASTRUKTUR & DEPLOYMENT (CI/CD & Cloud Hosting)",
        "Git · GitHub · Streamlit Community Cloud",
    )
    l4_steps = [
        ("Repositori GitHub (Branch main)", "Manajemen versi kode, kolaborasi tim\n& penyimpanan artefak ringan"),
        ("Continuous Deployment (Auto-Deploy)", "Setiap git push memicu pembaruan\nlangsung tanpa konfigurasi manual"),
        ("Streamlit Community Cloud", "Hosting CPU publik (zero-cost)\nRAM < 100 MB (aman batas 1 GB)"),
    ]
    cw4, gap4 = 4.55, 0.45
    start_x4 = 0.72
    for idx, (stitle, sdesc) in enumerate(l4_steps):
        sx = start_x4 + idx * (cw4 + gap4)
        draw_box(ax, sx, y4 + 0.18, cw4, 0.86, CARD_BG, STEEL_BLUE, lw=1.2, radius=0.12, zorder=3)
        ax.text(sx + cw4 / 2, y4 + 0.78, stitle, ha="center", va="center",
                fontsize=9.3, fontweight="bold", color=NAVY_PRIMARY, zorder=4)
        ax.text(sx + cw4 / 2, y4 + 0.40, sdesc, ha="center", va="center",
                fontsize=8.0, color=TEXT_MUTED, zorder=4, linespacing=1.28)
        if idx < len(l4_steps) - 1:
            draw_arrow(ax, sx + cw4 + 0.04, y4 + 0.61, sx + cw4 + gap4 - 0.04, y4 + 0.61,
                       color=STEEL_BLUE, style="-|>", ms=14, lw=2.0)

    fig.savefig(OUT_PATH, dpi=240, bbox_inches="tight", pad_inches=0.22, facecolor="white")
    print(f"[OK] Diagram arsitektur tersimpan: {OUT_PATH}")


if __name__ == "__main__":
    main()
