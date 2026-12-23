import joblib
from preprocess import preprocess_text

# Load saved model and vectorizer
model = joblib.load("models/model.pkl")
vectorizer = joblib.load("models/vectorizer.pkl")

def predict_news(news_text):
    # Clean text
    cleaned_text = preprocess_text(news_text)

    # Convert to TF-IDF
    vector = vectorizer.transform([cleaned_text])

    # The model was trained on English only
    letters = [c for c in news_text if c.isalpha()]
    non_latin = sum(not c.isascii() for c in letters)
    if vector.nnz == 0 or non_latin > len(letters) / 2:
        return "⚠️ Cannot analyse: only English news text is supported right now.", None

    # Predict
    prediction = model.predict(vector)[0]

    # Confidence score
    confidence = model.predict_proba(vector).max() * 100

    if prediction == 0:
     label = "⚠️ Fake News Detected"
    else:
     label = "✅ Real News Detected"

    return label, confidence


# Test
if __name__ == "__main__":
    news = input("Enter News:\n\n")

    result, confidence = predict_news(news)

    print("\nPrediction :", result)
    if confidence is not None:
        print(f"Confidence : {confidence:.2f}%")