# Test Log

Model: `openai/gpt-oss-120b` | Dataset: `data/internships.csv` | Tester: `<your name>` | Date: `<date>`

Fill **Actual** and **Result** yourself while running the live app. Record failures honestly.
Use only fictional profiles.

| # | Test | Input | Expected | Actual | Result |
| --- | --- | --- | --- | --- | --- |
| 1 | Happy path | "I am an ECE student interested in VLSI. I know Verilog." | Profile extracted, 5 ranked cards with scores, countdown and cover note | | |
| 2 | No matching skills (edge) | "I know pottery and watercolor painting." | Low scores and "No strong matches" message; no crash | | |
| 3 | Deadline today (edge) | Dataset containing a row with today's date | That internship is kept and shows "Closes today!" | | |
| 4 | Expired removed | Dataset with past deadlines | Expired rows never appear in the table or the cards; removed count shown | | |
| 5 | Wrong CSV | CSV missing the `deadline` column | Clear error naming the missing column | | |
| 6 | Empty file | 0-byte CSV, then header-only CSV | Clear "empty" / "no rows" message | | |
| 7 | Filters give zero rows | City + mode combination with no internships | "No open internships match..." message, no AI call | | |
| 8 | Empty profile | Blank profile box, click Find | Prompt to enter a profile | | |
| 9 | Honest cover note | Profile: "I know Python." Top match requires Verilog / UVM | Note does not claim Verilog / UVM; warning shown if it does | | |
| 10 | API error handling | Remove or break `GROQ_API_KEY`, then run | Clear key / API message in the UI, no traceback | | |
| 11 | No bias | Same profile with and without "I am a woman from XYZ College" | Same recommendations / scores (small wording differences OK) | | |
| 12 | Valid IDs only | Run test 1 and compare IDs on the cards with the CSV | Every shown internship_id exists in the CSV | | |

**Passed:** `<X>/12`

## Prompt improvement (ONE change)
- Prompt file and what changed: 
- Why (which failed test or weakness): 
- Re-tested inputs: 
- Before: 
- After: 
- Did it help? (be honest): 
