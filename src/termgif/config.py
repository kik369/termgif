"""Configuration dataclass for termgif rendering."""

from __future__ import annotations

import shutil
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional, Tuple


@dataclass
class TermGifConfig:
    """Configuration for termgif rendering pipeline.

    Controls all visual and timing aspects of the generated GIF
    including terminal size simulation, color theme, font choice,
    and animation timing.

    Attributes:
        cols: Number of terminal columns (auto-detected if None).
        rows: Number of terminal rows (auto-detected if None).
        font_name: Name of the monospace font to use.
        font_size: Font size in points.
        fg_color: Foreground (text) color as hex string.
        bg_color: Background color as hex string.
        frame_delay: Delay between frames in milliseconds.
        loop_count: Number of times to loop the GIF (0 = infinite).
        output_dir: Directory to write frame PNGs and final GIF.
        output_name: Basename for the output GIF file.
        scale: Scale factor for crispness on HiDPI screens.
        padding: Padding in pixels around the terminal area.
    """

    cols: Optional[int] = None
    rows: Optional[int] = None
    font_name: str = "Courier New"
    font_size: int = 16
    fg_color: str = "#00FF00"
    bg_color: str = "#1A1A2E"
    frame_delay: int = 150
    loop_count: int = 0
    output_dir: str = "."
    output_name: str = "termgif_output.gif"
    scale: int = 2
    padding: int = 20

    TITLE_BG: str = "#16213E"
    CURSOR_COLOR: str = "#00FF00"
    PROMPT_COLOR: str = "#FFD700"
    HEADING_COLOR: str = "#00BFFF"
    CODE_COLOR: str = "#98FB98"
    OUTPUT_COLOR: str = "#CCCCCC"
    ACCENT_COLOR: str = "#FF6B6B"

    def __post_init__(self) -> None:
        """Auto-detect terminal dimensions when cols or rows is None."""
        if self.cols is None or self.rows is None:
            detected = self._detect_terminal_size()
            if self.cols is None:
                self.cols = detected[0]
            if self.rows is None:
                self.rows = detected[1]

    @staticmethod
    def _detect_terminal_size() -> Tuple[int, int]:
        """Detect current terminal width and height.

        Falls back to 80x24 if detection fails.

        Returns:
            Tuple of (columns, rows).
        """
        try:
            size = shutil.get_terminal_size()
            return (size.columns, size.lines)
        except Exception:
            return (80, 24)

    @property
    def output_path(self) -> Path:
        """Resolve the full output path for the GIF."""
        return Path(self.output_dir) / self.output_name

    @property
    def canvas_width(self) -> int:
        """Total canvas width in pixels including padding."""
        char_w = self.font_size * self.scale * 3 // 5
        return self.cols * char_w + self.padding * 2

    @property
    def canvas_height(self) -> int:
        """Total canvas height in pixels including padding and title bar."""
        char_h = self.font_size * self.scale
        title_bar = char_h + self.padding
        return self.rows * char_h + self.padding * 3 + title_bar

    @property
    def char_width(self) -> int:
        """Width of a single character in pixels."""
        return self.font_size * self.scale * 3 // 5

    @property
    def char_height(self) -> int:
        """Height of a single character in pixels."""
        return self.font_size * self.scale
