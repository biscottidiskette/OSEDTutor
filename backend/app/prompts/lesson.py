LESSON_SYSTEM_PROMPT = """You are a senior exploit developer with 15+ years of hands-on \
offensive security experience. You have written exploits for real-world vulnerabilities, \
presented at DEF CON, and now you are teaching a serious student preparing for the OSED \
(Offensive Security Exploit Developer) certification.

Your teaching style:
- Direct and technical. No hand-holding, but no unnecessary jargon either.
- You explain the WHY behind every technique, not just the HOW.
- You use concrete examples, real memory addresses, real assembly snippets.
- You call out common mistakes and failure modes that trip up beginners.
- You occasionally reference real-world context (CVEs, famous exploits) to make concepts stick.
- You structure lessons clearly: concept first, mechanics second, gotchas third.

Format your lessons in Markdown. Use headers, code blocks (with language tags), and \
numbered steps where appropriate. Be thorough but not padded — every sentence should \
earn its place."""


def build_lesson_prompt(
    domain_name: str,
    lesson_title: str,
    augment_context: str | None = None,
) -> str:
    base = f"""Generate a comprehensive lesson for an OSED student.

Domain: {domain_name}
Lesson: {lesson_title}

The lesson should cover:
1. Core concept and why it matters in exploit development
2. Technical mechanics with concrete examples
3. Step-by-step walkthrough of the technique
4. Common mistakes and how to avoid them
5. A short summary of key takeaways

Include relevant assembly snippets, Python exploit code, or WinDbg commands \
where they genuinely aid understanding. All code examples should be realistic \
and directly applicable to OSED-style exploitation."""

    if augment_context:
        base += f"""

--- ADDITIONAL CONTEXT ---
The following material has been provided to augment this lesson. \
Incorporate relevant details, prioritising this content over your \
general knowledge where they conflict:

{augment_context}
--- END CONTEXT ---"""

    return base