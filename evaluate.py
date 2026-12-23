import joblib
import pandas as pd
from sklearn.base import clone
from sklearn.metrics import accuracy_score, precision_recall_fscore_support
from preprocess import preprocess_text

train = pd.read_csv("data/processed/train.csv")
test = pd.read_csv("data/processed/test.csv")

# fresh copies, so your saved model is not changed
vectorizer = clone(joblib.load("models/vectorizer.pkl"))
model = clone(joblib.load("models/model.pkl"))

model.fit(vectorizer.fit_transform(train.text.apply(preprocess_text)), train.label)
pred = model.predict(vectorizer.transform(test.text.apply(preprocess_text)))

p, r, f, _ = precision_recall_fscore_support(test.label, pred, average="macro")
print(f"Accuracy  {accuracy_score(test.label, pred):.2%}")
print(f"Precision {p:.2%}\nRecall    {r:.2%}\nF1-score  {f:.2%}")