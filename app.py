"""
AI Internship Opportunity Matcher (T.I.M.E. Generative AI | AI-47)
Streamlit + Pandas + Groq API

Flow
1. Upload CSV -> validate -> preview (st.dataframe)
2. pandas removes expired internships (deadline today is kept), then applies city / mode filters
3. Groq extracts the student profile from free text (JSON)
4. pandas/Python shortlists the 15 most relevant internships locally (keeps prompts small)
5. Groq ranks the top 5 with match score + reason; every ID is re-checked against the CSV
6. Groq drafts a cover note for the top match; it is checked for unlisted skills

All counts, filters and the deadline countdown are computed with pandas / Python, never by the LLM.
Prompts live in the prompts/ folder.

Run:  python -m streamlit run app.py
"""

import json
import os
import re
from pathlib import Path

import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

MODEL_NAME = "openai/gpt-oss-120b"
REQUIRED_COLUMNS = [
    "internship_id", "company", "role", "skills_required",
    "mode", "city", "stipend", "deadline",
]
VALID_MODES = {"remote": "Remote", "onsite": "Onsite", "hybrid": "Hybrid"}
SHORTLIST_LIMIT = 15      # max rows ever sent to Groq for ranking
TOP_N = 5
LOW_MATCH_SCORE = 40      # below this we tell the student there is no strong match
PROMPT_DIR = Path(__file__).parent / "prompts"
STOPWORDS = {
    "a", "an", "and", "the", "in", "of", "for", "to", "with", "i", "am", "is", "are",
    "student", "interested", "field", "intern", "internship", "trainee", "engineer",
    "engineering", "role", "work", "looking", "want", "my", "on", "at", "as",
}


# ---------------------------------------------------------------------------
# Configuration: key from .env or st.secrets (never hardcoded)
# ---------------------------------------------------------------------------
def get_api_key():
    key = os.getenv("GROQ_API_KEY")
    if key:
        return key
    try:
        return st.secrets.get("GROQ_API_KEY")
    except Exception:
        return None


API_KEY = get_api_key()
client = Groq(api_key=API_KEY) if API_KEY else None


def today_ist():
    """Today's date in India (so a UTC server on Streamlit Cloud still gets the right day)."""
    return pd.Timestamp.now(tz="Asia/Kolkata").tz_localize(None).normalize()


# ---------------------------------------------------------------------------
# Prompts + Groq helpers
# ---------------------------------------------------------------------------
def load_prompt(name):
    """Read prompts/<name>.txt -> (system_prompt, user_template)."""
    text = (PROMPT_DIR / f"{name}.txt").read_text(encoding="utf-8")
    system_part, user_part = text.split("### USER", 1)
    return system_part.replace("### SYSTEM", "").strip(), user_part.strip()


def fill(template, **values):
    for key, value in values.items():
        template = template.replace("{{" + key + "}}", str(value))
    return template


def call_groq(system_prompt, user_prompt, max_tokens=2000, temperature=0.2):
    if client is None:
        raise RuntimeError("GROQ_API_KEY not found")
    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=temperature,
        max_tokens=max_tokens,
    )
    return (response.choices[0].message.content or "").strip()


def extract_json(text):
    """First JSON object in a model reply (tolerates ```json fences and stray text)."""
    text = re.sub(r"```(?:json)?", "", text).strip()
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end <= start:
        raise ValueError("The AI reply did not contain valid JSON.")
    return json.loads(text[start:end + 1])


def friendly_error(exc, action):
    """Turn an API / parsing exception into a clear UI message."""
    msg = str(exc).lower()
    if "api_key" in msg or "api key" in msg or "401" in msg or "authentication" in msg:
        why = "the Groq API key is missing or invalid. Check your .env file or Streamlit secrets."
    elif "413" in msg or "too large" in msg:
        why = "the request was too large for the model."
    elif "429" in msg or "rate limit" in msg:
        why = "the Groq rate limit was reached. Wait a minute and try again."
    elif "404" in msg or "model_not_found" in msg or "does not exist" in msg:
        why = f"the model '{MODEL_NAME}' is not available for this key."
    elif "connection" in msg or "timeout" in msg or "timed out" in msg:
        why = "the network connection to Groq failed. Check your internet and retry."
    elif "json" in msg or "valid internship" in msg:
        why = "the AI returned an answer in an unexpected format. Please try again."
    else:
        why = f"an unexpected error occurred ({str(exc)[:150]})."
    return f"Could not {action}: {why}"


# ---------------------------------------------------------------------------
# Data loading + deadline filtering (pandas)
# ---------------------------------------------------------------------------
def load_internships(uploaded_file):
    """Returns (df, error_message, notes)."""
    try:
        df = pd.read_csv(uploaded_file)
    except pd.errors.EmptyDataError:
        return None, "The uploaded file is empty. Upload a CSV with a header row and data rows.", []
    except Exception as exc:
        return None, f"This file could not be read as a CSV ({exc}).", []

    df.columns = [str(c).strip().lower() for c in df.columns]
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        return None, (
            f"Wrong CSV format. Missing column(s): {', '.join(missing)}. "
            f"Expected columns: {', '.join(REQUIRED_COLUMNS)}."
        ), []
    if df.empty:
        return None, "The CSV has the right columns but contains no rows.", []

    df = df[REQUIRED_COLUMNS].copy()
    for col in ["internship_id", "company", "role", "skills_required", "mode", "city"]:
        df[col] = df[col].fillna("").astype(str).str.strip()
    df["stipend"] = pd.to_numeric(df["stipend"], errors="coerce").fillna(0).astype(int)

    notes = []
    dupes = int(df["internship_id"].duplicated().sum())
    if dupes:
        df = df.drop_duplicates("internship_id", keep="first")
        notes.append(f"Removed {dupes} row(s) with a duplicate internship_id.")
    return df.reset_index(drop=True), None, notes


def remove_expired(df):
    """Keep deadline >= today (deadline today stays). Returns (active, expired_count, invalid_count)."""
    df = df.copy()
    df["deadline"] = pd.to_datetime(df["deadline"], errors="coerce")
    invalid = int(df["deadline"].isna().sum())
    valid = df[df["deadline"].notna()]
    active = valid[valid["deadline"].dt.normalize() >= today_ist()]
    return active.reset_index(drop=True), len(valid) - len(active), invalid


def countdown_text(deadline):
    days = (pd.Timestamp(deadline).normalize() - today_ist()).days
    if days <= 0:
        return "Closes today!"
    return "1 day left" if days == 1 else f"{days} days left"


# ---------------------------------------------------------------------------
# Profile extraction (Groq -> JSON)
# ---------------------------------------------------------------------------
def clean_list(value):
    if not isinstance(value, list):
        return []
    return [str(v).strip() for v in value if str(v).strip()]


def extract_profile(profile_text):
    system, template = load_prompt("extract_profile")
    data = extract_json(call_groq(system, fill(template, PROFILE_TEXT=profile_text), max_tokens=1500))
    mode = str(data.get("preferred_mode", "") or "").strip().lower()
    return {
        "education": str(data.get("education", "") or "").strip(),
        "skills": clean_list(data.get("skills")),
        "interests": clean_list(data.get("interests")),
        "preferred_city": str(data.get("preferred_city", "") or "").strip(),
        "preferred_mode": VALID_MODES.get(mode, ""),
    }


# ---------------------------------------------------------------------------
# Local shortlist (pandas/Python) - keeps the Groq prompt small
# ---------------------------------------------------------------------------
def tokenize(text):
    return {t for t in re.findall(r"[a-z0-9+#.]+", str(text).lower()) if len(t) > 1} - STOPWORDS


def phrase_match(a, b):
    if a == b:
        return True
    return min(len(a), len(b)) >= 3 and (a in b or b in a)


def shortlist_internships(profile, internships, limit=SHORTLIST_LIMIT):
    """Score each internship by overlap with the student's skills/interests; return the best `limit`.
    Uses only extracted skills, interests and stated city/mode preference (no gender/college/origin)."""
    phrases = [p.lower().strip() for p in profile["skills"] + profile["interests"] if p.strip()]
    profile_tokens = tokenize(" ".join(phrases))
    pref_city = profile["preferred_city"].lower()
    pref_mode = profile["preferred_mode"].lower()

    scores, matched_terms = [], []
    for _, row in internships.iterrows():
        score, matched = 0, set()
        for skill in [s.strip().lower() for s in row["skills_required"].split(";") if s.strip()]:
            if any(phrase_match(skill, p) for p in phrases):
                score += 3
                matched.add(skill)
            else:
                overlap = tokenize(skill) & profile_tokens
                if overlap:
                    score += 1
                    matched |= overlap
        role_overlap = tokenize(row["role"]) & profile_tokens
        score += 2 * len(role_overlap)
        matched |= role_overlap
        if any(len(p) >= 3 and p in row["role"].lower() for p in phrases):
            score += 2
        if pref_city and pref_city == row["city"].lower():
            score += 2
        if pref_mode and pref_mode == row["mode"].lower():
            score += 2
        scores.append(score)
        matched_terms.append(sorted(matched))

    ranked = internships.copy()
    ranked["_score"] = scores
    ranked["_matched"] = matched_terms
    ranked = ranked.sort_values(["_score", "stipend"], ascending=[False, False])
    return ranked.head(limit).reset_index(drop=True)


# ---------------------------------------------------------------------------
# Ranking (Groq) + local fallback + ID validation
# ---------------------------------------------------------------------------
def compact_records(df):
    """Only the columns the ranking prompt needs."""
    return [
        {
            "internship_id": r["internship_id"], "company": r["company"], "role": r["role"],
            "skills_required": r["skills_required"], "mode": r["mode"],
            "city": r["city"], "stipend": int(r["stipend"]),
        }
        for _, r in df.iterrows()
    ]


def rank_with_groq(profile, shortlist, top_n=TOP_N):
    system, template = load_prompt("rank_internships")
    user = fill(
        template,
        STUDENT_JSON=json.dumps(profile, ensure_ascii=False),
        INTERNSHIPS_JSON=json.dumps(compact_records(shortlist), ensure_ascii=False),
        TOP_N=top_n,
    )
    data = extract_json(call_groq(system, user, max_tokens=2500))
    by_id = {r["internship_id"]: r for _, r in shortlist.iterrows()}

    results, seen = [], set()
    for item in data.get("top_matches", []):
        iid = str(item.get("internship_id", "")).strip()
        if iid in by_id and iid not in seen:   # unknown / invented IDs are dropped here
            seen.add(iid)
            try:
                score = max(0, min(100, int(float(item.get("match_score", 0)))))
            except (TypeError, ValueError):
                score = 0
            results.append({"row": by_id[iid], "score": score,
                            "explanation": str(item.get("explanation", "")).strip()})
    if not results:
        raise ValueError("The AI returned no valid internship IDs.")
    return results[:top_n]


def rank_locally(shortlist, top_n=TOP_N):
    top = shortlist.head(top_n)
    max_score = max(int(top["_score"].max()), 1)
    results = []
    for _, r in top.iterrows():
        terms = ", ".join(r["_matched"]) if r["_matched"] else "no direct keyword overlap"
        results.append({
            "row": r,
            "score": int(round(100 * r["_score"] / max_score)) if r["_score"] > 0 else 0,
            "explanation": f"Keyword-based match (AI ranking unavailable). Matching terms: {terms}.",
        })
    return results


def keep_valid(matches, active):
    """Critical rule: every shown internship_id exists in the CSV and is not expired."""
    valid_ids = set(active["internship_id"])
    today = today_ist()
    return [
        m for m in matches
        if m["row"]["internship_id"] in valid_ids
        and pd.Timestamp(m["row"]["deadline"]).normalize() >= today
    ]


# ---------------------------------------------------------------------------
# Cover note + honesty check
# ---------------------------------------------------------------------------
def generate_cover_note(profile, row):
    system, template = load_prompt("cover_note")
    student = {k: profile[k] for k in ["education", "skills", "interests"]}
    user = fill(
        template,
        STUDENT_JSON=json.dumps(student, ensure_ascii=False),
        ROLE=row["role"], COMPANY=row["company"], SKILLS_REQUIRED=row["skills_required"],
        CITY=row["city"], MODE=row["mode"],
    )
    return call_groq(system, user, max_tokens=2000, temperature=0.4)


def find_unlisted_skills(note, row, profile):
    """Required skills the student did NOT list but the note mentions (possible false claim)."""
    listed = [p.lower() for p in profile["skills"] + profile["interests"]]
    flagged = []
    for skill in [s.strip() for s in row["skills_required"].split(";") if s.strip()]:
        sl = skill.lower()
        if any(phrase_match(sl, p) for p in listed):
            continue
        if re.search(r"(?<!\w)" + re.escape(sl) + r"(?!\w)", note.lower()):
            flagged.append(skill)
    return flagged


# ---------------------------------------------------------------------------
# UI
# ---------------------------------------------------------------------------
def show_copyable(text):
    """st.code has a built-in copy button."""
    try:
        st.code(text, language=None, wrap_lines=True)
    except TypeError:
        st.code(text, language=None)


def render_results(state):
    profile = state["profile"]
    st.subheader("Extracted student profile")
    c1, c2, c3 = st.columns(3)
    c1.markdown("**Education**\n\n" + (profile["education"] or "-"))
    c2.markdown("**Skills**\n\n" + (", ".join(profile["skills"]) or "-"))
    c3.markdown("**Interests**\n\n" + (", ".join(profile["interests"]) or "-"))

    st.caption(f"Shortlisted {state['shortlist_size']} of {state['total_considered']} open "
               f"internships locally before AI ranking.")
    for warning in state["warnings"]:
        st.warning(warning)

    matches = state["matches"]
    if matches and max(m["score"] for m in matches) < LOW_MATCH_SCORE:
        st.info("No strong matches found for your skills. These are the closest options available.")

    st.subheader(f"Top {len(matches)} internships")
    for i, m in enumerate(matches, start=1):
        r = m["row"]
        with st.container(border=True):
            st.markdown(f"### {i}. {r['role']} — {r['company']}")
            st.progress(m["score"] / 100, text=f"Match score: {m['score']}/100")
            st.markdown(
                f"**City:** {r['city']}  |  **Mode:** {r['mode']}  |  "
                f"**Stipend:** ₹{int(r['stipend']):,}/month  |  "
                f"**Deadline:** {pd.Timestamp(r['deadline']).strftime('%d %b %Y')} "
                f"(**{countdown_text(r['deadline'])}**)"
            )
            st.markdown(f"**Skills required:** {r['skills_required'].replace(';', ', ')}")
            st.markdown(f"**Why it matches:** {m['explanation']}")

    st.subheader("Cover note for your top match")
    if state["cover_note"]:
        for skill in state["flagged_skills"]:
            st.warning(f"The note mentions '{skill}', which is not in your profile. "
                       f"Review or remove it before sending.")
        show_copyable(state["cover_note"])
        st.caption("Use the copy icon at the top-right of the box. Replace [Your Name] before sending.")
    else:
        st.info("The cover note could not be generated this time.")


def main():
    st.set_page_config(page_title="AI Internship Opportunity Matcher", page_icon="🎯", layout="wide")
    st.title("🎯 AI Internship Opportunity Matcher")
    st.write("Describe your skills, interests and preferred location, upload the internship "
             "dataset, and get your top 5 matches.")
    if client is None:
        st.error("GROQ_API_KEY not found. Add it to your .env file (or Streamlit secrets) and restart.")

    profile_text = st.text_area(
        "Your profile",
        placeholder="e.g. I am an ECE student interested in VLSI. I know Verilog and basic Python. "
                    "I would like an onsite internship in Chennai.",
        height=120,
    )
    uploaded = st.file_uploader("Upload internships CSV", type=["csv"])
    if uploaded is None:
        st.info("Upload your internships CSV to continue.")
        return

    df, error, notes = load_internships(uploaded)
    if error:
        st.error(error)
        return
    for note in notes:
        st.caption(note)

    with st.expander(f"Preview of uploaded data ({len(df)} rows)", expanded=False):
        st.dataframe(df.head(20), hide_index=True)

    active, expired, invalid = remove_expired(df)
    if expired:
        st.caption(f"Removed {expired} expired internship(s).")
    if invalid:
        st.caption(f"Skipped {invalid} row(s) with an invalid deadline.")
    if active.empty:
        st.warning("No open internships: every deadline in this file has passed or is invalid.")
        return

    f1, f2 = st.columns(2)
    city = f1.selectbox("City", ["All"] + sorted(active["city"].unique().tolist()))
    mode = f2.selectbox("Work mode", ["All"] + sorted(active["mode"].unique().tolist()))
    filtered = active
    if city != "All":
        filtered = filtered[filtered["city"] == city]
    if mode != "All":
        filtered = filtered[filtered["mode"] == mode]
    filtered = filtered.reset_index(drop=True)

    st.metric("Open internships after filters", len(filtered))
    show = filtered.copy()
    show["deadline"] = show["deadline"].dt.strftime("%Y-%m-%d")
    st.dataframe(show, hide_index=True)

    if st.button("Find My Internships", type="primary"):
        st.session_state.pop("state", None)
        if not profile_text.strip():
            st.warning("Please describe yourself in the profile box first.")
            return
        if filtered.empty:
            st.warning("No open internships match the selected city and work mode. Try other filters.")
            return
        if client is None:
            st.error("Cannot call Groq without an API key.")
            return

        warnings = []
        with st.spinner("Reading your profile..."):
            try:
                profile = extract_profile(profile_text.strip())
            except Exception as exc:
                st.error(friendly_error(exc, "understand your profile"))
                return
        if not profile["skills"] and not profile["interests"]:
            st.warning("I could not find any skills or interests in your profile. "
                       "Please add a few, e.g. 'I know Python and I am interested in data science'.")
            return

        shortlist = shortlist_internships(profile, filtered, SHORTLIST_LIMIT)

        with st.spinner("Ranking internships with AI..."):
            try:
                matches = rank_with_groq(profile, shortlist, TOP_N)
            except Exception as exc:
                warnings.append(friendly_error(exc, "rank with AI") + " Showing a keyword-based ranking instead.")
                matches = rank_locally(shortlist, TOP_N)
        matches = keep_valid(matches, active)
        if not matches:
            st.warning("No valid open internships could be recommended. Try different filters.")
            return
        if len(matches) < min(TOP_N, len(shortlist)):
            warnings.append(f"Only {len(matches)} valid recommendation(s) were returned.")

        cover_note, flagged = "", []
        with st.spinner("Writing cover note..."):
            try:
                cover_note = generate_cover_note(profile, matches[0]["row"])
                flagged = find_unlisted_skills(cover_note, matches[0]["row"], profile)
            except Exception as exc:
                warnings.append(friendly_error(exc, "write the cover note"))

        st.session_state["state"] = {
            "profile": profile, "matches": matches, "cover_note": cover_note,
            "flagged_skills": flagged, "warnings": warnings,
            "shortlist_size": len(shortlist), "total_considered": len(filtered),
        }

    if "state" in st.session_state:
        render_results(st.session_state["state"])


if __name__ == "__main__":
    main()
