"""Command-line interface for termgif."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import List, Optional, Sequence

from termgif import __version__
from termgif.config import TermGifConfig
from termgif.renderer import assemble_gif, render_frames, save_frames


def build_parser() -> argparse.ArgumentParser:
    """Build and return the argument parser for the termgif CLI.

    Returns:
        A configured ``ArgumentParser`` instance.
    """
    parser = argparse.ArgumentParser(
        prog="termgif",
        description=(
            "Generate terminal-based ASCII art animated GIFs from "
            "markdown scripts for your GitHub projects."
        ),
        epilog=(
            "Example:\n"
            "  termgif script.md -o demo.gif --cols 80 --rows 24\n"
            "  termgif script.md --font 'Fira Code' --font-size 14 --fg '#FFFFFF' --bg '#0D1117'\n"
            "  termgif script.md --delay 200 --frames-only\n"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    # Positional
    parser.add_argument(
        "script",
        type=str,
        help="Path to the markdown script file describing frames.",
    )

    # Output
    parser.add_argument(
        "-o", "--output",
        type=str,
        default=None,
        help="Output GIF filename (default: termgif_output.gif).",
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default=None,
        help="Directory for output files (default: current directory).",
    )

    # Terminal dimensions
    parser.add_argument(
        "--cols",
        type=int,
        default=None,
        help="Number of terminal columns (auto-detect if omitted).",
    )
    parser.add_argument(
        "--rows",
        type=int,
        default=None,
        help="Number of terminal rows (auto-detect if omitted).",
    )

    # Typography
    parser.add_argument(
        "--font",
        type=str,
        default=None,
        help="Monospace font name (e.g. 'Courier New', 'Fira Code').",
    )
    parser.add_argument(
        "--font-size",
        type=int,
        default=None,
        help="Font size in points (default: 16).",
    )

    # Colours
    parser.add_argument(
        "--fg",
        type=str,
        default=None,
        help="Foreground text colour as hex (default: #00FF00).",
    )
    parser.add_argument(
        "--bg",
        type=str,
        default=None,
        help="Background colour as hex (default: #1A1A2E).",
    )

    # Timing
    parser.add_argument(
        "--delay",
        type=int,
        default=None,
        help="Frame delay in milliseconds (default: 150).",
    )
    parser.add_argument(
        "--loop",
        type=int,
        default=None,
        help="Loop count (0 = infinite, default: 0).",
    )

    # Scale
    parser.add_argument(
        "--scale",
        type=int,
        default=None,
        help="Render scale factor for HiDPI (default: 2).",
    )

    # Mode flags
    parser.add_argument(
        "--frames-only",
        action="store_true",
        help="Only render and save PNG frames, do not assemble GIF.",
    )
    parser.add_argument(
        "--list-fonts",
        action="store_true",
        help="List available system fonts and exit.",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"termgif v{__version__}",
    )

    return parser


def list_system_fonts() -> None:
    """Print a list of available TrueType font names on this system."""
    import subprocess

    # Try fc-list (Linux/macOS)
    try:
        result = subprocess.run(
            ["fc-list", "--format=%{family}\n"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        if result.returncode == 0:
            families: List[str] = []
            for line in result.stdout.strip().split("\n"):
                for name in line.split(","):
                    name = name.strip()
                    if name and name not in families:
                        families.append(name)
            for name in sorted(families):
                print(name)
            return
    except (FileNotFoundError, subprocess.TimeoutExpired):
        pass

    # Fallback: check common dirs
    print("Could not list system fonts. Install fontconfig or check:")
    print("  /usr/share/fonts")
    print("  /usr/local/share/fonts")


def main(argv: Optional[Sequence[str]] = None) -> int:
    """Main entry point for the termgif CLI.

    Args:
        argv: Command-line argument list. Defaults to ``sys.argv[1:]``.

    Returns:
        Exit code (0 on success, 1 on error).
    """
    parser = build_parser()
    args = parser.parse_args(argv)

    # --list-fonts
    if args.list_fonts:
        list_system_fonts()
        return 0

    # Validate script file
    script_path = Path(args.script)
    if not script_path.exists():
        print(f"Error: script file not found: {script_path}", file=sys.stderr)
        return 1

    # Build config from CLI overrides + defaults
    kwargs: dict = {}
    if args.cols is not None:
        kwargs["cols"] = args.cols
    if args.rows is not None:
        kwargs["rows"] = args.rows
    if args.font is not None:
        kwargs["font_name"] = args.font
    if args.font_size is not None:
        kwargs["font_size"] = args.font_size
    if args.fg is not None:
        kwargs["fg_color"] = args.fg
    if args.bg is not None:
        kwargs["bg_color"] = args.bg
    if args.delay is not None:
        kwargs["frame_delay"] = args.delay
    if args.loop is not None:
        kwargs["loop_count"] = args.loop
    if args.scale is not None:
        kwargs["scale"] = args.scale
    if args.output_dir is not None:
        kwargs["output_dir"] = args.output_dir
    if args.output is not None:
        kwargs["output_name"] = args.output

    cfg = TermGifConfig(**kwargs)

    print(f"📟 termgif v{__version__}")
    print(f"   Script:  {script_path}")
    print(f"   Cols:    {cfg.cols}")
    print(f"   Rows:    {cfg.rows}")
    print(f"   Font:    {cfg.font_name} @ {cfg.font_size}pt")
    print(f"   Colors:  {cfg.fg_color} on {cfg.bg_color}")
    print(f"   Delay:   {cfg.frame_delay}ms")
    print(f"   Scale:   {cfg.scale}x")
    print(f"   Output:  {cfg.output_path}")
    print()

    try:
        images = render_frames(script_path, cfg)
        print(f"✅ Rendered {len(images)} frame(s)")

        save_frames(images, cfg)
        print(f"💾 Frames saved to {Path(cfg.output_dir).resolve()}")

        if not args.frames_only:
            gif_path = assemble_gif(images, cfg)
            print(f"🎬 GIF assembled: {gif_path.resolve()}")
        else:
            print("📁 Frames-only mode — GIF not assembled.")

        return 0

    except FileNotFoundError as e:
        print(f"❌ {e}", file=sys.stderr)
        return 1
    except RuntimeError as e:
        print(f"❌ {e}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"❌ Unexpected error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())