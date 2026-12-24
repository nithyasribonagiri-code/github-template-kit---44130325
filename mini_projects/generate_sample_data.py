"""
Generates data/internships.csv with 100 SYNTHETIC internships (no real companies or people).
Deadlines are relative to the day you run this script:
  - 1 internship closes TODAY (edge case: must be kept)
  - 13 internships already expired (edge case: must be removed)
  - 86 internships open for the next 1-120 days
Re-run it shortly before demo / submission so the open internships are still in the future.

Usage:  python data/generate_sample_data.py
"""
import random
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

random.seed(47)

DOMAINS = {
    "VLSI": (22, ["VLSI Design Intern", "RTL Design Intern", "Physical Design Intern", "Design Verification Intern"],
             ["Verilog", "SystemVerilog", "Digital Design", "CMOS", "UVM", "FPGA", "Cadence"]),
    "Embedded": (16, ["Embedded Systems Intern", "Firmware Intern", "IoT Intern"],
                 ["Embedded C", "C", "Microcontrollers", "RTOS", "UART", "Arduino", "Python"]),
    "Data": (16, ["Data Analyst Intern", "Data Science Intern", "BI Analyst Intern"],
             ["Python", "SQL", "Pandas", "Excel", "Power BI", "Statistics", "Machine Learning"]),
    "ML": (14, ["Machine Learning Intern", "AI Research Intern", "NLP Intern"],
           ["Python", "PyTorch", "TensorFlow", "Machine Learning", "Deep Learning", "NLP", "Pandas"]),
    "Web": (14, ["Web Development Intern", "Frontend Intern", "Full Stack Intern"],
            ["HTML", "CSS", "JavaScript", "React", "Node.js", "Git", "SQL"]),
    "Cloud": (8, ["Cloud Engineer Intern", "DevOps Intern"],
              ["AWS", "Docker", "Linux", "Git", "CI/CD", "Python", "Kubernetes"]),
    "Cyber": (6, ["Cybersecurity Intern", "SOC Analyst Intern"],
              ["Networking", "Linux", "Wireshark", "Python", "Cryptography", "SIEM"]),
    "Marketing": (4, ["Digital Marketing Intern", "Content Marketing Intern"],
                  ["SEO", "Content Writing", "Social Media", "Canva", "Google Analytics"]),
}
PREFIX = ["Nova", "Zenith", "Apex", "Quantum", "Bluepeak", "Orbit", "Vertex", "Lumen", "Cobalt", "Helix",
          "Aurora", "Pinnacle", "Ember", "Stratus", "Nimbus"]
SUFFIX = ["Silicon Labs", "Systems", "Technologies", "Analytics", "Digital", "Microdevices", "Cloudworks",
          "Soft", "Networks", "Innovations"]
CITIES = ["Chennai", "Bengaluru", "Hyderabad", "Pune", "Mumbai", "Delhi", "Coimbatore", "Kochi"]
MODES = ["Remote", "Onsite", "Hybrid"]

today = date.today()
deadlines = [today] + [today - timedelta(days=d) for d in random.sample(range(1, 31), 13)]
deadlines += [today + timedelta(days=random.randint(1, 120)) for _ in range(86)]
random.shuffle(deadlines)

names = [f"{p} {s}" for p in PREFIX for s in SUFFIX]
random.shuffle(names)
weights = [v[0] for v in DOMAINS.values()]

rows = []
for i, dl in enumerate(deadlines, start=1):
    domain = random.choices(list(DOMAINS), weights=weights)[0]
    _, roles, skills = DOMAINS[domain]
    rows.append({
        "internship_id": f"INT-{i:03d}",
        "company": names[i % len(names)],
        "role": random.choice(roles),
        "skills_required": ";".join(random.sample(skills, k=min(len(skills), random.randint(3, 4)))),
        "mode": random.choice(MODES),
        "city": random.choice(CITIES),
        "stipend": random.choice(range(5000, 30001, 1000)),
        "deadline": dl.isoformat(),
    })

out = Path(__file__).parent / "internships.csv"
pd.DataFrame(rows).to_csv(out, index=False)
print(f"Wrote {len(rows)} rows to {out}")
