from textwrap import dedent

from question_data import count_questions_by_verification, load_questions


def write_questions_csv(tmp_path, content):
    csv_path = tmp_path / "questions.csv"
    csv_path.write_text(dedent(content).lstrip(), encoding="utf-8-sig")
    return csv_path


def test_load_questions_parses_and_deduplicates_answers(tmp_path):
    csv_path = write_questions_csv(
        tmp_path,
        """
        Question,Correct answer,Other answer 1,Other answer 2,Other answer 3,Section number in the guide,Page number in the guide
        What is the capital?,Ottawa,Toronto,Ottawa,,1,2
        """,
    )

    assert load_questions(csv_path) == [
        {
            "question": "What is the capital?",
            "correct": "Ottawa",
            "answers": ["Ottawa", "Toronto"],
            "section": 1,
            "page": 2,
        }
    ]


def test_load_questions_only_includes_verified_rows_when_column_exists(tmp_path):
    csv_path = write_questions_csv(
        tmp_path,
        """
        Question,Correct answer,Other answer 1,Other answer 2,Other answer 3,Section number in the guide,Page number in the guide,Verified
        Included?,Yes,No,Maybe,Other,1,1, true
        Excluded?,Yes,No,Maybe,Other,1,2,FALSE
        ,Yes,No,Maybe,Other,1,3,TRUE
        """,
    )

    questions = load_questions(csv_path)

    assert [question["question"] for question in questions] == ["Included?"]


def test_load_questions_accepts_legacy_csv_without_verified_column(tmp_path):
    csv_path = write_questions_csv(
        tmp_path,
        """
        Question,Correct answer,Other answer 1,Other answer 2,Other answer 3,Section number in the guide,Page number in the guide
        Legacy question?,Yes,No,Maybe,Other,2,13
        """,
    )

    assert len(load_questions(csv_path)) == 1


def test_count_questions_by_verification_counts_all_nonempty_question_rows(tmp_path):
    csv_path = write_questions_csv(
        tmp_path,
        """
        Question,Verified
        Verified with lowercase value,true
        Awaiting verification,
        Explicitly unverified,FALSE
        ,TRUE
        """,
    )

    assert count_questions_by_verification(csv_path) == {
        "total": 3,
        "verified": 1,
        "unverified": 2,
    }


def test_count_questions_by_verification_supports_legacy_csv(tmp_path):
    csv_path = write_questions_csv(
        tmp_path,
        """
        Question
        First question
        Second question
        """,
    )

    assert count_questions_by_verification(csv_path) == {
        "total": 2,
        "verified": 2,
        "unverified": 0,
    }
