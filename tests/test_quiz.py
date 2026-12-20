import random

import pytest

from quiz import create_balanced_test, score_answers


def make_question(section, number):
    return {
        "question": f"Question {section}-{number}",
        "correct": "A",
        "answers": ["A", "B", "C", "D"],
        "section": section,
        "page": section,
    }


def make_questions():
    return [
        make_question(section, number)
        for section in range(1, 4)
        for number in range(4)
    ]


@pytest.mark.parametrize(
    ("question_pool", "count", "message"),
    [
        ([], 0, "at least 1"),
        ([make_question(1, 1)], 2, "not enough questions"),
        (
            [make_question(1, 1), make_question(2, 1)],
            1,
            "more sections than requested questions",
        ),
    ],
)
def test_create_balanced_test_rejects_invalid_counts(question_pool, count, message):
    with pytest.raises(ValueError, match=message):
        create_balanced_test(question_pool, count=count)


def test_create_balanced_test_covers_every_section_and_preserves_source():
    questions = make_questions()
    original_questions = [question.copy() for question in questions]

    test = create_balanced_test(questions, count=8, rng=random.Random(7))

    assert len(test) == 8
    assert len({question["question"] for question in test}) == 8
    assert {question["section"] for question in test} == {1, 2, 3}
    assert [question["section"] for question in test].count(1) in (2, 3)
    assert questions == original_questions
    assert all("shuffled_answers" in question for question in test)
    assert all(question["shuffled_answers"] is not question["answers"] for question in test)


def test_create_balanced_test_shuffles_answers_without_losing_choices():
    questions = make_questions()

    test = create_balanced_test(questions, count=3, rng=random.Random(11))

    assert all(
        sorted(question["shuffled_answers"]) == sorted(question["answers"])
        for question in test
    )
    assert any(
        question["shuffled_answers"] != question["answers"] for question in test
    )


def test_score_answers_counts_only_correct_answers():
    questions = [make_question(1, number) for number in range(3)]
    answers = {
        id(questions[0]): "A",
        id(questions[1]): "B",
        id(questions[2]): None,
    }

    assert score_answers(questions, answers) == 1
