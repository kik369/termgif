"""termgif — generate terminal-based ASCII art animated GIFs for GitHub projects."""

__version__ = "0.1.0"
__author__ = "termgif contributors"
__all__ = ["TermGifConfig", "parse_markdown_script", "render_frames", "assemble_gif"]

from termgif.config import TermGifConfig
from termgif.parser import parse_markdown_script
from termgif.renderer import render_frames, assemble_gif
