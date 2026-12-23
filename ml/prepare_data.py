"""Inspect Fake.csv/True.csv and build leak-reduced train/test files.
Put the CSVs in data/raw/, then run:  python ml/prepare_data.py
"""
import json
from pathlib import Path

import pandas as pd
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parent.parent
RAW, OUT = ROOT / "data" / "raw", ROOT / "data" / "processed"


def clean(text):
    s = text.astype(str)
    s = s.str.replace(r"^.{0,100}?\(Reuters\)\s*-\s*", "", regex=True)
    s = s.str.replace(r"(?i)\breuters\b|featured image.*$|(photo|image) (by|via).*$|getty images|pic\.twitter\.com/\S+|https?://\S+", " ", regex=True)
    return s.str.replace(r"\s+", " ", regex=True).str.strip()


def main():
    frames, report = [], {}
    for name, label in [("Fake.csv", 0), ("True.csv", 1)]:
        df = pd.read_csv(RAW / name)
        report[name] = {
            "rows": len(df),
            "columns": list(df.columns),
            "missing": int(df.isna().sum().sum()),
            "blank_text": int(df.text.fillna("").str.strip().eq("").sum()),
            "duplicate_rows": int(df.duplicated().sum()),
            "duplicate_text": int(df.text.duplicated().sum()),
            "says_reuters": int(df.text.str.contains("Reuters", na=False).sum()),
            "subjects": df.subject.value_counts().to_dict(),
        }
        frames.append(df.assign(label=label))
    data = pd.concat(frames, ignore_index=True).dropna(subset=["text"])
    data["text"] = clean(data.text)
    data = data[data.text.str.split().str.len() >= 20]
    key = data.text.str.lower()
    conflicting = data.groupby(key).label.nunique()
    report["texts_with_both_labels"] = int((conflicting > 1).sum())
    data = data[~key.isin(conflicting[conflicting > 1].index)]
    data = data[~data.text.str.lower().duplicated()]
    # subject and date are dropped: subject alone gives away the label
    train, test = train_test_split(data[["text", "label"]], test_size=0.2, stratify=data.label, random_state=42)
    OUT.mkdir(parents=True, exist_ok=True)
    train.to_csv(OUT / "train.csv", index=False)
    test.to_csv(OUT / "test.csv", index=False)
    report["clean"] = {"total": len(data), "fake": int((data.label == 0).sum()), "real": int((data.label == 1).sum()),
                       "train": len(train), "test": len(test)}
    (OUT / "report.json").write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
