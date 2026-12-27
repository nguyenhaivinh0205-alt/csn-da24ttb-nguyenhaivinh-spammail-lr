"""Tải dữ liệu công khai, tiền xử lý, huấn luyện TF-IDF + Logistic Regression.
Chỉ chạy khi muốn huấn luyện lại; main.py dùng mô hình portable đã huấn luyện.
"""
from pathlib import Path
from email import policy
from email.parser import BytesParser
import argparse
import csv
import gzip
import hashlib
import json
import tarfile
import urllib.request
from collections import Counter
from datetime import date

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_auc_score, roc_curve
import sklearn

from model import ROOT, BUNDLE, TOKEN_PATTERN, preprocess, SpamClassifier, sigmoid

BASE = "https://spamassassin.apache.org/old/publiccorpus/"
ARCHIVES = {
    "20030228_easy_ham": 0, "20030228_easy_ham_2": 0,
    "20030228_hard_ham": 0, "20030228_spam": 1, "20030228_spam_2": 1,
}
EXAMPLES = [
    {"name": "Email rác", "label": 1, "text": "Congratulations! You have won a cash prize. Claim your free reward now. Limited time offer; act immediately to collect your prize."},
    {"name": "Email công việc", "label": 0, "text": "Hi team, the meeting has been moved to Thursday afternoon. Please review the attached agenda and send your feedback before the meeting. Thanks."},
    {"name": "Email học tập", "label": 0, "text": "Hi, I have a question about the lecture notes. Is our class meeting in the library on Monday? I will bring my notebook. Thanks."},
    {"name": "Email quảng cáo", "label": 1, "text": "Special offer! Get a huge discount today, absolutely free trial, no obligation. Order now for instant savings. Limited time promotion."},
    {"name": "Ca khó (email hợp lệ)", "label": 0, "text": "Hello, I finished the assignment and attached the draft report. Could you review the results before our class tomorrow? Thank you for your help."},
]


def email_body(raw):
    message = BytesParser(policy=policy.default).parsebytes(raw)
    plain = []
    html = []
    for part in message.walk():
        if part.get_content_disposition() == "attachment" or part.is_multipart():
            continue
        mime = part.get_content_type()
        if mime not in {"text/plain", "text/html"}:
            continue
        try:
            body = part.get_content()
        except Exception:
            payload = part.get_payload(decode=True)
            body = (payload or b"").decode("utf-8", errors="replace")
        if isinstance(body, str):
            (plain if mime == "text/plain" else html).append(body)
    return "\n".join(plain if plain else html)


def corpus_rows(directory):
    directory.mkdir(parents=True, exist_ok=True)
    rows = []
    hashes = {}
    for name, label in ARCHIVES.items():
        path = directory / (name + ".tar.bz2")
        if not path.exists():
            print("Đang tải:", name, flush=True)
            urllib.request.urlretrieve(BASE + path.name, path)
        hashes[path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
        with tarfile.open(path, "r:bz2") as archive:
            # Chỉ đọc nội dung file, không giải nén hoặc chạy tệp đính kèm.
            for member in archive:
                if (not member.isfile() or member.name.split("/")[-1] == "cmds"
                        or member.size > 2_000_000):
                    continue
                f = archive.extractfile(member)
                if f is None: continue
                try:
                    rows.append((email_body(f.read()), label))
                except Exception:
                    continue
    return rows, hashes


def csv_rows(path):
    rows = []
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames or not {"text", "label"} <= set(reader.fieldnames):
            raise ValueError("CSV phải có 2 cột text,label.")
        for row in reader:
            label = str(row["label"]).strip().lower()
            if label not in {"1","0","spam","ham","not spam","không spam"}:
                raise ValueError(f"Nhãn không hợp lệ: {label}")
            rows.append((row["text"], int(label in {"1","spam"})))
    return rows


def clean_rows(rows):
    # Loại trùng CHÍNH XÁC sau tiền xử lý; bỏ mọi bản có nhãn mâu thuẫn.
    unique = {}
    conflict = set()
    for text, label in rows:
        cleaned = preprocess(text)
        if len(cleaned) < 10:
            continue
        if cleaned in unique and unique[cleaned] != label:
            conflict.add(cleaned)
        unique[cleaned] = label
    for item in conflict:
        unique.pop(item, None)
    return list(unique.items())


def train(rows, source, hashes, export_csv=None, output=BUNDLE):
    clean = clean_rows(rows)
    if min(Counter(y for _, y in clean).get(k,0) for k in (0,1)) < 20:
        raise ValueError("Cần ít nhất 20 email sạch của mỗi lớp.")
    X = [t for t, _ in clean]
    y = np.array([y for _, y in clean])
    train_text, test_text, train_y, test_y = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    # Fit vocabulary + IDF chỉ trên TRAIN; test chỉ transform.
    vectorizer = TfidfVectorizer(token_pattern=TOKEN_PATTERN, lowercase=False,
                                 ngram_range=(1, 2), min_df=3, max_features=20000,
                                 norm="l2", sublinear_tf=False)
    X_train = vectorizer.fit_transform(train_text)
    X_test = vectorizer.transform(test_text)
    lr = LogisticRegression(C=3.0, max_iter=1000, random_state=42)
    lr.fit(X_train, train_y)
    probs = lr.predict_proba(X_test)[:, 1]
    fpr, tpr, _ = roc_curve(test_y, probs)
    bundle = {
        "features": vectorizer.get_feature_names_out().tolist(),
        "idf": vectorizer.idf_.tolist(), "weights": lr.coef_[0].tolist(),
        "intercept": float(lr.intercept_[0]),
        "test_labels": test_y.tolist(), "test_scores": probs.tolist(),
        "roc": np.stack([fpr, tpr], axis=1).tolist(),
        "auc": float(roc_auc_score(test_y, probs)),
        "examples": EXAMPLES,
        "metadata": {
            "source": source, "source_url": BASE + "readme.html" if source == "Apache SpamAssassin Public Mail Corpus" else "",
            "archive_hashes": hashes, "raw_count": len(rows), "samples": len(clean),
            "spam": int(y.sum()), "ham": int(len(y)-y.sum()),
            "train": len(train_y), "test": len(test_y),
            "train_spam": int(train_y.sum()), "test_spam": int(test_y.sum()),
            "training_date": str(date.today()), "sklearn_version": sklearn.__version__,
            "random_state": 42, "c": 3.0,
        }
    }
    with gzip.open(output, "wt", encoding="utf-8") as f:
        json.dump(bundle, f, ensure_ascii=False, allow_nan=False, separators=(",",":"))
    # Xác nhận mô hình portable tái tạo đúng xác suất của scikit-learn.
    portable = SpamClassifier(output)
    for text in test_text[:30]:
        expected = float(lr.predict_proba(vectorizer.transform([preprocess(text)]))[0,1])
        actual = portable.analyze(text[:30000])["probability"]
        if len(text) <= 30000 and abs(expected - actual) > 1e-9:
            raise AssertionError("Portable inference mismatch")
    metrics = portable.evaluate()
    print("Dataset:", bundle["metadata"])
    print("Test:", {k:v for k,v in metrics.items() if k!="roc"})
    for e in EXAMPLES:
        print(e["name"], portable.analyze(e["text"])["probability"])
    if export_csv:
        with export_csv.open("w", encoding="utf-8-sig", newline="") as f:
            writer = csv.writer(f); writer.writerow(["text","label"]); writer.writerows(clean)
        print("CSV saved locally:", export_csv)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Huấn luyện lại bộ lọc spam")
    parser.add_argument("--cache", type=Path, default=ROOT / "corpus")
    parser.add_argument("--csv", type=Path)
    parser.add_argument("--export-csv", type=Path)
    args = parser.parse_args()
    if args.csv:
        rows, hashes, source = csv_rows(args.csv), {}, "CSV người dùng cung cấp"
    else:
        rows, hashes = corpus_rows(args.cache)
        source = "Apache SpamAssassin Public Mail Corpus"
    train(rows, source, hashes, args.export_csv)
