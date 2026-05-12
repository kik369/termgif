"""Tests for termgif."""

from __future__ import annotations

import tempfile
from pathlib import Path

import pytest

from termgif import TermGifConfig, parse_markdown_script
from termgif.renderer import render_frames


# ── Helpers ─────────────────────────────────────────────────────────────────


def _make_script(content: str) -> Path:
    """Write content to a temporary markdown file and return its path."""
    tmp = tempfile.NamedTemporaryFile(
        mode="w",
        suffix=".md",
        delete=False,
    )
    tmp.write(content)
    tmp.close()
    return Path(tmp.name)


# ── Config tests ────────────────────────────────────────────────────────────


class TestTermGifConfig:
    def test_default_config(self) -> None:
        cfg = TermGifConfig()
        assert cfg.cols is not None
        assert cfg.rows is not None
        assert cfg.font_name == "Courier New"
        assert cfg.font_size == 16
        assert cfg.fg_color == "#00FF00"
        assert cfg.bg_color == "#1A1A2E"
        assert cfg.frame_delay == 150
        assert cfg.loop_count == 0
        assert cfg.scale == 2

    def test_custom_config(self) -> None:
        cfg = TermGifConfig(
            cols=80,
            rows=24,
            font_name="Fira Code",
            font_size=14,
            fg_color="#FFFFFF",
            bg_color="#000000",
            frame_delay=200,
            loop_count=1,
            scale=1,
        )
        assert cfg.cols == 80
        assert cfg.rows == 24
        assert cfg.font_name == "Fira Code"
        assert cfg.font_size == 14
        assert cfg.frame_delay == 200

    def test_canvas_dimensions(self) -> None:
        cfg = TermGifConfig(cols=80, rows=24, font_size=16, scale=2, padding=20)
        assert cfg.char_width == 16 * 2 * 3 // 5  # 19 px
        assert cfg.char_height == 32  # 16 * 2
        assert cfg.canvas_width > 80 * cfg.char_width
        assert cfg.canvas_height > 24 * cfg.char_height


# ── Parser tests ────────────────────────────────────────────────────────────


class TestParseMarkdownScript:
    def test_single_frame(self) -> None:
        content = "$ echo hello\n> hello"
        path = _make_script(content)
        frames = parse_markdown_script(path)
        assert len(frames) == 1
        assert len(frames[0]["lines"]) == 2
        assert frames[0]["lines"][0] == ("echo hello", "prompt")
        assert frames[0]["lines"][1] == ("hello", "output")

    def test_multiple_frames(self) -> None:
        content = "$ echo one\n> one\n---\n$ echo two\n> two\n---\n$ echo three\n> three"
        path = _make_script(content)
        frames = parse_markdown_script(path)
        assert len(frames) == 3
        for f in frames:
            assert len(f["lines"]) == 2

    def test_headings_and_code(self) -> None:
        content = "# My Demo\n$ ./run.sh\n```\nimport sys\nprint(\"ok\")\n```\n> done"
        path = _make_script(content)
        frames = parse_markdown_script(path)
        assert len(frames) == 1
        tags = [t for _, t in frames[0]["lines"]]
        assert tags == ["heading", "prompt", "code", "code", "output"]

    def test_delay_override(self) -> None:
        content = "@delay 500\n$ slow\n---\n@delay 1000\n$ slower"
        path = _make_script(content)
        frames = parse_markdown_script(path)
        assert frames[0].get("delay") == 500
        assert frames[1].get("delay") == 1000

    def test_comments_ignored(self) -> None:
        content = "!-- this is a comment\n$ visible"
        path = _make_script(content)
        frames = parse_markdown_script(path)
        assert len(frames) == 1
        assert frames[0]["lines"][0] == ("visible", "prompt")

    def test_no_frames_raises(self) -> None:
        path = _make_script("")
        with pytest.raises(ValueError, match="No frames"):
            parse_markdown_script(path)

    def test_file_not_found(self) -> None:
        with pytest.raises(FileNotFoundError):
            parse_markdown_script("/nonexistent/script.md")


# ── Renderer tests ──────────────────────────────────────────────────────────


class TestRenderer:
    def test_render_single_frame(self) -> None:
        cfg = TermGifConfig(cols=40, rows=10, scale=1)
        content = "# Test\n$ command\n> output"
        path = _make_script(content)
        images = render_frames(path, cfg)
        assert len(images) == 1
        img = images[0]
        assert img.width > 0
        assert img.height > 0
        assert img.mode == "RGB"

    def test_render_multiple_frames(self) -> None:
        cfg = TermGifConfig(cols=40, rows=10, scale=1)
        content = "$ a\n---\n$ b\n---\n$ c"
        path = _make_script(content)
        images = render_frames(path, cfg)
        assert len(images) == 3
        assert images[0].size == images[1].size

    def test_render_handles_empty_lines(self) -> None:
        cfg = TermGifConfig(cols=40, rows=10, scale=1)
        content = "$ empty\n> \n> trailing"
        path = _make_script(content)
        images = render_frames(path, cfg)
        assert len(images) == 1

    def test_custom_font_fallback(self) -> None:
        """Should not crash with a non-existent font name."""
        cfg = TermGifConfig(
            cols=40, rows=5, scale=1, font_name="NonExistentFontXYZ"
        )
        content = "$ hello"
        path = _make_script(content)
        images = render_frames(path, cfg)
        assert len(images) == 1