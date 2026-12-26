# 🎓 AI Internship Matcher

**Live app:** [👉 Click here to open the app](https://app-template-kit---44130325-2esy2koqhcybhpcz47rxev.streamlit.app/)

### AI-Assisted Python Development Project

**Developer:** Nithyasri BK  
**Department:** Electronics and Communication Engineering (ECE)  
**Institution:** Sathyabama Institute of Science and Technology

**Project Type:** AI Coding  
**Framework:** Streamlit  
**Language:** Python  
**AI Integration:** Groq API

---

## 1. Project Overview

AI Internship Matcher is a Python-based application developed using AI-assisted coding.

The application helps students discover internship opportunities based on the information they provide about their skills, interests and preferences.

It uses Generative AI through the Groq API to analyse a student's profile and extract relevant details. The application then uses the internship dataset to identify opportunities that may match the student's profile and preferences.

The results are presented through an interactive Streamlit interface using structured internship information stored in a CSV file.

## 2. Project Objectives

- Simplify the process of finding relevant internship opportunities.
- Analyse student profiles using Generative AI.
- Identify skills, interests and internship preferences from user input.
- Match student profiles with available internship records.
- Help students explore opportunities across different roles and locations.
- Present internship information in a clear, structured format.

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Application development |
| Streamlit | Interactive web interface |
| Pandas | CSV reading and data processing |
| Groq API | AI-assisted profile analysis |
| CSV | Internship dataset storage |
| python-dotenv | Loading API credentials from environment variables |
| Generative AI | Coding assistance, debugging and profile extraction |

## 4. Key Features

- Enter a student's profile in natural language.
- Analyse profile information using the Groq API.
- Extract relevant skills and areas of interest.
- Identify preferred locations and work modes when provided.
- Compare profile information with internship requirements.
- Display internship opportunities from the CSV dataset.
- Present details such as company, role, required skills, work mode, city, stipend and deadline.
- Use a structured dataset that can be updated with additional internship records.

## 5. Internship Information Used

The application reads internship information from `internships.csv`.

| Column | Description |
|---|---|
| internship_id | Unique internship identifier |
| company | Company name |
| role | Internship role or job title |
| skills_required | Required skills separated by semicolons |
| mode | Work mode: Remote, Onsite or Hybrid |
| city | Internship location |
| stipend | Monthly stipend in Indian Rupees (INR) |
| deadline | Last date to apply |

## 6. Project Structure

```text
Internship-Matcher/
├── README.md
├── app.py
├── internships.csv
├── requirements.txt
└── .env
```

**Note:** Keep `.env` private. Do not upload API keys or other secrets to GitHub. Add `.env` to `.gitignore`.

## 7. Internship Dataset

The project uses a synthetic internship dataset containing **120 sample internship records**.

The dataset includes opportunities across different areas, such as:

- VLSI Design
- Embedded Systems
- Electronics Design
- MATLAB Research
- Software Development
- Data Analytics
- Artificial Intelligence and Machine Learning
- Robotics and IoT
- Cybersecurity
- Cloud Engineering
- UI/UX Design
- Digital Marketing

### Dataset Summary

- Total internship records: 120
- Total columns: 8
- Dataset format: CSV
- Stipend: Monthly amount in INR
- Work modes: Remote, Onsite and Hybrid

**Note:** The company names and internship listings in this sample dataset are synthetic. They are intended for application development and testing, not as verified or currently available job vacancies.

## 8. AI Coding Workflow

1. Identified the requirements for an AI-based internship matching application.
2. Prepared a structured internship dataset in CSV format.
3. Designed the application workflow using Python and Streamlit.
4. Integrated the Groq API for AI-assisted student profile analysis.
5. Developed profile extraction for skills, interests and preferences.
6. Connected the application to the internship dataset using Pandas.
7. Developed the interface to present relevant internship information.
8. Tested the application with sample student profile inputs.
9. Debugged API, data-processing and application errors.
10. Documented the project structure and execution process.

## 9. Installation and Execution

### Step 1: Clone or download the project

Open the project folder in your code editor or terminal.

### Step 2: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 3: Configure the Groq API key

Create a `.env` file in the project folder and add:

```env
GROQ_API_KEY=your_groq_api_key_here
```

Replace the placeholder with your own Groq API key. Do not share or commit this file.

### Step 4: Check the project files

Make sure `app.py`, `internships.csv` and `requirements.txt` are in the project folder.

### Step 5: Run the application

```bash
streamlit run app.py
```

The application will open in your browser using the local Streamlit address shown in the terminal.

## 10. Application Output

The application is designed to:

- Accept a student's profile description.
- Extract relevant profile information using AI.
- Use the internship dataset to identify matching opportunities.
- Display internship details in a structured interface.

The internship records include the company, role, required skills, work mode, city, stipend and application deadline.

## 11. Testing and Validation

The project dataset contains 120 synthetic internship records for testing the application's data-loading and matching workflow.

Suggested validation checks:

- Confirm that `internships.csv` loads successfully.
- Verify that all required columns are present.
- Test profile inputs containing different skills and interests.
- Check that extracted profile information is handled correctly.
- Verify that displayed internship details correspond to the CSV records.
- Test missing or incomplete profile information.
- Check the application behaviour when the API key is missing or the API request fails.

Record the results of tests actually performed before publishing this README. Do not describe an untested feature as successfully validated.

## 12. Future Enhancements

- Add more internship records from verified sources.
- Improve matching accuracy using weighted skill relevance.
- Add filters for stipend, location, work mode and application deadline.
- Provide a match score with an explanation of why each internship is relevant.
- Add student profile saving and history.
- Include internship bookmarking functionality.
- Add resume upload and skill extraction.
- Provide notifications for approaching application deadlines.
- Add administrator functionality to update the internship dataset.
- Deploy the application online for wider access.

## 13. Learning Outcomes

Through this project, I developed practical knowledge of:

- AI-assisted Python application development.
- Streamlit web application development.
- Integrating an AI API with a Python application.
- Prompt design and structured AI responses.
- Pandas and CSV data processing.
- Matching user profile information with structured datasets.
- Environment variables and API key management.
- Debugging, testing and error handling.
- Git and GitHub version control.

## 14. Conclusion

AI Internship Matcher demonstrates how Generative AI and Python can be combined to make internship discovery more organised and accessible.

By integrating Streamlit, Pandas, a structured internship dataset and the Groq API, the project provides a foundation for analysing student profiles and identifying internship opportunities that align with their skills and preferences.

---

**Developed by Nithyasri BK**  
**Department of Electronics and Communication Engineering**  
**Sathyabama Institute of Science and Technology**
