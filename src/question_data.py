import csv
from pathlib import Path


APP_DIR = Path(__file__).resolve().parent
DATA_PATH = APP_DIR.parent / "data" / "questions" / "questions.csv"


def count_questions_by_verification(data_path=DATA_PATH):
    counts = {"total": 0, "verified": 0, "unverified": 0}

    with Path(data_path).open("r", encoding="utf-8-sig", newline="") as csv_file:
        reader = csv.DictReader(csv_file)
        has_verified_column = "Verified" in (reader.fieldnames or [])

        for row in reader:
            if not row or not row.get("Question"):
                continue

            is_verified = (
                not has_verified_column
                or (row.get("Verified") or "").strip().upper() == "TRUE"
            )
            counts["total"] += 1
            counts["verified" if is_verified else "unverified"] += 1

    return counts


def load_questions(data_path=DATA_PATH):
    questions = []
    with Path(data_path).open("r", encoding="utf-8-sig", newline="") as csv_file:
        reader = csv.DictReader(csv_file)
        has_verified_column = "Verified" in (reader.fieldnames or [])

        for row in reader:
            if not row or not row.get("Question"):
                continue
            if has_verified_column and (row.get("Verified") or "").strip().upper() != "TRUE":
                continue

            answers = [
                row["Correct answer"],
                row["Other answer 1"],
                row["Other answer 2"],
                row["Other answer 3"],
            ]
            unique_answers = list(dict.fromkeys(answer for answer in answers if answer))
            questions.append(
                {
                    "question": row["Question"],
                    "correct": row["Correct answer"],
                    "answers": unique_answers,
                    "section": int(row["Section number in the guide"]),
                    "page": int(row["Page number in the guide"]),
                }
            )

    return questions
