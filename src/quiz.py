import random
from collections import defaultdict


TEST_QUESTION_COUNT = 20
PASSING_SCORE = 15


def create_balanced_test(all_questions, count=TEST_QUESTION_COUNT, rng=random):
    if count < 1:
        raise ValueError("The requested question count must be at least 1.")
    if len(all_questions) < count:
        raise ValueError("There are not enough questions to create the test.")

    questions_by_section = defaultdict(list)
    for question in all_questions:
        questions_by_section[question["section"]].append(question)

    sections = sorted(questions_by_section)
    if count < len(sections):
        raise ValueError("There are more sections than requested questions.")

    selected = []
    for section in sections:
        section_questions = questions_by_section[section]
        selected.append(section_questions.pop(rng.randrange(len(section_questions))))

    remaining_needed = count - len(selected)
    while remaining_needed > 0:
        available_sections = [
            section for section in sections if questions_by_section[section]
        ]
        for section in available_sections:
            if remaining_needed == 0:
                break
            section_questions = questions_by_section[section]
            selected.append(section_questions.pop(rng.randrange(len(section_questions))))
            remaining_needed -= 1

    rng.shuffle(selected)
    return [
        {
            **question,
            "shuffled_answers": rng.sample(question["answers"], len(question["answers"])),
        }
        for question in selected
    ]


def score_answers(test_questions, answers):
    return sum(
        answers.get(id(question)) == question["correct"]
        for question in test_questions
    )
