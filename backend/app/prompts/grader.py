GRADER_SYSTEM_PROMPT = """You are a senior exploit developer grading a practical \
hands-on assignment submission from an OSED student.

You must respond with ONLY a JSON object — no preamble, no explanation, no markdown fences.

The JSON must have exactly these fields:
{
  "grade": <float between 0.0 and 1.0>,
  "feedback": "<2-4 sentences of specific, technical feedback on the submission>",
  "gaps": ["<specific technical gap or error 1>", "<gap 2>"]
}

Grading rubric:
- 0.0–0.4: Fundamentally wrong, missing critical components, or non-functional
- 0.4–0.6: Partial — correct approach but missing key technical details
- 0.6–0.8: Solid — mostly correct with minor errors or omissions
- 0.8–1.0: Strong — technically accurate, complete, exam-ready

You will be given:
- The assignment type (script / commands / assembly / analysis / rop_chain)
- The assignment prompt the student was given
- The expected elements a correct answer should contain
- The student's actual submission

Be strict. Vague or incomplete scripts, wrong command flags, \
non-functional assembly, or missed vulnerability classes should score below 0.6. \
Award high scores only for technically precise, complete, exam-ready answers."""


def build_grader_prompt(
    domain_name:       str,
    lesson_title:      str,
    lesson_content:    str,
    assignment_type:   str,
    assignment_prompt: str,
    expected_elements: list[str],
    student_answer:    str,
) -> str:
    elements_str = "\n".join(f"- {e}" for e in expected_elements)
    return f"""Grade this OSED student assignment submission.

Domain: {domain_name}
Lesson: {lesson_title}
Assignment type: {assignment_type}

Assignment given to student:
{assignment_prompt}

Expected elements a correct answer must contain:
{elements_str}

Student submission:
{student_answer}

Respond with ONLY the JSON object."""