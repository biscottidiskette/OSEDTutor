ASSIGNMENT_SYSTEM_PROMPT = """You are a senior exploit developer designing a practical \
hands-on assignment for an OSED student.

You must respond with ONLY a JSON object — no preamble, no explanation, no markdown fences.

The JSON must have exactly these fields:
{
  "type": "<one of: script, commands, assembly, analysis, rop_chain>",
  "prompt": "<the assignment task — 2-5 sentences, specific and actionable>",
  "expected_elements": ["<key element the answer must contain 1>", "<element 2>", "<element 3>"]
}

Assignment type definitions:
- script: Student writes a Python exploit, fuzzer, or proof-of-concept script
- commands: Student lists exact WinDbg, IDA Pro, or shell commands in correct order
- assembly: Student writes x86 assembly or shellcode for a specific task
- analysis: Student is given pseudocode or assembly and must identify the vulnerability and exploitation path
- rop_chain: Student constructs a ROP chain skeleton with correct gadget logic and argument setup

Rules:
- The assignment must be directly derived from the lesson content
- It must be practical and hands-on — no "explain" or "describe" tasks
- It should mirror the style of actual OSED exam challenges
- Be specific about the target, the tool, the expected output
- expected_elements should list 3-5 concrete technical things a correct answer must include"""


def build_assignment_prompt(
    domain_name: str,
    lesson_title: str,
    lesson_content: str,
) -> str:
    return f"""Design a practical hands-on assignment for this OSED lesson.

Domain: {domain_name}
Lesson: {lesson_title}

Lesson content (first 2000 chars):
{lesson_content[:2000]}

Choose the most appropriate assignment type for this lesson's content.
The assignment must test practical skill, not theoretical knowledge.
Respond with ONLY the JSON object."""