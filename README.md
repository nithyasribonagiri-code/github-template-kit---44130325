# AI Internship Opportunity Matcher (T.I.M.E. Generative AI | AI-47)

**Live app:** `<paste your Streamlit Community Cloud link here>`

## 1. Problem and dataset source
Students find it hard to know which internships fit their skills. This app takes a student's free-text profile
and an internship CSV, then recommends the top 5 open internships with a match score, a reason and a cover note.

- Dataset: `data/internships.csv`, **100 synthetic rows** (fictional companies, no personal data) created with
  `data/generate_sample_data.py`. Columns: `internship_id, company, role, skills_required, mode, city, stipend, deadline`.
- The sample contains open, expired and "deadline today" internships so the filters can be tested.

## 2. AI workflow and prompts
| Step | Done by | Detail |
| --- | --- | --- |
| 1. Upload + validate CSV, preview | pandas / Streamlit | Clear errors for empty, wrong-column or header-only files |
| 2. Remove expired, apply city and mode filters | **pandas** | Deadline **today is kept**; runs before any AI call |
| 3. Extract student profile as JSON | Groq | `prompts/extract_profile.txt` |
| 4. Shortlist 15 most relevant rows | pandas / Python | Keyword overlap; keeps prompts small (fixes the 413 token error) |
| 5. Rank top 5 with score + reason | Groq | `prompts/rank_internships.txt`; every `internship_id` re-checked against the CSV |
| 6. Draft cover note for top match | Groq | `prompts/cover_note.txt`; checked for unlisted skills |

All counts, totals, filters and the deadline countdown are computed with pandas / Python, never by the LLM.
Only the needed columns of at most 15 rows are sent to Groq, never the whole CSV.

## 3. Model name
`openai/gpt-oss-120b` via the Groq API.

## 4. Test results (pass / fail)
Offline logic tests: `python tests/test_logic.py` (no API key needed).
End-to-end tests with the live app: see [`test-log.md`](test-log.md).

**Summary:** `<X>/<Y> passed` *(fill in after running test-log.md)*

## 5. Improvement and re-test
*Fill in honestly after testing.* Describe the ONE prompt change you made, the prompt file and version, the test
input(s) re-run, the result before and after, and whether it helped.

## 6. Responsible AI checks
- Recommendations are ranked only on skills, interests and the city / mode the student *wants*. The profile prompt
  ignores gender, college name and place of origin, and those fields are never sent to the ranking prompt.
- Cover notes receive only the extracted skills / interests. The prompt forbids claiming missing skills, and the app
  warns if the note mentions a required skill the student did not list.
- Expired internships are removed in pandas before the AI step, and every recommended ID is re-validated against the CSV.
- Low-fit profiles get low scores and a "no strong matches" message instead of invented matches.
- Only synthetic data is used; no real personal or confidential data is uploaded. No API key is stored in the repo.

## Run locally
```
pip install -r requirements.txt
copy .env.example .env      # then put your real key in .env
python -m streamlit run app.py
```

## Deploy
Streamlit Community Cloud -> main file `app.py` -> Advanced settings -> Secrets:
```
GROQ_API_KEY = "your_key"
```
