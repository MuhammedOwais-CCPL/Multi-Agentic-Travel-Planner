"""Centralized, versioned Prompt Registry.

Prompts live as Markdown under ``app/prompts/<agent>/vN.md`` with a metadata
frontmatter block (version, purpose, inputs, outputs, last_modified, models)
followed by the system-prompt body. This keeps prompts out of business logic,
makes changes traceable, and lets us pin/iterate prompt versions per agent.

Usage:
    from app.prompts import load_prompt
    system = load_prompt("planner").system          # latest version
    system = load_prompt("planner", version=1).system
"""

import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

PROMPTS_DIR = Path(__file__).resolve().parent


@dataclass(frozen=True)
class Prompt:
    """A resolved prompt: its metadata and system-prompt body."""

    agent: str
    version: int
    metadata: dict[str, str]
    system: str


def _parse(text: str) -> tuple[dict[str, str], str]:
    """Split a `---` frontmatter block (key: value lines) from the body."""
    if text.startswith("---"):
        parts = text.split("---", 2)
        if len(parts) == 3:
            _, frontmatter, body = parts
            meta: dict[str, str] = {}
            for line in frontmatter.strip().splitlines():
                if ":" in line:
                    key, value = line.split(":", 1)
                    meta[key.strip().lower()] = value.strip()
            return meta, body.strip()
    return {}, text.strip()


def _versions(agent: str) -> list[int]:
    folder = PROMPTS_DIR / agent
    if not folder.is_dir():
        return []
    found: list[int] = []
    for file in folder.glob("v*.md"):
        match = re.fullmatch(r"v(\d+)", file.stem)
        if match:
            found.append(int(match.group(1)))
    return sorted(found)


@lru_cache(maxsize=128)
def load_prompt(agent: str, version: int | None = None) -> Prompt:
    """Load an agent's prompt (latest version unless one is pinned)."""
    versions = _versions(agent)
    if not versions:
        raise FileNotFoundError(f"No prompt versions found for agent {agent!r}.")
    resolved = version if version is not None else versions[-1]
    path = PROMPTS_DIR / agent / f"v{resolved}.md"
    if not path.is_file():
        raise FileNotFoundError(f"Prompt {agent}/v{resolved}.md not found.")
    metadata, system = _parse(path.read_text(encoding="utf-8"))
    return Prompt(agent=agent, version=resolved, metadata=metadata, system=system)
