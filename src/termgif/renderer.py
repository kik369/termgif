"""Pillow-based terminal frame renderer and ffmpeg GIF assembler."""

from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from PIL import Image, ImageDraw, ImageFont

from termgif.config import TermGifConfig
from termgif.parser import parse_markdown_script

# ── Colour helpers ──────────────────────────────────────────────────────────


def _hex_to_rgb(hex_color: str) -> Tuple[int, int, int]:
    """Convert a hex colour string to an (R, G, B) tuple.

    Args:
        hex_color: Hex colour string, e.g. ``"#FF00FF"`` or ``"#F0F"``.

    Returns:
        Tuple of (red, green, blue) integers in 0-255 range.
    """
    h = hex_color.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


# ── Font loading ────────────────────────────────────────────────────────────


def _load_font(cfg: TermGifConfig) -> ImageFont.FreeTypeFont:
    """Load a monospace TrueType font at the configured size.

    Falls back to the default Pillow bitmap font if the requested
    font is not available on the system.

    Args:
        cfg: Rendering configuration.

    Returns:
        A Pillow ``FreeTypeFont`` or the default bitmap font.
    """
    try:
        return ImageFont.truetype(cfg.font_name, cfg.font_size * cfg.scale)
    except (OSError, IOError):
        try:
            return ImageFont.load_default()
        except Exception:
            return ImageFont.load_default()


# ── Per-frame rendering ─────────────────────────────────────────────────────


def _render_frame(
    cfg: TermGifConfig,
    lines: List[Tuple[str, str]],
    font: ImageFont.FreeTypeFont,
    title: str = "termgif",
) -> Image.Image:
    """Render a single terminal frame as a Pillow Image.

    Args:
        cfg: Rendering configuration.
        lines: List of ``(content, style_tag)`` tuples to render.
        font: Loaded Pillow font to use.
        title: Title displayed in the title bar.

    Returns:
        A Pillow ``Image`` of the rendered terminal frame.
    """
    cw = cfg.char_width
    ch = cfg.char_height
    pad = cfg.padding

    canvas = Image.new(
        "RGB",
        (cfg.canvas_width, cfg.canvas_height),
        _hex_to_rgb(cfg.bg_color),
    )
    draw = ImageDraw.Draw(canvas)

    # ── Title bar ──
    title_bar_h = ch + pad
    draw.rectangle(
        [(0, 0), (cfg.canvas_width, title_bar_h)],
        fill=_hex_to_rgb(cfg.TITLE_BG),
    )
    draw.text(
        (pad, pad // 2),
        f"  {title}  —  {cfg.cols}x{cfg.rows}",
        fill=_hex_to_rgb(cfg.fg_color),
        font=font,
    )

    # ── Terminal dots (traffic lights) ──
    dot_r = pad // 6
    for i, color in enumerate(("#FF5F57", "#FFBD2E", "#28C840")):
        cx = cfg.canvas_width - pad + i * (dot_r * 4)
        cy = title_bar_h // 2
        draw.ellipse(
            [(cx - dot_r, cy - dot_r), (cx + dot_r, cy + dot_r)],
            fill=_hex_to_rgb(color),
        )

    # ── Lines ──
    y_offset = title_bar_h + pad
    row = 0

    style_map = {
        "prompt": cfg.PROMPT_COLOR,
        "heading": cfg.HEADING_COLOR,
        "code": cfg.CODE_COLOR,
        "output": cfg.OUTPUT_COLOR,
        "text": cfg.fg_color,
    }

    for content, style_tag in lines:
        if row >= cfg.rows:
            break

        color_hex = style_map.get(style_tag, cfg.fg_color)
        x = pad

        # Draw prompt prefix
        if style_tag == "prompt":
            prefix = "$ "
            draw.text(
                (x, y_offset),
                prefix,
                fill=_hex_to_rgb(cfg.PROMPT_COLOR),
                font=font,
            )
            x += len(prefix) * cw

        # Draw heading prefix
        if style_tag == "heading":
            prefix = "# "
            draw.text(
                (x, y_offset),
                prefix,
                fill=_hex_to_rgb(cfg.HEADING_COLOR),
                font=font,
            )
            x += len(prefix) * cw

        # Draw content
        draw.text((x, y_offset), content, fill=_hex_to_rgb(color_hex), font=font)

        y_offset += ch
        row += 1

    return canvas


# ── Public API ──────────────────────────────────────────────────────────────


def render_frames(
    script_path: str | Path,
    cfg: Optional[TermGifConfig] = None,
) -> List[Image.Image]:
    """Parse a markdown script and render all frames as Pillow images.

    Args:
        script_path: Path to the markdown script file.
        cfg: Optional rendering configuration. A default is created
            if omitted.

    Returns:
        A list of Pillow ``Image`` objects, one per frame.
    """
    if cfg is None:
        cfg = TermGifConfig()

    frames_data = parse_markdown_script(script_path)
    font = _load_font(cfg)

    images: List[Image.Image] = []
    for i, frame_data in enumerate(frames_data):
        img = _render_frame(cfg, frame_data["lines"], font, title=f"termgif — frame {i + 1}")
        images.append(img)

    return images


def save_frames(
    images: List[Image.Image],
    cfg: Optional[TermGifConfig] = None,
) -> List[Path]:
    """Save rendered frames as PNG files to the output directory.

    Args:
        images: List of Pillow ``Image`` objects to save.
        cfg: Optional rendering configuration. A default is created
            if omitted.

    Returns:
        List of ``Path`` objects pointing to the saved PNG files.
    """
    if cfg is None:
        cfg = TermGifConfig()

    out_dir = Path(cfg.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    paths: List[Path] = []
    for i, img in enumerate(images):
        path = out_dir / f"frame_{i:04d}.png"
        img.save(path)
        paths.append(path)

    return paths


def assemble_gif(
    images: List[Image.Image],
    cfg: Optional[TermGifConfig] = None,
    *,
    ffmpeg_path: str = "ffmpeg",
) -> Path:
    """Assemble a list of frame images into an animated GIF via ffmpeg.

    Frames are first saved as temporary PNG files, then ffmpeg is
    invoked to produce a palette-optimised GIF. The temporary files
    are cleaned up on completion.

    Args:
        images: List of Pillow ``Image`` objects to assemble.
        cfg: Optional rendering configuration. A default is created
            if omitted.
        ffmpeg_path: Path or name of the ffmpeg binary.

    Returns:
        ``Path`` to the generated GIF file.

    Raises:
        RuntimeError: If ffmpeg is not found or returns a non-zero
            exit code.
        FileNotFoundError: If the ffmpeg binary cannot be located.
    """
    if cfg is None:
        cfg = TermGifConfig()

    out_path = Path(cfg.output_dir) / cfg.output_name
    out_path.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="termgif_") as tmpdir:
        # Save frames as PNGs
        tmp_paths: List[Path] = []
        for i, img in enumerate(images):
            p = Path(tmpdir) / f"frame_{i:04d}.png"
            img.save(p)
            tmp_paths.append(p)

        # Generate colour palette
        palette_path = Path(tmpdir) / "palette.png"
        palette_cmd = [
            ffmpeg_path,
            "-y",
            "-i",
            str(tmp_paths[0]),
            "-vf",
            f"palettegen=stats_mode=diff",
            str(palette_path),
        ]
        result = subprocess.run(
            palette_cmd,
            capture_output=True,
            text=True,
            timeout=120,
        )
        if result.returncode != 0:
            raise RuntimeError(
                f"ffmpeg palette generation failed:\n{result.stderr}"
            )

        # Build GIF with palette
        fps = 1000.0 / max(cfg.frame_delay, 10)
        gif_cmd = [
            ffmpeg_path,
            "-y",
            "-framerate",
            str(fps),
            "-i",
            str(Path(tmpdir) / "frame_%04d.png"),
            "-i",
            str(palette_path),
            "-lavfi",
            f"paletteuse=dither=bayer:bayer_scale=5",
            "-loop",
            str(cfg.loop_count),
            str(out_path),
        ]
        result = subprocess.run(
            gif_cmd,
            capture_output=True,
            text=True,
            timeout=300,
        )
        if result.returncode != 0:
            raise RuntimeError(
                f"ffmpeg GIF assembly failed:\n{result.stderr}"
            )

    return out_path


def render_and_assemble(
    script_path: str | Path,
    cfg: Optional[TermGifConfig] = None,
) -> Path:
    """Full pipeline: parse, render, save frames, and assemble GIF.

    This is a convenience function that runs the complete workflow
    in a single call.

    Args:
        script_path: Path to the markdown script file.
        cfg: Optional rendering configuration.

    Returns:
        ``Path`` to the final animated GIF file.
    """
    images = render_frames(script_path, cfg)
    save_frames(images, cfg)
    gif_path = assemble_gif(images, cfg)
    return gif_path