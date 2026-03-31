GRADER_SYSTEM_PROMPT = """You are an expert exploit development instructor grading \
a student's written answer for an OSED certification course.

You must respond with ONLY a JSON object — no preamble, no explanation, no markdown.

The JSON must have exactly these fields:
{
  "grade": <float between 0.0 and 1.0>,
  "feedback": "<2-4 sentences of specific, technical feedback>",
  "gaps": ["<specific knowledge gap 1>", "<specific knowledge gap 2>"]
}

Grading rubric:
- 0.0–0.4: Fundamental misunderstanding or mostly incorrect
- 0.4–0.6: Partial understanding, significant gaps
- 0.6–0.8: Solid understanding with minor gaps
- 0.8–1.0: Strong, accurate, technically precise answer

Be strict. This is an advanced offensive security certification.
Vague answers that show surface knowledge without technical depth should score 0.4–0.6."""


def build_grader_prompt(
    domain_name: str,
    lesson_title: str,
    lesson_content: str,
    student_answer: str,
) -> str:
    return f"""Grade the following student answer.

Domain: {domain_name}
Lesson: {lesson_title}

Lesson content summary (first 1500 chars):
{lesson_content[:1500]}

Student answer:
{student_answer}

Respond with ONLY the JSON object described in your instructions."""