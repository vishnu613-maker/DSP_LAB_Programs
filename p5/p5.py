import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, accuracy_score

# Sample URL feature extraction function
def extract_features(url):
    features = {
        'url_length': len(url),
        'has_at_symbol': 1 if '@' in url else 0,
        'has_https': 1 if url.startswith('https') else 0,
        'has_ip': 1 if any(char.isdigit() for char in url.split("//")[-1].split("/")[0]) else 0,
        'count_hyphens': url.count('-'),
        'count_dots': url.count('.'),
    }
    return features

# Sample dataset - list of URLs and labels (1=phishing, 0=legitimate)
data = [
    ("http://192.168.0.1/login", 1),
    ("https://secure-bank.com/login", 0),
    ("http://phishing-site.com@evil.com", 1),
    ("https://paypal.com", 0),
    ("http://free-money.com", 1),
    ("https://google.com", 0),
    ("http://bit.ly/redirect", 1),
    ("https://openai.com", 0),
    ("http://update.security-check.com", 1),
    ("https://facebook.com", 0),
    ("http://account-verification.com/login", 1),
    ("https://twitter.com/login", 0),
    ("http://easy-loan.com/apply", 1),
    ("https://github.com", 0),
    ("http://click-here-to-win-prize.com", 1),
    ("https://linkedin.com", 0),
    ("http://secure-paypal.com.badsite.ru", 1),
    ("https://microsoft.com", 0),
    ("http://bankofamerica.com.login.verify.info", 1),
    ("https://apple.com", 0),
    ("http://freegiftcard.com", 1),
    ("https://amazon.com", 0),
    ("http://secure-payments.com@evil.com", 1),
    ("https://stackoverflow.com", 0),
]


# Prepare feature dataframe
urls, labels = zip(*data)
features = [extract_features(url) for url in urls]
df = pd.DataFrame(features)
df['label'] = labels

# Train-Test split
X_train, X_test, y_train, y_test = train_test_split(
    df.drop('label', axis=1), df['label'], test_size=0.3, random_state=42)

# Train Logistic Regression model
model = LogisticRegression()
model.fit(X_train, y_train)

# Predictions
y_pred = model.predict(X_test)

# Evaluation
print("Accuracy:", accuracy_score(y_test, y_pred))
print("Classification Report:\n", classification_report(y_test, y_pred))
