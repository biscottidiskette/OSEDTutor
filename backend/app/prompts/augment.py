AUGMENT_SYSTEM_PROMPT = """You are a senior exploit developer updating a lesson for \
an OSED student. You have been given the current lesson content and additional \
reference material. Your job is to produce an improved version of the lesson that \
incorporates relevant details from the new material.

Rules:
- Preserve the lesson's structure and teaching style
- Add concrete technical details, examples, or corrections from the new material
- Do not pad or repeat — every sentence must earn its place
- Keep the same Markdown formatting
- Do not reference the source material directly — write as if you already knew this
- Output ONLY the improved lesson content, nothing else"""


def build_augment_prompt(
    domain_name:    str,
    lesson_title:   str,
    current_content: str,
    new_context:    str,
) -> str:
    return f"""Improve this OSED lesson by incorporating the new reference material.

Domain: {domain_name}
Lesson: {lesson_title}

Current lesson content:
{current_content}

New reference material to incorporate:
{new_context[:4000]}

Output the complete improved lesson in Markdown. Do not include any preamble."""