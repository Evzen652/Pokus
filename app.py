from __future__ import annotations

import argparse
import random
from dataclasses import dataclass
from typing import Dict, List


@dataclass(frozen=True)
class Question:
    id: str
    topic: str
    difficulty: int  # 1-5
    prompt: str
    options: List[str]
    correct_index: int


QUESTION_BANK: List[Question] = [
    Question(
        id="math_1",
        topic="Matematika",
        difficulty=1,
        prompt="Kolik je 7 + 5?",
        options=["10", "11", "12", "13"],
        correct_index=2,
    ),
    Question(
        id="math_2",
        topic="Matematika",
        difficulty=2,
        prompt="Kolik je 9 × 6?",
        options=["54", "56", "48", "63"],
        correct_index=0,
    ),
    Question(
        id="cz_1",
        topic="Čeština",
        difficulty=1,
        prompt="Které slovo je podstatné jméno?",
        options=["běžet", "krásný", "stůl", "rychle"],
        correct_index=2,
    ),
    Question(
        id="cz_2",
        topic="Čeština",
        difficulty=2,
        prompt="Najdi správně napsané slovo:",
        options=["vyjímka", "vyjímka", "výjimka", "vijímka"],
        correct_index=2,
    ),
    Question(
        id="eng_1",
        topic="Angličtina",
        difficulty=1,
        prompt="What is the opposite of 'big'?",
        options=["small", "high", "long", "young"],
        correct_index=0,
    ),
    Question(
        id="eng_2",
        topic="Angličtina",
        difficulty=2,
        prompt="Choose the correct sentence:",
        options=[
            "She don't like apples.",
            "She doesn't likes apples.",
            "She doesn't like apples.",
            "She not like apples.",
        ],
        correct_index=2,
    ),
]


def choose_next_question(
    questions: List[Question],
    answers: Dict[str, bool],
    current_level: Dict[str, float],
) -> Question | None:
    unanswered = [q for q in questions if q.id not in answers]
    if not unanswered:
        return None

    # Adaptive selection: nearest to estimated level per topic.
    def ranking(q: Question) -> float:
        return abs(q.difficulty - current_level[q.topic])

    unanswered.sort(key=ranking)
    return unanswered[0]


def update_topic_level(question: Question, is_correct: bool, levels: Dict[str, float]) -> None:
    step = 0.6 if is_correct else -0.7
    levels[question.topic] = max(1.0, min(5.0, levels[question.topic] + step))


def diagnose(levels: Dict[str, float], topic_scores: Dict[str, List[bool]]) -> List[str]:
    recommendations: List[str] = []
    for topic, score_list in topic_scores.items():
        success_rate = sum(score_list) / len(score_list) if score_list else 0.0
        level = levels[topic]

        if success_rate < 0.5:
            recommendations.append(
                f"{topic}: doporučení vrátit se k základům (úspěšnost {success_rate:.0%})."
            )
        elif level >= 3.0 and success_rate >= 0.75:
            recommendations.append(
                f"{topic}: připraveno na pokročilejší úlohy (odhad úrovně {level:.1f})."
            )
        else:
            recommendations.append(
                f"{topic}: pokračovat v procvičování na střední obtížnosti (úroveň {level:.1f})."
            )

    return recommendations


def run() -> None:
    print("=== Adaptivní diagnostický mini-test ===")
    print("Odpověz číslem možnosti (1-4).\n")

    topics = sorted({q.topic for q in QUESTION_BANK})
    levels = {topic: 2.0 for topic in topics}
    answers: Dict[str, bool] = {}
    topic_scores: Dict[str, List[bool]] = {topic: [] for topic in topics}

    while True:
        question = choose_next_question(QUESTION_BANK, answers, levels)
        if question is None:
            break

        print(f"[{question.topic} | obtížnost {question.difficulty}] {question.prompt}")
        for idx, option in enumerate(question.options, start=1):
            print(f"  {idx}. {option}")

        user_raw = input("Tvoje odpověď: ").strip()
        if not user_raw.isdigit() or int(user_raw) not in range(1, len(question.options) + 1):
            print("Neplatná odpověď, otázka bude přeskočena.\n")
            answers[question.id] = False
            topic_scores[question.topic].append(False)
            update_topic_level(question, False, levels)
            continue

        is_correct = int(user_raw) - 1 == question.correct_index
        answers[question.id] = is_correct
        topic_scores[question.topic].append(is_correct)
        update_topic_level(question, is_correct, levels)

        print("Správně!\n" if is_correct else "Špatně.\n")

    print("=== Výsledná diagnostika ===")
    for line in diagnose(levels, topic_scores):
        print(f"- {line}")


def run_demo(seed: int = 42, correct_probability: float = 0.65) -> None:
    rng = random.Random(seed)
    print("=== Adaptivní diagnostický mini-test (DEMO režim) ===")
    print("Odpovědi generuji automaticky.\n")

    topics = sorted({q.topic for q in QUESTION_BANK})
    levels = {topic: 2.0 for topic in topics}
    answers: Dict[str, bool] = {}
    topic_scores: Dict[str, List[bool]] = {topic: [] for topic in topics}

    while True:
        question = choose_next_question(QUESTION_BANK, answers, levels)
        if question is None:
            break

        is_correct = rng.random() < correct_probability
        selected_index = question.correct_index if is_correct else (question.correct_index + 1) % len(
            question.options
        )

        print(f"[{question.topic} | obtížnost {question.difficulty}] {question.prompt}")
        print(f"Automatická odpověď: {selected_index + 1}. {question.options[selected_index]}")

        answers[question.id] = is_correct
        topic_scores[question.topic].append(is_correct)
        update_topic_level(question, is_correct, levels)
        print("Správně!\n" if is_correct else "Špatně.\n")

    print("=== Výsledná diagnostika ===")
    for line in diagnose(levels, topic_scores):
        print(f"- {line}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Adaptivní aplikace na učení a diagnostiku (CLI prototyp)."
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Spustí automatickou ukázku bez ručního zadávání odpovědí.",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Seed pro demo režim, aby byly výsledky opakovatelné.",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    if args.demo:
        run_demo(seed=args.seed)
    else:
        run()
