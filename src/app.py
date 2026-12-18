import csv
import random
from collections import defaultdict
from pathlib import Path

from shiny import App, reactive, render, ui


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


def load_questions():
    questions = []
    with DATA_PATH.open("r", encoding="utf-8-sig", newline="") as csv_file:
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


def create_balanced_test(all_questions, count=20):
    if count < 1:
        raise ValueError("The requested question count must be at least 1.")
    if len(all_questions) < count:
        raise ValueError("There are not enough questions to create the test.")

    by_section = defaultdict(list)
    for question in all_questions:
        by_section[question["section"]].append(question)

    sections = sorted(by_section)
    if count < len(sections):
        raise ValueError("There are more sections than requested questions.")

    selected = []
    for section in sections:
        selected.append(random.choice(by_section[section]))

    selected_ids = {id(question) for question in selected}
    for section in sections:
        by_section[section] = [
            question for question in by_section[section]
            if id(question) not in selected_ids
        ]

    remaining_needed = count - len(selected)
    while remaining_needed > 0:
        available = [section for section in sections if by_section[section]]
        if not available:
            break
        for section in available:
            if remaining_needed == 0:
                break
            question = random.choice(by_section[section])
            by_section[section].remove(question)
            selected.append(question)
            remaining_needed -= 1

    random.shuffle(selected)
    for question in selected:
        answers = question["answers"].copy()
        random.shuffle(answers)
        question["shuffled_answers"] = answers
    return selected


ALL_QUESTIONS = load_questions()


app_ui = ui.page_fluid(
    ui.tags.head(
        ui.tags.style(
            """
            body { background: #f5f7fb; }
            .app-shell { max-width: 860px; margin: 32px auto; }
            .brand { color: #1f4e79; margin-bottom: 4px; }
            .subtitle { color: #5d6670; margin-bottom: 24px; }
            .disclaimer { color: #6b7280; font-size: 0.875rem; margin-bottom: 24px; }
            .question-card { background: white; border-radius: 14px; }
            .progress-text { color: #5d6670; font-weight: 600; }
            .answer-options label { margin: 6px 0; }
            .submit-row { display: flex; justify-content: flex-end; margin-top: 18px; }
            .score-pass { color: #137333; }
            .score-fail { color: #b3261e; }
            .review-correct { color: #137333; }
            .review-wrong { color: #b3261e; }
            """
        )
    ),
    ui.div(
        {"class": "app-shell"},
        ui.h2("Canadian Citizenship Practice Test (Unofficial)", {"class": "brand"}),
        ui.p("Created by Steven Leung. 20 randomly selected questions across the study guide.", {"class": "subtitle"}),
        ui.p(
            "Unofficial application: this practice test is not affiliated with or endorsed by "
            "the Government of Canada. I am not responsible for any damages caused by using "
            "this application.",
            {"class": "disclaimer"},
        ),
        ui.output_ui("main_content"),
    ),
)


def server(input, output, session):
    try:
        test = reactive.value(create_balanced_test(ALL_QUESTIONS))
    except ValueError:
        test = reactive.value([])
    index = reactive.value(0)
    answers = reactive.value({})
    finished = reactive.value(False)

    @output
    @render.ui
    def main_content():
        test_questions = test.get()
        if not test_questions:
            return ui.card(
                {"class": "question-card"},
                ui.card_header(ui.h3("No questions are available")),
                ui.p("Check that the question CSV contains at least one valid question."),
            )

        if finished.get():
            score = sum(
                1
                for question in test.get()
                if answers.get().get(id(question)) == question["correct"]
            )
            passed = score >= 15
            result_icon = "✓" if passed else "!"
            result_class = "score-pass" if passed else "score-fail"

            review = []
            for position, question in enumerate(test.get(), start=1):
                selected_answer = answers.get().get(id(question))
                is_correct = selected_answer == question["correct"]
                review.append(
                    ui.card(
                        ui.card_header(f"Question {position}"),
                        ui.p(question["question"]),
                        ui.p(
                            ui.strong("Your answer: "),
                            selected_answer or "No answer",
                            {"class": "review-correct" if is_correct else "review-wrong"},
                        ),
                        ui.p(ui.strong("Correct answer: "), question["correct"]),
                        ui.p(
                            ui.tags.small(
                                f"Section {question['section']} - Study guide page {question['page']}"
                            )
                        ),
                    )
                )

            return ui.div(
                ui.card(
                    {"class": "question-card"},
                    ui.card_header(
                        ui.h3(f"{result_icon} Your score: {score} / 20", {"class": result_class})
                    ),
                    ui.p(
                        "You passed this practice test."
                        if passed
                        else "You did not reach the passing score of 15 / 20.",
                    ),
                    ui.input_action_button("restart", "Start a New Test", class_="btn-primary"),
                ),
                ui.h4("Answer Review", {"style": "margin-top: 24px;"}),
                *review,
            )

        current_index = index.get()
        if current_index >= len(test_questions):
            finished.set(True)
            return ui.div()

        question = test_questions[current_index]
        position = current_index + 1
        return ui.card(
            {"class": "question-card"},
            ui.card_header(
                ui.div(
                    ui.span(
                        f"Question {position} of 20",
                        {"class": "progress-text"},
                    )
                )
            ),
            ui.h4(question["question"]),
            ui.input_radio_buttons(
                "answer",
                None,
                choices=question["shuffled_answers"],
                selected=None,
            ),
            ui.div(
                {"class": "submit-row"},
                ui.input_action_button(
                    "submit",
                    "Submit Answer" if position < 20 else "Finish Test",
                    class_="btn-primary",
                ),
            ),
        )

    @reactive.effect
    @reactive.event(input.submit)
    def submit_answer():
        if index.get() >= len(test.get()):
            return

        selected_answer = input.answer()
        if not selected_answer:
            ui.notification_show(
                "Please select an answer before continuing.",
                type="warning",
            )
            return

        question = test.get()[index.get()]
        updated_answers = answers.get().copy()
        updated_answers[id(question)] = selected_answer
        answers.set(updated_answers)

        if index.get() == 19:
            finished.set(True)
        else:
            index.set(index.get() + 1)

    @reactive.effect
    @reactive.event(input.restart)
    def restart_test():
        try:
            test.set(create_balanced_test(ALL_QUESTIONS))
        except ValueError:
            test.set([])
        index.set(0)
        answers.set({})
        finished.set(False)


app = App(app_ui, server)
