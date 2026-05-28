# ============================================================
#  ml/scam_detector.py — AI Scam Detection Engine
#
#  Architecture:
#    1. Rule-based NLP (always runs)       — fast, explainable
#    2. TF-IDF + Logistic Regression       — trained ML model
#    3. Tone / sentiment analysis          — language patterns
#
#  The final score is a weighted combination of all three.
# ============================================================

import re
import os
import pickle
import numpy as np
from datetime import datetime


class ScamDetector:
    """
    Main scam detection class.
    Call .analyze(text) to get a full result dict.
    """

    def __init__(self):
        self.model_path  = os.path.join(os.path.dirname(__file__), "model.pkl")
        self.vectorizer  = None
        self.classifier  = None
        self._load_model()

    # ─────────────────────────────────────────────────────────
    #  Model loading
    # ─────────────────────────────────────────────────────────
    def _load_model(self):
        """Load saved TF-IDF + classifier model if available."""
        if os.path.exists(self.model_path):
            try:
                with open(self.model_path, "rb") as f:
                    bundle = pickle.load(f)
                    self.vectorizer = bundle.get("vectorizer")
                    self.classifier = bundle.get("classifier")
                    print("✅ ML model loaded successfully")
            except Exception as e:
                print(f"⚠️  Could not load ML model: {e}. Using rule-based only.")
        else:
            print("ℹ️  No trained model found. Run ml/train.py to train one.")
            print("    Using rule-based detection until then.")

    # ─────────────────────────────────────────────────────────
    #  Main analysis method
    # ─────────────────────────────────────────────────────────
    def analyze(self, text: str) -> dict:
        """
        Full scam analysis pipeline.

        Returns:
            {
                score    : int  (0–100, scam probability %)
                level    : str  ("LOW" | "MEDIUM" | "HIGH")
                reasons  : list of {icon, text}
                tone     : dict of tone scores
                safe_jobs: list of safe job platform links
            }
        """
        text_clean = text.strip()

        # ── Stage 1: Rule-based NLP ──
        rule_score, reasons = self._rule_based(text_clean)

        # ── Stage 2: ML model (if available) ──
        ml_score = self._ml_score(text_clean)

        # ── Stage 3: Tone analysis ──
        tone = self._tone_analysis(text_clean)

        # ── Weighted final score ──
        if ml_score is not None:
            final_score = int(rule_score * 0.5 + ml_score * 0.5)
        else:
            final_score = int(rule_score)

        final_score = max(3, min(97, final_score))

        # ── Risk level ──
        if final_score >= 65:
            level = "HIGH"
        elif final_score >= 35:
            level = "MEDIUM"
        else:
            level = "LOW"

        # ── Safe job suggestions ──
        safe_jobs = self._safe_jobs(text_clean, level)

        return {
            "score":     final_score,
            "level":     level,
            "reasons":   reasons,
            "tone":      tone,
            "safe_jobs": safe_jobs
        }

    # ─────────────────────────────────────────────────────────
    #  Stage 1 — Rule-based NLP
    # ─────────────────────────────────────────────────────────
    def _rule_based(self, text: str):
        t       = text.lower()
        score   = 15
        reasons = []

        rules = [
            # (regex pattern, score_add, icon, reason_text)
            (
                r"urgent|urgently|hurry|immediately|within \d+ hour|tonight|today only|"
                r"limited seat|only \d+ left|act now|don.t miss|expire",
                20, "⚡",
                "Uses urgency and time pressure to force quick decisions"
            ),
            (
                r"\bpay\b|registration fee|security deposit|processing fee|"
                r"documentation fee|training fee|kit fee|upi|gpay|paytm|"
                r"send money|transfer.*amount|advance payment",
                32, "💸",
                "Requests upfront payment — legitimate employers NEVER charge candidates"
            ),
            (
                r"₹\s*[4-9]\d{4}|₹\s*[1-9]\d{5}|\b[4-9]\d,\d{3}\s*/?\s*month|"
                r"earn.*\blakh\b|guaranteed.*salary|daily.*earning",
                14, "💰",
                "Salary promise is unrealistically high for the role and experience level"
            ),
            (
                r"congratulations|selected.*position|you have been chosen|"
                r"dear candidate|we are happy to inform",
                10, "🍬",
                "Over-flattering language — a classic social engineering opener"
            ),
            (
                r"whatsapp.*\d{10}|\d{10}.*whatsapp|telegram|call us now|"
                r"contact.*immediately|reply.*asap",
                10, "📱",
                "Directs to informal channels instead of an official recruitment portal"
            ),
            (
                r"no experience required|freshers welcome|anyone can apply|"
                r"easy money|part.?time.*home|work from home.*\d{4,}",
                8, "🎣",
                "Targets vulnerable freshers with 'no experience' bait"
            ),
            (
                r"guaranteed job|100% placement|sure shot|no interview|"
                r"direct joining",
                12, "⚠️",
                "Promises guaranteed placement — real companies never guarantee jobs"
            ),
            (
                r"data entry|form filling|copy paste|simple task|"
                r"online survey|click ads",
                10, "🖱️",
                "Vague role description typical of fake work-from-home schemes"
            ),
        ]

        for pattern, add, icon, reason_text in rules:
            if re.search(pattern, t, re.IGNORECASE):
                score += add
                reasons.append({"icon": icon, "text": reason_text})

        # ── Legitimacy signals (reduce score) ──
        legit_patterns = [
            r"no fee|no charges|does not charge|free of cost|never pay",
            r"careers\.[a-z]+|hr@|recruitment@|\.com/careers|apply online",
            r"\b(infosys|tcs|wipro|accenture|deloitte|hcl|cognizant|"
            r"amazon|google|microsoft|flipkart|zomato|swiggy)\b",
        ]
        for pat in legit_patterns:
            if re.search(pat, t, re.IGNORECASE):
                score = max(5, score - 18)

        if not reasons:
            reasons.append({
                "icon": "✅",
                "text": "No major red flags detected in this message"
            })

        return min(95, score), reasons

    # ─────────────────────────────────────────────────────────
    #  Stage 2 — ML model score
    # ─────────────────────────────────────────────────────────
    def _ml_score(self, text: str):
        """Return ML probability (0–100) or None if model not loaded."""
        if self.vectorizer is None or self.classifier is None:
            return None
        try:
            vec   = self.vectorizer.transform([text])
            proba = self.classifier.predict_proba(vec)[0]
            # class 1 = scam
            return int(proba[1] * 100)
        except Exception:
            return None

    # ─────────────────────────────────────────────────────────
    #  Stage 3 — Tone analysis
    # ─────────────────────────────────────────────────────────
    def _tone_analysis(self, text: str) -> dict:
        t = text.lower()

        def score_pattern(patterns, base=10, per_match=15, cap=95):
            hits = sum(1 for p in patterns if re.search(p, t, re.IGNORECASE))
            return min(cap, base + hits * per_match)

        urgency_pats = [
            r"urgent|hurry|immediately|expire|last chance|limited",
            r"within.*hour|today only|tonight",
            r"act now|don.t miss|apply fast"
        ]
        manipulation_pats = [
            r"congratulations|selected|special offer",
            r"only for you|exclusive|you deserve",
            r"dream job|life changing|amazing opportunity"
        ]
        sweetness_pats = [
            r"dear (candidate|friend|sir|ma.am)",
            r"wonderful|fantastic|amazing|great news",
            r"best company|best salary|best opportunity"
        ]
        promises_pats = [
            r"guaranteed|100%|assured|promise",
            r"no interview|direct joining|instant",
            r"high (salary|income|earning|pay)"
        ]

        return {
            "urgency":      score_pattern(urgency_pats),
            "manipulation": score_pattern(manipulation_pats),
            "sweetness":    score_pattern(sweetness_pats),
            "promises":     score_pattern(promises_pats)
        }

    # ─────────────────────────────────────────────────────────
    #  Safe job suggestions
    # ─────────────────────────────────────────────────────────
    def _safe_jobs(self, text: str, level: str) -> list:
        if level == "LOW":
            return []

        # Extract a job keyword from text to build deep links
        job_keywords = re.findall(
            r"\b(software|developer|engineer|analyst|designer|manager|"
            r"intern|data|marketing|sales|support|teacher|accountant)\b",
            text, re.IGNORECASE
        )
        keyword = job_keywords[0] if job_keywords else "jobs"

        return [
            {
                "platform": "LinkedIn",
                "url":      f"https://www.linkedin.com/jobs/search/?keywords={keyword}",
                "emoji":    "🔵"
            },
            {
                "platform": "Naukri",
                "url":      f"https://www.naukri.com/{keyword}-jobs",
                "emoji":    "🟠"
            },
            {
                "platform": "Internshala",
                "url":      f"https://internshala.com/internships/{keyword}-internship",
                "emoji":    "🟢"
            }
        ]
