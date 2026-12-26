# 🎓 AI-Based Smart Study Planner

An intelligent, AI-powered study planning application designed to help students organize their academic schedules, manage subjects, and track their learning progress.

The application generates personalized study timetables based on subject difficulty and examination dates. It also integrates a Groq-powered AI chatbot that assists students with academic questions and concept explanations.

## ✨ Features

### 📚 1. Subject Management
- Add and manage academic subjects.
- Set subject difficulty levels: Easy, Medium, and Hard.
- Enter examination dates.
- Store subject information using SQLite.

### 📅 2. Intelligent Study Timetable
- Automatically generates a daily study schedule.
- Calculates priority scores based on subject difficulty and exam urgency.
- Allocates study hours dynamically.
- Suggests suitable study activities such as revision, concept learning, and problem-solving.
- Visualizes subject-wise study-hour allocation.

### 🤖 3. AI Study Assistant
- Integrated with the Groq API.
- Answers academic questions.
- Explains complex concepts in simple language.
- Provides structured explanations and examples.
- Maintains conversation history during the application session.

### 📊 4. Progress Tracker
- Track completed and pending study tasks.
- View overall study completion percentage.
- Visualize progress through interactive charts.
- Save task completion status using SQLite.

### 💾 5. Database Integration
- Uses SQLite for persistent storage.
- Stores subjects and generated study tasks.
- Retains saved progress between application sessions.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | Web application interface |
| Groq API | AI-powered chatbot |
| SQLite | Database management |
| Pandas | Data handling |
| Plotly | Interactive visualizations |
| python-dotenv | Environment variable management |

## 📁 Project Structure

```text
AI_Study_Planner/
│
├── app.py                 # Main Streamlit application
├── scheduler.py           # Intelligent scheduling algorithm
├── ai_engine.py           # Groq AI integration
├── database.py            # SQLite database operations
├── requirements.txt       # Project dependencies
├── .env                   # API key (not uploaded)
├── .gitignore             # Files excluded from Git
│
└── data/
    └── study_planner.db   # SQLite database (generated locally)
```

## ⚙️ Installation and Setup

### Prerequisites
- Python 3.10 or later
- Git
- A Groq API key

### Step 1: Clone the repository

```bash
git clone https://github.com/YOUR-USERNAME/AI-Based-Smart-Study-Planner.git
```

### Step 2: Navigate to the project directory

```bash
cd AI-Based-Smart-Study-Planner
```

### Step 3: Create a virtual environment

```bash
python -m venv venv
```

Activate the environment:

**Windows PowerShell:**

```powershell
.\venv\Scripts\Activate.ps1
```

**Mac/Linux:**

```bash
source venv/bin/activate
```

### Step 4: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 5: Configure the Groq API key

Create a `.env` file in the project root directory.

Add your API key:

```env
GROQ_API_KEY=your_groq_api_key_here
```

Get your API key from: https://console.groq.com/keys

**Important:** Never upload your `.env` file or share your API key publicly.

### Step 6: Run the application

```bash
python -m streamlit run app.py
```

The application will open in your browser, usually at:

```text
http://localhost:8501
```

## 🧠 How the Intelligent Scheduler Works

The scheduling algorithm considers:

- Subject difficulty.
- Number of days remaining until the examination.
- Available daily study hours.

A priority score is calculated using:

```text
Priority Score = Difficulty Weight × Urgency Factor
```

Difficulty weights:

- Easy = 1
- Medium = 2
- Hard = 3

The urgency factor increases as the examination date approaches. Study hours are then allocated dynamically according to subject priority and previous allocations.

## 🚀 Future Enhancements

- AI-generated personalized study recommendations.
- Subject-specific AI quiz generation.
- Daily and weekly study-hour analytics.
- Adaptive timetable generation based on student performance.
- Improved dashboard with advanced visualizations.
- User authentication and individual student profiles.
- Calendar integration and study reminders.

## 🎯 Project Objective

The main objective of this project is to develop an intelligent academic planning system that helps students manage their study schedules efficiently, prioritize subjects, monitor academic progress, and receive AI-powered learning assistance.

## 👩‍💻 Developed By

**Nithyasri BK**

Department of Electronics and Communication Engineering (ECE)  
Sathyabama Institute of Science and Technology

---
