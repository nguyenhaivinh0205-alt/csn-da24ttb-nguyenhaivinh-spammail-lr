"""Tiền xử lý văn bản, TF-IDF và suy luận Logistic Regression.
Dự đoán dùng trọng số đã huấn luyện bởi scikit-learn, không phải luật từ khóa.
"""
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
import gzip
import json
import math
import re
import unicodedata

ROOT = Path(__file__).resolve().parent
BUNDLE = ROOT / "model_lr.json.gz"
TOKEN_PATTERN = r"(?u)\b\w\w+\b"


class TextHTMLParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style"}:
            self.skip += 1
        elif not self.skip:
            self.parts.append(" ")

    def handle_endtag(self, tag):
        if tag in {"script", "style"} and self.skip:
            self.skip -= 1
        elif not self.skip:
            self.parts.append(" ")

    def handle_data(self, data):
        if not self.skip:
            self.parts.append(data)


def preprocess(text):
    """Chuẩn hóa Unicode, hạ chữ, bỏ thẻ HTML và thay URL/email/số.
    Không truy cập URL hoặc thực thi HTML hay mã nhúng."""
    text = unicodedata.normalize("NFKC", str(text))
    if re.search(r"<\s*/?\s*(?:html|body|div|p|a|br|table|font|script|style|span|head|img|h[1-6])\b", text, re.I):
        parser = TextHTMLParser()
        try:
            parser.feed(text)
            text = " ".join(parser.parts)
        except Exception:
            text = re.sub(r"<[^>]*>", " ", text)
    text = text.lower()
    text = re.sub(r"\b(?:https?://|www\.)[^\s<>]+", " urltoken ", text)
    text = re.sub(r"\b[\w.+-]+@[\w.-]+\.[a-z]{2,}\b", " mailtoken ", text)
    text = re.sub(r"\b\d+(?:[.,]\d+)*\b", " numbertoken ", text)
    return " ".join(text.split())


def ngrams(text):
    tokens = re.findall(TOKEN_PATTERN, preprocess(text))
    return tokens + [a + " " + b for a, b in zip(tokens, tokens[1:])]


def sigmoid(z):
    if z >= 0:
        return 1 / (1 + math.exp(-z))
    ez = math.exp(z)
    return ez / (1 + ez)


def metrics_at(y, probabilities, threshold):
    tp = fp = fn = tn = 0
    for truth, score in zip(y, probabilities):
        pred = int(score >= threshold)
        if truth == 1 and pred == 1: tp += 1
        elif truth == 1: fn += 1
        elif pred == 1: fp += 1
        else: tn += 1
    n = len(y)
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    return {"accuracy": (tp + tn) / n, "precision": precision, "recall": recall,
            "f1": 2 * precision * recall / (precision + recall) if precision + recall else 0.0,
            "matrix": {"tn": tn, "fp": fp, "fn": fn, "tp": tp}, "threshold": threshold}


class SpamClassifier:
    def __init__(self, path=BUNDLE):
        with gzip.open(path, "rt", encoding="utf-8") as f:
            self.bundle = json.load(f)
        self.features = self.bundle["features"]
        self.feature_map = {name: i for i, name in enumerate(self.features)}
        self.idf = self.bundle["idf"]
        self.weights = self.bundle["weights"]
        self.intercept = self.bundle["intercept"]

    def analyze(self, text, threshold=0.5):
        if not isinstance(text, str) or not text.strip():
            raise ValueError("Vui lòng nhập nội dung email.")
        if len(text) > 30000:
            raise ValueError("Email tối đa 30.000 ký tự.")
        if isinstance(threshold, bool):
            raise ValueError("Ngưỡng không hợp lệ.")
        try:
            threshold = float(threshold)
        except (TypeError, ValueError):
            raise ValueError("Ngưỡng không hợp lệ.") from None
        if not math.isfinite(threshold) or not 0.05 <= threshold <= 0.95:
            raise ValueError("Ngưỡng phải nằm trong khoảng 5% đến 95%.")
        counts = Counter(ngrams(text))
        raw = {self.feature_map[t]: c * self.idf[self.feature_map[t]]
               for t, c in counts.items() if t in self.feature_map}
        norm = math.sqrt(sum(v * v for v in raw.values()))
        tfidf = {i: v / norm for i, v in raw.items()} if norm else {}
        contribution = [(self.features[i], v, self.weights[i], v * self.weights[i])
                        for i, v in tfidf.items()]
        z = self.intercept + sum(c[3] for c in contribution)
        p = sigmoid(z)
        reasons = [{"term": t, "tfidf": v, "coefficient": w, "contribution": c}
                   for t, v, w, c in sorted(contribution, key=lambda x: abs(x[3]), reverse=True)[:10]]
        return {"probability": p, "class": int(p >= threshold), "threshold": threshold,
                "logit": z, "recognized_features": len(tfidf), "recognized_ratio": len(tfidf)/max(len(counts),1),
                "insufficient": not bool(tfidf), "reasons": reasons,
                "metrics": self.evaluate(threshold)}

    def evaluate(self, threshold=0.5):
        m = metrics_at(self.bundle["test_labels"], self.bundle["test_scores"], threshold)
        m.update(auc=self.bundle["auc"], roc=self.bundle["roc"])
        return m

    def info(self):
        return {**self.bundle["metadata"], "features": len(self.features), "intercept": self.intercept,
                "metrics": self.evaluate(), "examples": self.bundle["examples"]}
