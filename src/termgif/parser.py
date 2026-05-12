"""Markdown script parser for termgif.

The input markdown file describes a terminal recording as a series of
frames. Each frame is separated by a ``---`` horizontal rule. Inside a
frame, the content is rendered as terminal output with special markers.

Special markers:
  - ``$ command``  — a command prompt line (styled with prompt color)
  - ``# Heading``  — rendered as a heading line
  - ``> output``   — simulated command output line
  - ``! comment``  — a non-rendered comment (ignored)
  - `` ```...``` `` — code blocks rendered in code color
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Dict, List, Optional, Tuple


def parse_markdown_script(path: str | Path) -> List[Dict]:
    """Parse a markdown script file into a sequence of frames.

    Args:
        path: Path to the markdown file describing the terminal recording.

    Returns:
        A list of frames, where each frame is a dict with keys:
            - ``lines``: list of ``(content, style_tag)`` tuples.
            - ``delay``: optional per-frame delay override in ms.

    The style_tag is one of: ``prompt``, ``heading``, ``code``,
    ``output``, ``comment``, or ``text``.

    Raises:
        FileNotFoundError: If the markdown file does not exist.
        ValueError: If no frames are found in the file.
    """
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Script file not found: {path}")

    raw = path.read_text(encoding="utf-8")

    # Split on markdown horizontal rules (---, ***, ___).
    raw_frames = re.split(r"\n\s*-{3,}\s*\n", raw)
    raw_frames = [f.strip() for f in raw_frames if f.strip()]

    if not raw_frames:
        raise ValueError(f"No frames found in {path}")

    frames: List[Dict] = []
    for block in raw_frames:
        lines: List[Tuple[str, str]] = []
        delay: Optional[int] = None
        in_code_block = False

        for line in block.split("\n"):
            stripped = line.strip()

            # Delay override marker
            if stripped.startswith("@delay "):
                try:
                    delay = int(stripped.split()[1])
                except (IndexError, ValueError):
                    pass
                continue

            # Code block fence toggle
            if stripped.startswith("```"):
                in_code_block = not in_code_block
                continue

            if in_code_block:
                lines.append((line, "code"))
                continue

            # Comment lines — skip
            if stripped.startswith("!") and not stripped.startswith("!"):
                continue

            if stripped.startswith("$ "):
                lines.append((stripped[2:], "prompt"))
            elif stripped.startswith("# "):
                lines.append((stripped[2:], "heading"))
            elif stripped.startswith("> "):
                lines.append((stripped[2:], "output"))
            elif stripped.startswith("//") or stripped.startswith("!--"):
                continue  # silent comment
            else:
                lines.append((stripped, "text"))

        frame: Dict = {"lines": lines}
        if delay is not None:
            frame["delay"] = delay
        frames.append(frame)

    return frames