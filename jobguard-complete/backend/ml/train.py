# ============================================================
#  ml/train.py — Train the Scam Detection ML Model
#
#  Usage:
#    cd backend
#    python ml/train.py
#
#  Saves: ml/model.pkl
# ============================================================

import pickle
import os
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score
from sklearn.pipeline import Pipeline

# ─────────────────────────────────────────────────────────────
#  Training data
#  Label: 1 = scam, 0 = legitimate
#  In production: load from MongoDB or a real labeled CSV dataset
# ─────────────────────────────────────────────────────────────
TRAINING_DATA = [
    # ── SCAM samples ── label=1
    ("Congratulations! You are selected for WFH job. Pay ₹1500 registration fee URGENT only 3 seats left", 1),
    ("URGENT: Data entry job. ₹45000/month. No experience. Pay ₹999 to confirm slot tonight!", 1),
    ("Dear candidate, you have been selected. Pay ₹800 documentation fee via UPI to join", 1),
    ("Earn ₹50000/month from home. Part time easy work. WhatsApp 9876543210 immediately", 1),
    ("Form filling job. ₹500 per form. Pay ₹1200 training kit fee. Limited seats hurry", 1),
    ("Internship offer ₹25000/month. Send ₹600 registration fee. Joining in 2 days!", 1),
    ("Guaranteed job offer. No interview. Direct joining. Pay security deposit ₹2000 now", 1),
    ("Amazon work from home job. Pack boxes. ₹40000/month. Pay processing fee ₹1500 urgently", 1),
    ("You are selected for HR position. Pay ₹1000 ID card fee within 24 hours", 1),
    ("Copy paste work from home. Earn ₹800/day. Pay ₹500 registration to start today", 1),
    ("Special offer for freshers. ₹60000 salary. No experience needed. Pay ₹2000 now", 1),
    ("Exciting WFH opportunity. Earn lakhs monthly. Call immediately. Limited offer expires tonight", 1),
    ("Data entry operator needed urgently. ₹35000/month. Send ₹999 kit fee to confirm", 1),
    ("Online survey job. Earn ₹1000/day. Pay ₹300 activation fee. Hurry limited slots", 1),
    ("Congratulations you won job lottery. Pay ₹1800 to claim your appointment letter", 1),
    ("Part time job from home. Click ads earn money. Pay ₹500 to register. Act now!", 1),
    ("Fresher job offer. ₹45000 CTC. No interview process. Pay ₹1500 joining fee today", 1),
    ("WFH job available. ₹800 daily income guaranteed. Pay ₹999 activation fee urgently", 1),
    ("Selected for call center job. Pay ₹1200 uniform and ID fee immediately to confirm", 1),
    ("Amazing opportunity earn ₹70000 monthly working from home easy tasks no experience", 1),

    # ── LEGITIMATE samples ── label=0
    ("We are pleased to invite you for an interview at Infosys. No fees charged at any stage", 0),
    ("Your application for Software Engineer at TCS has been shortlisted. Apply on careers.tcs.com", 0),
    ("Wipro is hiring freshers for BE/BTech. CTC 3.5 LPA. Online test scheduled. No registration fee", 0),
    ("Amazon India is recruiting for SDE-1 position. Apply at amazon.jobs. Legitimate hiring process", 0),
    ("Cognizant GenC program for 2024 graduates. Package 4 LPA. Register at careers.cognizant.com", 0),
    ("HCL Technologies off campus drive. Role: Graduate Engineer Trainee. Salary 3.36 LPA", 0),
    ("Accenture is hiring for Technology Analyst. CTC 4.5 LPA. Apply through official portal", 0),
    ("Deloitte USI recruitment for analyst role. Aptitude test on 15th March. No charges applicable", 0),
    ("Infosys InfyTQ campus hiring. Apply online at infosys.com/careers. Merit based selection", 0),
    ("Zomato hiring for operations intern. Stipend 15000/month. Apply at zomato.com/careers", 0),
    ("We reviewed your resume for the Data Analyst role. Kindly complete the assessment link sent", 0),
    ("Swiggy is conducting walk-in interviews for delivery operations. Valid ID required. Free process", 0),
    ("BYJU's hiring content developers. Apply at byjus.com/careers. Salary range 4-6 LPA", 0),
    ("Startup hiring React developer. 3-6 months experience. Salary 25-35k. Apply on LinkedIn", 0),
    ("Fresher accountant position at CA firm. Salary 15000. Interview next Monday. Contact HR", 0),
    ("Government job notification: UPSC CSE 2024. No middlemen. Apply only at upsc.gov.in", 0),
    ("Campus placement drive at VIT University. Companies: Wipro, TCS, Capgemini. Register free", 0),
    ("Teaching position at Delhi Public School. Qualification: B.Ed required. No fees. Apply email", 0),
    ("Backend developer job. 1 year experience. Django/Flask. Salary 40k. Apply on Naukri", 0),
    ("MNC hiring freshers for BPO voice process. Salary 18000. Location Pune. Walk-in Monday", 0),
]

def train_model():
    texts  = [item[0] for item in TRAINING_DATA]
    labels = [item[1] for item in TRAINING_DATA]

    # Train/test split
    X_train, X_test, y_train, y_test = train_test_split(
        texts, labels, test_size=0.2, random_state=42, stratify=labels
    )

    # TF-IDF vectorizer
    vectorizer = TfidfVectorizer(
        ngram_range=(1, 2),
        max_features=5000,
        stop_words="english",
        lowercase=True
    )

    # Logistic Regression classifier
    classifier = LogisticRegression(
        C=1.0,
        max_iter=1000,
        random_state=42
    )

    # Fit
    X_train_vec = vectorizer.fit_transform(X_train)
    classifier.fit(X_train_vec, y_train)

    # Evaluate
    X_test_vec = vectorizer.transform(X_test)
    y_pred     = classifier.predict(X_test_vec)

    print("\n📊 Model Evaluation:")
    print(f"   Accuracy: {accuracy_score(y_test, y_pred):.2%}")
    print("\n" + classification_report(y_test, y_pred, target_names=["Legit", "Scam"]))

    # Save model
    save_path = os.path.join(os.path.dirname(__file__), "model.pkl")
    with open(save_path, "wb") as f:
        pickle.dump({"vectorizer": vectorizer, "classifier": classifier}, f)

    print(f"✅ Model saved to {save_path}")
    print("\n💡 Tip: Add more labeled data to TRAINING_DATA for better accuracy.")
    print("   Aim for 500+ samples per class for production use.\n")


if __name__ == "__main__":
    train_model()
