from __future__ import annotations

"""
Prompt loading utilities.

We keep prompts in text files so that hackathon-time changes are fast:
- switch domain tone (FSSAI vs generic)
- enforce stricter citation format
- change output format (bullets vs JSON/YAML)

This avoids modifying code while iterating on requirements.
"""

from pathlib import Path

from langchain_core.prompts import ChatPromptTemplate


def load_prompt_template(path: str) -> ChatPromptTemplate:
    """
    Load a 2-message chat prompt from a file.

    File convention:
    - One line starting with `SYSTEM:` defines the system instruction.
    - The rest of the file is the human template; it can include `{question}` and `{context}`.
    """
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"Prompt file not found: {path}")
    text = p.read_text(encoding="utf-8")
    # Convention:
    # - First line starting with "SYSTEM:" defines system message.
    # - Remaining content is the human template (supports {question}, {context}).
    lines = [ln.rstrip("\n") for ln in text.splitlines()]
    system = ""
    body_lines: list[str] = []
    for ln in lines:
        if not system and ln.startswith("SYSTEM:"):
            system = ln[len("SYSTEM:") :].strip()
            continue
        body_lines.append(ln)
    body = "\n".join(body_lines).strip()
    if not system:
        raise ValueError(f"Prompt file missing SYSTEM: line: {path}")
    if not body:
        raise ValueError(f"Prompt file missing body template: {path}")
    return ChatPromptTemplate.from_messages([("system", system), ("human", body)])

