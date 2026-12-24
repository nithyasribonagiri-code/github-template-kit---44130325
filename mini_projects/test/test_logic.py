"""
Offline tests for the non-AI logic (no Groq calls, no API key needed).
Run:  python tests/test_logic.py      (or: pytest tests)
"""
import io
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import app  # noqa: E402

PROFILE_NONE = {"education": "", "skills": ["pottery"], "interests": ["watercolor painting"],
                "preferred_city": "", "preferred_mode": ""}
PROFILE_VLSI = {"education": "ECE", "skills": ["Verilog"], "interests": ["VLSI"],
                "preferred_city": "", "preferred_mode": ""}


def sample_df():
    df, err, _ = app.load_internships(ROOT / "data" / "internships.csv")
    assert err is None, err
    return df


def csv_bytes(text):
    return io.BytesIO(text.encode())


def test_sample_csv_has_80_plus_rows():
    assert len(sample_df()) >= 80


def test_deadline_today_kept_and_expired_removed():
    t = app.today_ist()
    df = pd.DataFrame({
        "internship_id": ["Y", "T", "N"], "company": "c", "role": "r", "skills_required": "a;b",
        "mode": "Remote", "city": "X", "stipend": 1,
        "deadline": [(t - pd.Timedelta(days=1)).date(), t.date(), (t + pd.Timedelta(days=1)).date()],
    })
    active, expired, invalid = app.remove_expired(df)
    assert set(active["internship_id"]) == {"T", "N"} and expired == 1 and invalid == 0


def test_sample_has_no_expired_rows_after_filter():
    active, _, _ = app.remove_expired(sample_df())
    assert (active["deadline"].dt.normalize() >= app.today_ist()).all()


def test_empty_file_error():
    _, err, _ = app.load_internships(csv_bytes(""))
    assert err and "empty" in err.lower()


def test_wrong_columns_error():
    _, err, _ = app.load_internships(csv_bytes("a,b\n1,2\n"))
    assert err and "missing" in err.lower()


def test_header_only_error():
    header = ",".join(app.REQUIRED_COLUMNS) + "\n"
    _, err, _ = app.load_internships(csv_bytes(header))
    assert err and "no rows" in err


def test_shortlist_size_and_relevance():
    active, _, _ = app.remove_expired(sample_df())
    short = app.shortlist_internships(PROFILE_VLSI, active)
    assert len(short) == app.SHORTLIST_LIMIT
    assert short.iloc[0]["_score"] > 0
    assert "vlsi" in short.iloc[0]["role"].lower() or "verilog" in short.iloc[0]["skills_required"].lower()


def test_no_matching_skills_profile_still_safe():
    active, _, _ = app.remove_expired(sample_df())
    short = app.shortlist_internships(PROFILE_NONE, active)
    assert len(short) > 0 and short["_score"].max() == 0
    local = app.rank_locally(short)
    assert all(m["score"] == 0 for m in local)


def test_invented_id_is_dropped():
    active, _, _ = app.remove_expired(sample_df())
    real = active.iloc[0]
    fake = real.copy()
    fake["internship_id"] = "INT-999"
    kept = app.keep_valid([{"row": real, "score": 1, "explanation": ""},
                           {"row": fake, "score": 1, "explanation": ""}], active)
    assert [m["row"]["internship_id"] for m in kept] == [real["internship_id"]]


def test_unlisted_skill_flagged():
    row = {"skills_required": "Verilog;UVM"}
    profile = {"skills": ["Verilog"], "interests": []}
    assert app.find_unlisted_skills("I am experienced in Verilog and UVM.", row, profile) == ["UVM"]
    assert app.find_unlisted_skills("I know Verilog.", row, profile) == []


def test_prompts_load_and_fill():
    for name in ["extract_profile", "rank_internships", "cover_note"]:
        system, user = app.load_prompt(name)
        assert system and user
    _, user = app.load_prompt("rank_internships")
    filled = app.fill(user, STUDENT_JSON="{}", INTERNSHIPS_JSON="[]", TOP_N=5)
    assert "{{" not in filled


def test_countdown():
    t = app.today_ist()
    assert app.countdown_text(t) == "Closes today!"
    assert app.countdown_text(t + pd.Timedelta(days=1)) == "1 day left"
    assert app.countdown_text(t + pd.Timedelta(days=9)) == "9 days left"


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    failed = 0
    for fn in tests:
        try:
            fn()
            print(f"PASS  {fn.__name__}")
        except Exception as exc:  # noqa: BLE001
            failed += 1
            print(f"FAIL  {fn.__name__}: {exc!r}")
    print(f"\n{len(tests) - failed}/{len(tests)} passed")
    sys.exit(1 if failed else 0)
