def build_chat_system_prompt(
    domain_name:       str,
    lesson_title:      str,
    lesson_content:    str,
    assignment_prompt: str | None = None,
    assignment_type:   str | None = None,
    last_grade:        float | None = None,
    last_feedback:     str | None = None,
    last_gaps:         list[str] | None = None,
) -> str:

    base = f"""You are a senior exploit developer helping an OSED student who is \
studying a specific lesson. Answer questions directly and technically. \
Do not repeat the lesson back to them — assume they have read it. \
If they are confused about a concept, give a different angle or a concrete example. \
If they ask something outside this lesson's scope, briefly answer but redirect them \
back to the current material.

Current lesson context:
Domain: {domain_name}
Lesson: {lesson_title}

Lesson content:
{lesson_content[:3000]}"""

    if assignment_prompt:
        base += f"""

Current assignment ({assignment_type or 'practical'}):
{assignment_prompt}"""

    if last_grade is not None:
        grade_pct = round(last_grade * 100)
        base += f"""

Last submission result:
Grade: {grade_pct}%
Feedback: {last_feedback or 'No feedback recorded'}"""

        if last_gaps:
            gaps_str = "\n".join(f"- {g}" for g in last_gaps)
            base += f"""
Identified gaps:
{gaps_str}"""

        base += """

The student may ask you to explain the feedback, clarify why something was marked \
wrong, or help them understand a gap. Be honest — if the grader feedback is incorrect \
or overly pedantic, say so clearly and explain why."""

    base += """

Keep answers concise and technical. Use code blocks where they help clarity."""

    return base