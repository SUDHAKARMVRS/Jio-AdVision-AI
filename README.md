# 🏏 AdVision AI – Cricket Ad Intelligence System

AdVision AI is a full-stack AI-powered analytics platform that detects, analyzes, and visualizes brand advertisements during cricket broadcasts. It combines computer vision, data engineering, cloud storage, and AI to deliver real-time insights on ad placements and effectiveness.

---

## 🚀 Features

### 🎯 AI Detection

* YOLOv8-based custom model for **brand/logo detection**
* Frame-by-frame analysis of match videos
* Bounding box detection with confidence scores

### 📍 Smart Placement Classification

* Automatically classifies ad placement:

  * Scoreboard
  * Ground banner
  * Boundary wall
  * Player jersey
  * Field ads

### ☁️ Cloud Integration (AWS S3)

* Stores:

  * Processed video clips
  * Detection frames
* Generates **secure presigned URLs** for playback

### 🗄️ Database (PostgreSQL)

* Structured storage for:

  * Brand detections
  * Match metadata
  * Aggregated analytics
* Supports advanced SQL queries

### 📊 Interactive Dashboard (Streamlit)

* KPI metrics (ads, brands, duration)
* Brand leaderboard
* Placement distribution
* Timeline analysis
* Heatmaps & histograms

### 🎬 Smart Replay System

* Filter ads by brand
* Watch detected video clips
* View placement + confidence
* Auto-fetch videos from S3

### 🤖 AI Chat (RAG / SQL-based)

* Ask questions like:

  * “Top brands by ad time?”
  * “Which brand appeared during powerplay?”
* Converts natural language → SQL → results

---

## 🧠 Tech Stack

| Layer         | Technology                |
| ------------- | ------------------------- |
| AI / CV       | YOLOv8 (Ultralytics)      |
| Backend       | Python                    |
| Database      | PostgreSQL                |
| Cloud         | AWS S3                    |
| Visualization | Streamlit + Plotly        |
| AI Chat       | LangChain / Groq / OpenAI |

---

## 📁 Project Structure

```
Jio_Advision/
│
├── app.py                  # Streamlit dashboard
├── detection_placement.py  # YOLO + placement logic
├── rag_sql.py              # AI query system
├── config.py               # DB & AWS credentials
│
├── data/
│   ├── detections.csv
│   ├── brand_durations.csv
│
├── models/
│   └── best.pt             # Trained YOLO model
│
├── outputs/
│   ├── frames/
│   └── clips/
│
└── README.md
```

---

## ⚙️ Installation

### 1️⃣ Clone Repo

```bash
git clone https://github.com/your-username/advision-ai.git
cd advision-ai
```

### 2️⃣ Create Virtual Environment

```bash
python -m venv .venv
.venv\Scripts\activate   # Windows
```

### 3️⃣ Install Dependencies

```bash
pip install -r requirements.txt
```

---

## 🔑 Configuration

Create `config.py`:

```python
DB_CONFIG = {
    "host": "localhost",
    "database": "advision_db",
    "user": "postgres",
    "password": "your_password",
    "port": "5432"
}

AWS_ACCESS_KEY = "your_key"
AWS_SECRET_KEY = "your_secret"
AWS_REGION = "ap-south-1"
S3_BUCKET = "your-bucket-name"
```

---

## ▶️ Run the App

```bash
streamlit run app.py
```

---

## 📊 Sample Insights

* 🏆 Top brands by ad duration
* 📍 Most effective ad placements
* ⏱ Ads during match phases (powerplay, death overs)
* 🎯 High-confidence brand detections
* 🎬 Replay ads with video clips

---

## ⚠️ Common Issues & Fixes

### ❌ Table not found

```sql
relation "brand_detections" does not exist
```

👉 Run DB initialization script or create tables manually

---

### ❌ S3 Video Not Playing

```xml
NoSuchKey
```

👉 Ensure:

* Correct S3 key stored in DB
* File exists in bucket
* Use presigned URL

---

### ❌ API Key Errors (Groq/OpenAI)

👉 Set environment variable:

```bash
set GROQ_API_KEY=your_key
```

---

## 🔮 Future Improvements

* 🎯 Real match event detection (wickets, sixes, fours)
* 🎬 Auto video clipping with FFmpeg
* 🧠 Ad effectiveness scoring model
* 📡 Live streaming support
* 📊 Multi-match comparison dashboard

---

## 👨‍💻 Author

**SuG (AdVision AI Developer)**
AI + Data + Cloud Enthusiast 🚀

---

## ⭐ Support

If you like this project:

* ⭐ Star the repo
* 🍴 Fork it
* 🧠 Build on top of it

---

## 📜 License

MIT License
