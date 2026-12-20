from pathlib import Path

from shiny import App, reactive, render, ui

if __package__:
    from .question_data import count_questions_by_verification, load_questions
    from .quiz import (
        PASSING_SCORE,
        TEST_QUESTION_COUNT,
        create_balanced_test,
        score_answers,
    )
else:
    try:
        from question_data import count_questions_by_verification, load_questions
        from quiz import (
            PASSING_SCORE,
            TEST_QUESTION_COUNT,
            create_balanced_test,
            score_answers,
        )
    except ModuleNotFoundError as error:
        if error.name not in {"question_data", "quiz"}:
            raise
        from src.question_data import count_questions_by_verification, load_questions
        from src.quiz import (
            PASSING_SCORE,
            TEST_QUESTION_COUNT,
            create_balanced_test,
            score_answers,
        )


ALL_QUESTIONS = load_questions()
QUESTION_COUNTS = count_questions_by_verification()
APP_VERSION = (Path(__file__).resolve().parent.parent / "version.txt").read_text(
    encoding="utf-8"
).strip()
if not APP_VERSION:
    raise ValueError("version.txt must contain a version number.")


app_ui = ui.page_fluid(
    ui.tags.head(
        ui.tags.style(
            """
            body { background: #f5f7fb; }
            .app-shell { max-width: 860px; margin: 32px auto; }
            .brand { color: #1f4e79; margin-bottom: 4px; }
            .subtitle { color: #5d6670; margin-bottom: 24px; }
            .app-metadata { color: #6b7280; font-size: 0.875rem; margin-bottom: 24px; }
            .repository-link { color: #1f4e79; }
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
            f"Version {APP_VERSION} | Question pool: {QUESTION_COUNTS['total']:,} total "
            f"({QUESTION_COUNTS['verified']:,} verified, "
            f"{QUESTION_COUNTS['unverified']:,} yet to be verified)",
            {"class": "app-metadata"},
        ),
        ui.p(
            ui.a(
                "GitHub repository",
                {
                    "href": "https://github.com/stevenleung2018/canadian_citizenship_practice_test",
                    "class": "repository-link",
                    "target": "_blank",
                    "rel": "noopener noreferrer",
                },
            )
        ),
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
            score = score_answers(test.get(), answers.get())
            passed = score >= PASSING_SCORE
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
                        ui.h3(
                            f"{result_icon} Your score: {score} / {TEST_QUESTION_COUNT}",
                            {"class": result_class},
                        )
                    ),
                    ui.p(
                        "You passed this practice test."
                        if passed
                        else (
                            "You did not reach the passing score of "
                            f"{PASSING_SCORE} / {TEST_QUESTION_COUNT}."
                        ),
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
                        f"Question {position} of {TEST_QUESTION_COUNT}",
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
                    "Submit Answer"
                    if position < TEST_QUESTION_COUNT
                    else "Finish Test",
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

        if index.get() == TEST_QUESTION_COUNT - 1:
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
