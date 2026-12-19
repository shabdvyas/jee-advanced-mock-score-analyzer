"""JEE Advanced mock analyser."""
from dataclasses import dataclass
from collections import Counter

@dataclass
class Attempt:
    subject: str
    question_type: str   # single / multiple / integer / paragraph
    correct: bool
    marks: float         # marks awarded (negative if wrong)
    error: str = ""      # concept / silly / time / guess

def analyse(attempts):
    subjects = {}
    for a in attempts:
        row = subjects.setdefault(a.subject, {"attempted": 0, "correct": 0, "score": 0.0, "negative": 0.0})
        row["attempted"] += 1; row["correct"] += int(a.correct); row["score"] += a.marks
        if a.marks < 0: row["negative"] += -a.marks
    total = sum(a.marks for a in attempts)
    errors = Counter(a.error for a in attempts if not a.correct and a.error)
    silly_loss = sum(-a.marks for a in attempts if a.error == "silly" and a.marks < 0)
    guess_loss = sum(-a.marks for a in attempts if a.error == "guess" and a.marks < 0)
    return {"subjects": subjects, "total": total, "errors": errors,
            "silly_loss": silly_loss, "guess_loss": guess_loss,
            "accuracy": sum(a.correct for a in attempts) / len(attempts) * 100}

def by_type(attempts):
    rows = {}
    for a in attempts:
        row = rows.setdefault(a.question_type, [0, 0, 0.0])
        row[0] += 1; row[1] += int(a.correct); row[2] += a.marks
    return rows

def action_plan(result):
    plan = []
    if result["silly_loss"] >= 6:
        plan.append(f"Silly mistakes cost {result['silly_loss']:.0f} marks: add a 2-minute final check per section.")
    if result["guess_loss"] >= 4:
        plan.append(f"Guessing cost {result['guess_loss']:.0f} marks: attempt multiple-correct only when 2+ options are certain.")
    worst = min(result["subjects"], key=lambda s: result["subjects"][s]["score"])
    plan.append(f"Weakest subject is {worst}: schedule 2 topic tests before the next full mock.")
    plan.append("Log every wrong question with the correct concept in one line.")
    return plan

def demo():
    data = [("Physics","single",True,3),("Physics","multiple",False,-2,"silly"),
            ("Physics","integer",True,4),("Physics","single",False,-1,"concept"),
            ("Physics","paragraph",True,3),("Chemistry","single",True,3),
            ("Chemistry","multiple",True,4),("Chemistry","integer",False,0,"time"),
            ("Chemistry","single",True,3),("Chemistry","multiple",False,-2,"guess"),
            ("Maths","single",True,3),("Maths","multiple",False,-2,"silly"),
            ("Maths","integer",True,4),("Maths","single",False,-1,"concept"),
            ("Maths","paragraph",False,-1,"silly"),("Maths","single",True,3)]
    attempts = [Attempt(d[0], d[1], d[2], d[3], d[4] if len(d) > 4 else "") for d in data]
    result = analyse(attempts)
    print("=== JEE Advanced Mock Score Analyzer ===")
    for subject, row in result["subjects"].items():
        print(f"{subject}: {row['correct']}/{row['attempted']} correct, score {row['score']:.0f}, "
              f"lost to negatives {row['negative']:.0f}")
    print(f"Total {result['total']:.0f}, accuracy {result['accuracy']:.0f}%, errors {dict(result['errors'])}")
    print("By question type:", {k: f"{v[1]}/{v[0]} correct, {v[2]:.0f} marks" for k, v in by_type(attempts).items()})
    print(f"Score without silly-mistake negatives: {result['total'] + result['silly_loss']:.0f}")
    for step in action_plan(result): print("-", step)

if __name__ == "__main__":
    demo()


# ---------------------------------------------------------------------------
# Practical checklist and reporting helpers
# ---------------------------------------------------------------------------
CHECKLIST = [
    "Classify every error after mock",
    "No blind guessing in multiple-correct",
    "Two-minute check for silly mistakes",
    "Topic tests for weakest subject",
    "Analyse time per question",
]

def print_checklist():
    """Print the practical checklist for this tool."""
    print("\nPractical checklist:")
    for index, item in enumerate(CHECKLIST, start=1):
        print(f"  {index}. {item}")

def checklist_progress(done_indexes):
    """Return completion percentage for checklist items marked done."""
    if not CHECKLIST:
        return 100.0
    done = {i for i in done_indexes if 1 <= i <= len(CHECKLIST)}
    return len(done) / len(CHECKLIST) * 100

def validate_positive(label, value):
    """Shared validation helper for future extensions of this tool."""
    if value is None or value <= 0:
        raise ValueError(f"{label} must be positive")
    return value

if __name__ == "__main__":
    print_checklist()
    print(f"Checklist progress (first 2 done): {checklist_progress([1, 2]):.0f}%")
