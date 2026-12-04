"""
Eksperimen Ablasi Biner (Tanpa Kelas Netral / Bintang 3)
Perbandingan Empiris 3-Kelas (N=71.221) vs 2-Kelas Biner (N=68.488)
Mata Kuliah: AM552 - Data Science of IS (FTI UKSW)
"""

import json
import os
import re
import time
import warnings

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.calibration import CalibratedClassifierCV
from sklearn.dummy import DummyClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    balanced_accuracy_score,
    confusion_matrix,
    f1_score,
    matthews_corrcoef,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import GridSearchCV, StratifiedKFold, train_test_split
from sklearn.naive_bayes import ComplementNB
from sklearn.pipeline import Pipeline
from sklearn.svm import LinearSVC

warnings.filterwarnings("ignore")

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
RAW_CSV_PATH = os.path.join(ROOT_DIR, "dataset", "RAW_DATASET_GENAI_INDONESIA_AM522B.csv")
SLANG_PATH = os.path.join(ROOT_DIR, "03_data_preparation", "slang_dictionary_id.json")
THREE_CLASS_JSON = os.path.join(ROOT_DIR, "models", "modeling_results_summary.json")

OUT_JSON = os.path.join(ROOT_DIR, "models", "binary_ablation_results.json")
OUT_FIG = os.path.join(ROOT_DIR, "05_evaluation", "figures", "03_ablation_3class_vs_binary.png")

RANDOM_SEED = 42
CLASSES = ["0_Negative", "1_Positive"]


def load_slang():
    with open(SLANG_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def preprocess_text(text, slang_map):
    if not isinstance(text, str):
        return ""
    text = text.lower()
    text = re.sub(r"http\S+|www\.\S+", " ", text)
    text = re.sub(r"(.)\1{2,}", r"\1\1", text)
    tokens = re.findall(r"[a-z0-9]+", text)
    return " ".join(slang_map.get(t, t) for t in tokens)


def evaluate_binary(y_true, y_pred, y_proba):
    y_true_arr = np.asarray(y_true)
    y_true_bin = (y_true_arr == "1_Positive").astype(int)
    pos_prob = np.asarray(y_proba)[:, 1]
    neg_prec = precision_score(y_true_arr, y_pred, pos_label="0_Negative", zero_division=0)
    neg_rec = recall_score(y_true_arr, y_pred, pos_label="0_Negative", zero_division=0)
    neg_f1 = f1_score(y_true_arr, y_pred, pos_label="0_Negative", zero_division=0)
    pos_prec = precision_score(y_true_arr, y_pred, pos_label="1_Positive", zero_division=0)
    pos_rec = recall_score(y_true_arr, y_pred, pos_label="1_Positive", zero_division=0)
    pos_f1 = f1_score(y_true_arr, y_pred, pos_label="1_Positive", zero_division=0)

    return {
        "accuracy": round(float(accuracy_score(y_true_arr, y_pred)), 4),
        "balanced_accuracy": round(float(balanced_accuracy_score(y_true_arr, y_pred)), 4),
        "macro_f1": round(float(f1_score(y_true_arr, y_pred, average="macro", zero_division=0)), 4),
        "weighted_f1": round(float(f1_score(y_true_arr, y_pred, average="weighted", zero_division=0)), 4),
        "macro_precision": round(float(precision_score(y_true_arr, y_pred, average="macro", zero_division=0)), 4),
        "macro_recall": round(float(recall_score(y_true_arr, y_pred, average="macro", zero_division=0)), 4),
        "mcc": round(float(matthews_corrcoef(y_true_arr, y_pred)), 4),
        "roc_auc": round(float(roc_auc_score(y_true_bin, pos_prob)), 4),
        "pr_auc": round(float(average_precision_score(y_true_bin, pos_prob)), 4),
        "per_class": {
            "0_Negative": {"precision": round(float(neg_prec), 4), "recall": round(float(neg_rec), 4), "f1": round(float(neg_f1), 4)},
            "1_Positive": {"precision": round(float(pos_prec), 4), "recall": round(float(pos_rec), 4), "f1": round(float(pos_f1), 4)},
        },
    }


def make_tfidf():
    return TfidfVectorizer(
        ngram_range=(1, 2),
        max_features=15000,
        min_df=3,
        sublinear_tf=True,
    )


def main():
    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    os.makedirs(os.path.dirname(OUT_FIG), exist_ok=True)
    slang_map = load_slang()

    df_raw = pd.read_csv(RAW_CSV_PATH, low_memory=False)
    total_raw = len(df_raw)
    n_neutral = int((df_raw["score"] == 3).sum())

    df = df_raw[df_raw["score"] != 3].copy().reset_index(drop=True)
    df["clean_content"] = df["content"].apply(lambda x: preprocess_text(x, slang_map))
    df["sentiment_binary"] = np.where(df["score"] <= 2, "0_Negative", "1_Positive")
    df["strat_key"] = df["app_name"].astype(str) + "_" + df["sentiment_binary"].astype(str)

    n_neg = int((df["sentiment_binary"] == "0_Negative").sum())
    n_pos = int((df["sentiment_binary"] == "1_Positive").sum())
    print(f"Raw rows: {total_raw:,} | Neutral dropped: {n_neutral:,} ({n_neutral/total_raw*100:.2f}%)")
    print(f"Binary rows: {len(df):,} | Negative: {n_neg:,} ({n_neg/len(df)*100:.2f}%) | Positive: {n_pos:,} ({n_pos/len(df)*100:.2f}%)")

    idx_all = np.arange(len(df))
    idx_train, idx_test = train_test_split(
        idx_all,
        test_size=0.20,
        stratify=df["strat_key"].tolist(),
        random_state=RANDOM_SEED,
    )

    df_train = df.iloc[idx_train].reset_index(drop=True)
    df_test = df.iloc[idx_test].reset_index(drop=True)

    X_train = np.array(df_train["clean_content"].tolist(), dtype=object)
    X_test = np.array(df_test["clean_content"].tolist(), dtype=object)
    y_train = np.array(df_train["sentiment_binary"].tolist())
    y_test = np.array(df_test["sentiment_binary"].tolist())

    id_overlap = len(set(df_train["reviewId"]).intersection(set(df_test["reviewId"])))
    print(f"Train: {len(df_train):,} | Test: {len(df_test):,} | reviewId overlap: {id_overlap}")
    assert id_overlap == 0, "reviewId overlap detected!"

    model_results = []

    # 0. DummyClassifier
    dummy = DummyClassifier(strategy="most_frequent", random_state=RANDOM_SEED)
    dummy.fit(np.zeros((len(X_train), 1)), y_train)
    m_d_tr = evaluate_binary(y_train, dummy.predict(np.zeros((len(X_train), 1))), dummy.predict_proba(np.zeros((len(X_train), 1))))
    m_d_te = evaluate_binary(y_test, dummy.predict(np.zeros((len(X_test), 1))), dummy.predict_proba(np.zeros((len(X_test), 1))))
    model_results.append({
        "model_name": "0. DummyClassifier (Most Frequent Baseline)",
        "train_accuracy": m_d_tr["accuracy"],
        "train_macro_f1": m_d_tr["macro_f1"],
        "cv_macro_f1": None,
        "test": m_d_te,
    })

    # 1. Tuned Logistic Regression
    print("[1/3] Training Tuned Logistic Regression (5-Fold GridSearchCV)...")
    lr_pipe = Pipeline([
        ("tfidf", make_tfidf()),
        ("clf", LogisticRegression(class_weight="balanced", max_iter=500, random_state=RANDOM_SEED)),
    ])
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_SEED)
    gs_lr = GridSearchCV(lr_pipe, param_grid={"clf__C": [0.5, 1.0, 2.0]}, cv=skf, scoring="f1_macro", n_jobs=-1)
    gs_lr.fit(X_train, y_train)
    best_lr = gs_lr.best_estimator_
    lr_pred_te = best_lr.predict(X_test)
    lr_prob_te = best_lr.predict_proba(X_test)
    m_lr_tr = evaluate_binary(y_train, best_lr.predict(X_train), best_lr.predict_proba(X_train))
    m_lr_te = evaluate_binary(y_test, lr_pred_te, lr_prob_te)
    model_results.append({
        "model_name": f"1. Tuned Logistic Regression (C={gs_lr.best_params_['clf__C']}, Balanced)",
        "best_params": gs_lr.best_params_,
        "train_accuracy": m_lr_tr["accuracy"],
        "train_macro_f1": m_lr_tr["macro_f1"],
        "cv_macro_f1": round(float(gs_lr.best_score_), 4),
        "test": m_lr_te,
    })

    # 2. Complement Naive Bayes
    print("[2/3] Training Complement Naive Bayes (5-Fold GridSearchCV)...")
    nb_pipe = Pipeline([
        ("tfidf", make_tfidf()),
        ("clf", ComplementNB()),
    ])
    gs_nb = GridSearchCV(nb_pipe, param_grid={"clf__alpha": [0.2, 0.5, 1.0]}, cv=skf, scoring="f1_macro", n_jobs=-1)
    gs_nb.fit(X_train, y_train)
    best_nb = gs_nb.best_estimator_
    m_nb_tr = evaluate_binary(y_train, best_nb.predict(X_train), best_nb.predict_proba(X_train))
    m_nb_te = evaluate_binary(y_test, best_nb.predict(X_test), best_nb.predict_proba(X_test))
    model_results.append({
        "model_name": f"2. Complement Naive Bayes (alpha={gs_nb.best_params_['clf__alpha']})",
        "best_params": gs_nb.best_params_,
        "train_accuracy": m_nb_tr["accuracy"],
        "train_macro_f1": m_nb_tr["macro_f1"],
        "cv_macro_f1": round(float(gs_nb.best_score_), 4),
        "test": m_nb_te,
    })

    # 3. Calibrated LinearSVC
    print("[3/3] Training Calibrated LinearSVC (C=0.5, Balanced)...")
    svc_pipe = Pipeline([
        ("tfidf", make_tfidf()),
        ("clf", CalibratedClassifierCV(LinearSVC(C=0.5, class_weight="balanced", random_state=RANDOM_SEED), cv=3)),
    ])
    svc_pipe.fit(X_train, y_train)
    m_svc_tr = evaluate_binary(y_train, svc_pipe.predict(X_train), svc_pipe.predict_proba(X_train))
    m_svc_te = evaluate_binary(y_test, svc_pipe.predict(X_test), svc_pipe.predict_proba(X_test))
    model_results.append({
        "model_name": "3. Calibrated LinearSVC (C=0.5, Balanced Margin)",
        "best_params": {"clf__C": 0.5},
        "train_accuracy": m_svc_tr["accuracy"],
        "train_macro_f1": m_svc_tr["macro_f1"],
        "cv_macro_f1": None,
        "test": m_svc_te,
    })

    t0 = time.perf_counter()
    _ = best_lr.predict_proba(X_test[:1000])
    ms_per_review = ((time.perf_counter() - t0) / 1000.0) * 1000.0

    cm_lr = confusion_matrix(y_test, lr_pred_te, labels=CLASSES)
    cm_lr_norm = cm_lr.astype(float) / cm_lr.sum(axis=1)[:, np.newaxis] * 100.0

    per_app_lr = []
    for app_name, cnt in df_test["app_name"].value_counts().items():
        mask = (df_test["app_name"] == app_name).values
        m_app = evaluate_binary(y_test[mask], lr_pred_te[mask], lr_prob_te[mask])
        per_app_lr.append({
            "app_name": app_name,
            "n_test": int(cnt),
            "macro_f1": m_app["macro_f1"],
            "accuracy": m_app["accuracy"],
            "balanced_accuracy": m_app["balanced_accuracy"],
            "roc_auc": m_app["roc_auc"],
            "mcc": m_app["mcc"],
        })

    best_c = gs_lr.best_params_["clf__C"]

    def build_lr():
        return Pipeline([
            ("tfidf", make_tfidf()),
            ("clf", LogisticRegression(C=best_c, class_weight="balanced", max_iter=500, random_state=RANDOM_SEED)),
        ])

    train_texts_set = set(df_train["clean_content"].tolist())
    test_series = df_test["clean_content"]
    is_in_train = test_series.isin(train_texts_set).values
    is_first_in_test = ~test_series.duplicated(keep="first").values
    mask_unseen = (~is_in_train) & is_first_in_test
    mask_sub5 = test_series.str.split().str.len().fillna(0).values >= 5

    m_unseen = evaluate_binary(y_test[mask_unseen], lr_pred_te[mask_unseen], lr_prob_te[mask_unseen])
    m_sub5 = evaluate_binary(y_test[mask_sub5], lr_pred_te[mask_sub5], lr_prob_te[mask_sub5])

    loao_results = []
    for held_app in ["DeepSeek - AI Assistant", "Claude by Anthropic", "Google Gemini"]:
        tr_sub = df[df["app_name"] != held_app]
        te_sub = df[df["app_name"] == held_app]
        p_loao = build_lr()
        p_loao.fit(tr_sub["clean_content"].values, tr_sub["sentiment_binary"].values)
        pr_loao = p_loao.predict(te_sub["clean_content"].values)
        pb_loao = p_loao.predict_proba(te_sub["clean_content"].values)
        m_loao = evaluate_binary(te_sub["sentiment_binary"].values, pr_loao, pb_loao)
        loao_results.append({
            "held_out_app": held_app,
            "n_train": int(len(tr_sub)),
            "n_test": int(len(te_sub)),
            "metrics": m_loao,
        })

    rng = np.random.default_rng(RANDOM_SEED)
    y_shuf = rng.permutation(y_train)
    p_shuf = build_lr()
    p_shuf.fit(X_train, y_shuf)
    m_shuf = evaluate_binary(y_test, p_shuf.predict(X_test), p_shuf.predict_proba(X_test))

    with open(THREE_CLASS_JSON, "r", encoding="utf-8") as f:
        three_cls = json.load(f)

    summary = {
        "dataset": {
            "raw_rows": total_raw,
            "neutral_star3_dropped": n_neutral,
            "neutral_pct": round(n_neutral / total_raw * 100, 2),
            "binary_rows": int(len(df)),
            "negative_rows": n_neg,
            "negative_pct": round(n_neg / len(df) * 100, 2),
            "positive_rows": n_pos,
            "positive_pct": round(n_pos / len(df) * 100, 2),
            "train_rows_80pct": int(len(df_train)),
            "test_rows_20pct": int(len(df_test)),
            "review_id_overlap": id_overlap,
        },
        "three_class_reference": three_cls["model_comparison"],
        "binary_model_comparison": model_results,
        "binary_lr_confusion_matrix": {
            "labels": CLASSES,
            "raw_counts": cm_lr.tolist(),
            "row_normalized_pct": [[round(float(v), 2) for v in row] for row in cm_lr_norm],
        },
        "binary_lr_per_app": per_app_lr,
        "binary_lr_latency_ms_per_review": round(float(ms_per_review), 3),
        "binary_lr_audits": {
            "zero_id_overlap": id_overlap == 0,
            "unseen_text_0pct_overlap": {"n_rows": int(mask_unseen.sum()), "metrics": m_unseen},
            "substantive_ge5_words": {"n_rows": int(mask_sub5.sum()), "metrics": m_sub5},
            "leave_one_app_out": {
                "avg_macro_f1": round(float(np.mean([r["metrics"]["macro_f1"] for r in loao_results])), 4),
                "avg_roc_auc": round(float(np.mean([r["metrics"]["roc_auc"] for r in loao_results])), 4),
                "per_app": loao_results,
            },
            "permutation_sanity_test": m_shuf,
        },
    }

    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)

    plt.rcParams["font.sans-serif"] = "DejaVu Sans"
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 5.4), dpi=180, gridspec_kw={"width_ratios": [1.35, 1.0]})

    lr_3c = next(m for m in three_cls["model_comparison"] if "Logistic Regression" in m["model_name"])
    metrics_labels = ["Macro F1", "Balanced\nAccuracy", "ROC-AUC", "MCC", "Accuracy"]
    vals_3c = [
        lr_3c["test_macro_f1"],
        lr_3c["test_balanced_acc"],
        lr_3c["test_roc_auc"],
        lr_3c["test_mcc"],
        lr_3c["test_accuracy"],
    ]
    vals_bin = [
        m_lr_te["macro_f1"],
        m_lr_te["balanced_accuracy"],
        m_lr_te["roc_auc"],
        m_lr_te["mcc"],
        m_lr_te["accuracy"],
    ]
    x = np.arange(len(metrics_labels))
    w = 0.35
    b1 = ax1.bar(x - w / 2, vals_3c, w, label="3-Kelas (+Netral Bintang 3, N=14.245 uji)", color="#64748B")
    b2 = ax1.bar(x + w / 2, vals_bin, w, label="2-Kelas Biner (Tanpa Netral, N=13.698 uji)", color="#0284C7")
    ax1.set_ylim(0, 1.08)
    ax1.set_xticks(x)
    ax1.set_xticklabels(metrics_labels, fontsize=9.5, fontweight="bold")
    ax1.set_ylabel("Skor Evaluasi (0,00 – 1,00)", fontsize=10, fontweight="bold", color="#0F243E")
    ax1.set_title("Dampak Take-Out Kelas Netral pada Tuned Logistic Regression", fontsize=11, fontweight="bold", color="#0F243E", pad=10)
    ax1.grid(axis="y", linestyle="--", alpha=0.35)
    ax1.legend(loc="lower right", fontsize=8.5, frameon=True)

    for bar in b1:
        h = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width() / 2, h + 0.015, f"{h:.4f}".replace(".", ","), ha="center", va="bottom", fontsize=8, color="#334155", fontweight="bold")
    for bar, base_v in zip(b2, vals_3c):
        h = bar.get_height()
        diff = h - base_v
        ax1.text(bar.get_x() + bar.get_width() / 2, h + 0.015, f"{h:.4f}\n(+{diff:.2f})".replace(".", ","), ha="center", va="bottom", fontsize=8, color="#0369A1", fontweight="bold")

    im = ax2.imshow(cm_lr_norm, interpolation="nearest", cmap="Blues", vmin=0, vmax=100)
    plt.colorbar(im, ax=ax2, fraction=0.046, pad=0.04, label="Persentase Baris (%)")
    disp_lbl = ["Negatif\n(Bintang 1–2)", "Positif\n(Bintang 4–5)"]
    ax2.set_xticks([0, 1])
    ax2.set_yticks([0, 1])
    ax2.set_xticklabels(disp_lbl, fontsize=9.5, fontweight="bold")
    ax2.set_yticklabels(disp_lbl, fontsize=9.5, fontweight="bold")
    ax2.set_xlabel("Prediksi Model", fontsize=10, fontweight="bold", color="#0F243E")
    ax2.set_ylabel("Label Aktual", fontsize=10, fontweight="bold", color="#0F243E")
    ax2.set_title("Confusion Matrix Biner (N = 13.698 Data Uji)", fontsize=11, fontweight="bold", color="#0F243E", pad=10)

    for i in range(2):
        for j in range(2):
            cnt_v = cm_lr[i, j]
            pct_v = cm_lr_norm[i, j]
            col_t = "white" if pct_v > 55 else "#0F172A"
            cnt_str = f"{cnt_v:,}".replace(",", ".")
            pct_str = f"{pct_v:.1f}%".replace(".", ",")
            ax2.text(j, i, f"{cnt_str}\n({pct_str})", ha="center", va="center", color=col_t, fontsize=10.5, fontweight="bold")

    fig.suptitle(
        "Uji Ablasi Kelas Netral (Bintang 3): Evaluasi 3-Kelas vs 2-Kelas Biner — AM552 Kelompok 2",
        fontsize=12.5,
        fontweight="bold",
        color="#0F243E",
        y=1.01,
    )
    plt.tight_layout()
    plt.savefig(OUT_FIG, dpi=180, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved JSON: {OUT_JSON}")
    print(f"Saved FIG:  {OUT_FIG}")


if __name__ == "__main__":
    main()
