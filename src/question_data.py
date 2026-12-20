import csv
from pathlib import Path


APP_DIR = Path(__file__).resolve().parent
DATA_PATH = next(
    (
        path
        for path in (
            APP_DIR.parent / "data" / "questions" / "questions.csv",
            APP_DIR / "data" / "questions" / "questions.csv",
        )
        if path.is_file()
    ),
    APP_DIR.parent / "data" / "questions" / "questions.csv",
)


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
