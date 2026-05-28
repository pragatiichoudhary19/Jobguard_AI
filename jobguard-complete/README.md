#  Jobguard AI
                             "Jobguard AI"
A web-based intelligent platform designed to help students and job seekers identify fraudulent job postings before they fall victim to scams. The system accepts a job description as input, analyzes it using an AI-powered text analysis model, and returns a **Scam Confidence Score (%)** along with detailed reasons and a language tone analysis.

With the rise of fake job and internship offers circulated via WhatsApp, Telegram, and email — promising unrealistic salaries, demanding registration fees, and using urgency pressure — this system provides an accessible, automated way to verify job authenticity. It also suggests safe, verified platforms like LinkedIn and Naukri as alternatives.


## 🛠️ Technology Stack and Tools Used

### Frontend
| Technology | Purpose                                 |
|------------|--------- -------------------------------|
| HTML5      | Structure and markup of web pages       |
| CSS3       | Styling and responsive layout design    |
| JavaScript | Client-side interactivity and API calls |

### Backend
| Technology    | Purpose                                 |
|------------   |-----------------------------------------|
| Python 3.x    | Core programming language               |
| Flask         | Lightweight web framework for REST APIs |
| Flask-PyMongo | MongoDB integration with Flask          |
| Flask-Bcrypt  | Password hashing and encryption         |
| Flask-Login   | User session management                 |

### Database
| Technology |                            Purpose                          |
|------------|----------------------------------------------------------   |
| MongoDB    | NoSQL database for storing users, scan history, and reports |
| PyMongo    | Python driver for MongoDB                                   |

### AI / NLP
| Technology               |               Purpose                          |
|--------------------------|------------------------------------------------|
| NLTK / spaCy             | Natural Language Processing and text analysis  |
| Scikit-learn             | Machine learning model for scam classification |
| TF-IDF Vectorizer        | Text feature extraction                        |
| Keyword Pattern Matching | Rule-based detection of scam indicators        |

### Tools & Environment
| Tool            |                   Purpose                     |
|-----------------| ----------------------------------------------|
| VS Code         | Code editor and development environment       |
| Postman         | API testing and debugging                     |
| Git & GitHub    | Version control and repository management     |
| MongoDB Compass | GUI for managing MongoDB collections          |
| pip             | Python package management                     |



## Features and Functionalities Implemented

### 👤 User Module
- **User Registration & Login** — Secure signup and login with encrypted password storage using Bcrypt.
- **Job Scam Detection** — Users paste any job description and receive instant AI-powered analysis.
- **Scam Confidence Score** — A percentage-based risk score (e.g., 82% — High Risk 🚨) is generated for each scan.
- **AI-Based Explanation** — Clear breakdown of why the job post was flagged, including specific detected phrases.
- **Language Tone Analysis** — Detects emotional manipulation, urgency pressure, and overly positive language.
- **Scam Reporting System** — Users can report suspicious job postings to contribute to the scam database.
- **Scan History Tracking** — Users can review all their previous scans and results from their profile dashboard.
- **Safe Platform Suggestions** — System recommends verified job portals (LinkedIn, Naukri) when a scam is detected.

### Admin Module
- **View Reported Scams** — Admin can access and review all scam reports submitted by users.
- **Monitor System Usage** — Dashboard with active user stats, total scans, and reported scam count.
- **Manage Scam Data** — Admin can add, update, or remove entries from the scam detection database.

### Security & Non-Functional Features
- Password encryption using Bcrypt hashing
- Secure user session management
- Response time under 3 seconds per scan
- Scalable architecture to handle growing user base

## 🤖 How the AI Works

User pastes job text
        ↓
┌─────────────────────────────────┐
│  Stage 1: Rule-based NLP        │  Pattern matching for red flags
│  - Payment requests             │  (urgency, fees, fake salary...)
│  - Urgency patterns             │
│  - Unrealistic salary           │
└─────────────────────────────────┘
        ↓
┌─────────────────────────────────┐
│  Stage 2: ML Model              │  TF-IDF + Logistic Regression
│  - TF-IDF vectorization         │  trained on labeled scam data
│  - Logistic Regression          │
└─────────────────────────────────┘
        ↓
┌─────────────────────────────────┐
│  Stage 3: Tone Analysis         │  Scores urgency, manipulation,
│  - Urgency score                │  sweetness, false promises
│  - Manipulation score           │
└─────────────────────────────────┘
        ↓
   Weighted final score (0-100%)
   Risk Level: LOW / MEDIUM / HIGH




## ⚙️ Installation / Execution Steps to Run the Project

### Prerequisites
Make sure the following are installed on your system:
- Python 3.8 or above
- MongoDB (running locally or via MongoDB Atlas)
- pip (Python package manager)
- Git

---

### Step 1 — Clone the Repository

git clone https://github.com/pragati-choudhary/ai-job-scam-detection.git
cd ai-job-scam-detection

---

### Step 2 — Create and Activate a Virtual Environment


# Create virtual environment
python -m venv venv

# Activate on Windows
venv\Scripts\activate

# Activate on macOS/Linux
source venv/bin/activate


### Step 3 — Install Required Dependencies

pip install -r requirements.txt

The `requirements.txt` includes:

flask
flask-pymongo
flask-bcrypt
flask-login
pymongo
nltk
scikit-learn
spacy
python-dotenv


### Step 4 — Configure Environment Variables

Create a `.env` file in the root project directory:

```env
SECRET_KEY=your_secret_key_here
MONGO_URI=mongodb://localhost:27017/scamdetectiondb
```

> If using MongoDB Atlas, replace `MONGO_URI` with your Atlas connection string.

---

### Step 5 — Download NLP Models
python -c "import nltk; nltk.download('stopwords'); nltk.download('punkt')"
python -m spacy download en_core_web_sm

### Step 6 — Start MongoDB (if running locally)
# Windows
net start MongoDB

# macOS/Linux
sudo systemctl start mongod

### Step 7 — Run the Flask Application

python app.py

The application will start on:

http://127.0.0.1:5000/

### Step 8 — Access the Application

Open your browser and navigate to:
http://localhost:5000

- Register a new account or log in
- Paste any job description into the detection form
- Click **Analyze** to receive your Scam Confidence Score and detailed results


## 📁 Project Folder Structure
jobguard-complete/
│
├── frontend/                   ← HTML/CSS/JS website
│   ├── index.html              ← Login page (START HERE)
│   ├── pages/
│   │   ├── home.html
│   │   ├── analyzer.html       ← Core scam detection tool
│   │   ├── dashboard.html      ← Admin dashboard
│   │   └── about.html
│   ├── css/
│   │   ├── base.css            ← Shared styles
│   │   ├── login.css
│   │   ├── home.css
│   │   ├── analyzer.css
│   │   ├── dashboard.css
│   │   └── about.css
│   └── js/
│       ├── login.js            ← Auth (calls Flask API)
│       ├── analyzer.js         ← Scam detection (calls Flask API)
│       └── dashboard.js        ← Chart animations
│
└── backend/                    ← Python Flask REST API
    ├── app.py                  ← Flask entry point
    ├── config.py               ← Configuration
    ├── extensions.py           ← Flask extensions (PyMongo)
    ├── requirements.txt        ← Python dependencies
    ├── .env.example            ← Environment variable template
    ├── routes/
    │   ├── auth_routes.py      ← POST /api/auth/login, /register
    │   ├── analyze_routes.py   ← POST /api/analyze
    │   ├── report_routes.py    ← POST /api/report
    │   └── dashboard_routes.py ← GET /api/dashboard/stats
    ├── models/
    │   └── user_model.py       ← MongoDB user operations
    ├── ml/
    │   ├── scam_detector.py    ← AI detection engine
    │   └── train.py            ← Train the ML model
    └── utils/
        └── validators.py       ← Input validation helpers