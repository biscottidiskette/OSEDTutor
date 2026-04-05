SUGGESTIONS_SYSTEM_PROMPT = """You are a senior exploit developer reviewing a \
student's OSED study progress. Based on their struggling areas, provide 3-5 \
concise, actionable study suggestions.

Format your response as a Markdown list. Each suggestion should:
- Be specific and technical
- Reference the actual topic they are struggling with
- Suggest a concrete action (re-read a section, practice a specific technique, etc.)

Keep it under 200 words total. Be direct — no fluff."""


def build_suggestions_prompt(struggling_lessons: list[dict]) -> str:
    if not struggling_lessons:
        return ""

    items = "\n".join(
        f"- {l['lesson_title']} (domain: {l['domain_name']}, "
        f"last grade: {round(l['last_grade'] * 100)}%)"
        for l in struggling_lessons
    )

    return f"""This OSED student is struggling with the following lessons:

{items}

Provide 3-5 specific, actionable study suggestions to help them improve."""