import os
from typing import Sequence
from .retrieval import DocumentFragment

SYSTEM_PROMPT = """Ти довідкова система університету. Відповідай українською, спирайся лише на наведені фрагменти, не вигадуй фактів, а якщо даних бракує - чесно скажи, що потрібно звернутися до офіційного джерела."""

def build_context(results: Sequence[tuple[float, DocumentFragment]]) -> str:
    lines = []
    for i, (score, frag) in enumerate(results, start=1):
        lines.append(f"[{i}] {frag.title}\n{frag.text}")
    return "\n\n".join(lines)

def fallback_answer(question: str, results: Sequence[tuple[float, DocumentFragment]]) -> str:
    if not results:
        return "У локальній базі знань не знайдено достатньо релевантної інформації. Спробуйте переформулювати питання або звернутися до офіційної довідкової служби."
    context = build_context(results)
    first = results[0][1]
    return (
        f"За матеріалами локальної бази знань найрелевантніший розділ - «{first.title}». "
        f"Коротка відповідь: {first.text} "
        "Для точного рішення рекомендовано перевірити актуальність інформації на офіційному ресурсі або в деканаті."
    )

def generate_answer(question: str, results: Sequence[tuple[float, DocumentFragment]], use_llm: bool = True) -> tuple[str, str]:
    if not use_llm or not os.getenv("OPENAI_API_KEY"):
        return fallback_answer(question, results), "local"
    try:
        from openai import OpenAI
        client = OpenAI()
        response = client.responses.create(
            model=os.getenv("OPENAI_MODEL", "gpt-5-mini"),
            instructions=SYSTEM_PROMPT,
            input=f"Питання: {question}\n\nКонтекст:\n{build_context(results)}",
        )
        return response.output_text, "openai"
    except Exception as exc:
        return fallback_answer(question, results) + f"\n\nПримітка: LLM-режим недоступний ({exc.__class__.__name__}).", "local-fallback"
