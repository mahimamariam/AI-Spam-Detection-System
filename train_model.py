import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
from sklearn.metrics import accuracy_score

data = pd.read_csv("spam.csv", encoding="latin-1")

data = data[['v1', 'v2']]
data.columns = ['label', 'message']

data['label'] = data['label'].map({
    'ham': 0,
    'spam': 1
})

extra_data = pd.DataFrame({
    "message": [
        "Double your money in just 7 days limited opportunity",
        "Congratulations you won ten lakh rupees click here",
        "Claim your lottery winnings now send bank details",
        "Your bank account is blocked verify immediately",
        "Win cash prize now click this link",
        "Free iPhone claim your reward before midnight",
        "Earn money from home without work",
        "Your ATM card will be blocked update KYC now",
        "Exclusive offer buy now limited time",
        "You are lucky winner claim prize now",

        "Hi Mahima please attend the review meeting tomorrow",
        "Your order has been delivered successfully",
        "Happy birthday wishing you a wonderful year",
        "Can you send me the notes after class",
        "The meeting is scheduled tomorrow at 10 AM",
        "Good morning have a nice day",
        "Please bring your record book tomorrow",
        "Your payment receipt has been emailed",
        "Project discussion will start at 3 PM",
        "Congratulations on completing your internship project"
    ],
    "label": [
        1,1,1,1,1,1,1,1,1,1,
        0,0,0,0,0,0,0,0,0,0
    ]
})

data = pd.concat([data, extra_data], ignore_index=True)

X = data['message']
y = data['label']

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

model = Pipeline([
    ('vectorizer', TfidfVectorizer(
        stop_words="english",
        ngram_range=(1, 2)
    )),
    ('classifier', MultinomialNB())
])

model.fit(X_train, y_train)

predictions = model.predict(X_test)
accuracy = accuracy_score(y_test, predictions)

print("Model Accuracy:", round(accuracy * 100, 2), "%")

joblib.dump(model, "spam_model.pkl")

print("Improved spam_model.pkl created successfully!")