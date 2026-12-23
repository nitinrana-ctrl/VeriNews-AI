# VeriNews AI progress

## Phase 2a
- [x] Empty-topic crash fixed
- [x] Crash without API key in environment fixed
- [x] Generated text escaped before display
- [x] Non-English input no longer labelled Fake
- [x] Model name and key read from .env / Streamlit secrets
- [x] Versions pinned, 5 tests passing
- [ ] Gemini models checked with a real key: `python test_genai.py`

## Phase 2b
- [x] Data inspected; cleaned split built by `python ml/prepare_data.py`
      (30,611 train / 7,653 test)
- [ ] Compare Naive Bayes, Logistic Regression, Linear SVM
- [ ] Metrics, explanations
- [ ] FastAPI + first React page

## Added early
- [x] Hindi/Punjabi (via Gemini translation), URL analysis, bias detection (Streamlit page)
- [ ] Tried with a real Gemini key and real news links

## Data
data/raw/Fake.csv and True.csv (not committed), from
https://github.com/surya2821/machine (identical copy: Nahsc0/FakeNews_Detector_Python_ML).
The saved model's training class counts match this data.
Check the dataset's terms and cite ISOT in the report.
