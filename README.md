# termgif

**Generate terminal-based ASCII art animated GIFs from markdown scripts.**

Create polished terminal animations for your GitHub READMEs, documentation,
or social media — using nothing but a markdown file.

```
  ┌──────────────────────────────────────────────┐
  │  ● ● ●  termgif — 80x24                      │
  ├──────────────────────────────────────────────┤
  │ $ pip install termgif                         │
  │ $ termgif demo.md -o demo.gif                 │
  │ $ cat demo.md                                 │
  │ ───────────────────────────────────────────── │
  │ # termgif demo                                │
  │ $ echo "Hello, world!"                        │
  │ > Hello, world!                               │
  │ $ ls -la                                      │
  │ > total 42                                    │
  │ > drwxr-xr-x  5 user  staff  160 Jul  4 12:00│
  │ > -rw-r--r--  1 user  staff  1.2K Jul  4 12:00│
  └──────────────────────────────────────────────┘
```

## Features

- **Markdown → GIF** — Write your terminal recording as simple markdown
- **Auto terminal detection** — Adapts to your terminal size or set custom dimensions
- **Custom themes** — Full control over colours, fonts, padding, and scaling
- **HiDPI ready** — Configurable scale factor (default 2×) for crisp retina displays
- **Frame timing** — Per-script or per-frame delay control
- **Fast pipeline** — Pillow rendering + ffmpeg palette-optimised GIF assembly

## Installation

### Requirements

- Python 3.9+
- [Pillow](https://python-pillow.org/) — installed automatically
- [ffmpeg](https://ffmpeg.org/) — must be on your `PATH` (for GIF assembly)

```bash
# Install ffmpeg (Ubuntu/Debian)
sudo apt install ffmpeg

# Install ffmpeg (macOS)
brew install ffmpeg

# Install ffmpeg (Windows via winget)
winget install ffmpeg
```

### Install termgif

```bash
pip install termgif
```

Or install from source:

```bash
git clone https://github.com/yourusername/termgif.git
cd termgif
pip install -e .
```

## Quick Start

### 1. Write a script

Create a markdown file (`demo.md`):

```markdown
# termgif demo
$ echo "Hello, world!"
> Hello, world!
$ pip install termgif
> Collecting termgif...
> Successfully installed termgif-0.1.0
$ termgif demo.md --bg '#0D1117' --fg '#58A6FF'
> ✅ Rendered 4 frame(s)
> 🎬 GIF assembled: termgif_output.gif
```

Each `---` separator creates a new frame. The script above has no
separators so it produces a single-frame static image.

### 2. Multiple frames

```markdown
$ npm create vite@latest my-app -- --template react
> ✔ Choose a template: react
> ✔ Done! Now run:
>   cd my-app
>   npm install
>   npm run dev
---
$ cd my-app
$ npm install
> added 1427 packages in 3s
---
$ npm run dev
>   VITE v6.0.0  ready in 300ms
>   ➜  Local:   http://localhost:5173/
>   ➜  Network: http://192.168.1.5:5173/
```

This produces a 3-frame animation.

### 3. Generate the GIF

```bash
termgif demo.md -o demo.gif
```

## Script Syntax

| Marker             | Style         | Description                        |
|--------------------|---------------|------------------------------------|
| `$ command`        | Prompt        | Command line with `$ ` prefix      |
| `# heading`        | Heading       | Section heading                    |
| `> output`         | Output        | Command output / stdout            |
| `` ```code``` ``   | Code          | Code block (coloured)              |
| `---`              | Frame break   | Separates frames                   |
| `@delay 200`       | Timing        | Per-frame delay override (ms)      |
| `!-- comment`      | Comment       | Ignored during rendering           |

### Per-frame delay

```markdown
@delay 500
$ ./long-task.sh
> Processing...
---
@delay 1000
> Task complete!
```

The `@delay` marker sets the frame duration for that frame only.
The global `--delay` CLI flag applies to all frames that don't
have an explicit `@delay`.

## CLI Usage

```
usage: termgif [-h] [-o OUTPUT] [--output-dir OUTPUT_DIR] [--cols COLS]
               [--rows ROWS] [--font FONT] [--font-size FONT_SIZE]
               [--fg FG] [--bg BG] [--delay DELAY] [--loop LOOP]
               [--scale SCALE] [--frames-only] [--list-fonts] [--version]
               script

positional arguments:
  script                Path to the markdown script file

options:
  -h, --help            Show this help message and exit
  -o, --output OUTPUT   Output GIF filename
  --output-dir DIR      Output directory (default: .)
  --cols COLS           Terminal columns (auto-detect)
  --rows ROWS           Terminal rows (auto-detect)
  --font FONT           Monospace font name
  --font-size SIZE      Font size in points (default: 16)
  --fg FG               Foreground hex colour (default: #00FF00)
  --bg BG               Background hex colour (default: #1A1A2E)
  --delay DELAY         Frame delay in ms (default: 150)
  --loop LOOP           Loop count, 0 = infinite (default: 0)
  --scale SCALE         HiDPI scale factor (default: 2)
  --frames-only         Only save PNG frames, skip GIF assembly
  --list-fonts          List available system fonts and exit
  --version             Show version and exit
```

## Examples

### Classic green-on-black terminal

```bash
termgif script.md --fg '#00FF00' --bg '#0D0208' --font 'Courier New'
```

### GitHub dark theme

```bash
termgif script.md --fg '#C9D1D9' --bg '#0D1117' --font 'SF Mono' --font-size 14
```

### Minimal light theme

```bash
termgif script.md --fg '#24292F' --bg '#FFFFFF' --font 'JetBrains Mono' --scale 1
```

### Wide demo with fast frames

```bash
termgif script.md --cols 100 --rows 30 --delay 80 -o fast-demo.gif
```

### Python package demo (3 frames)

```bash
termgif examples/package-demo.md -o package-demo.gif
```

## Python API

```python
from termgif import TermGifConfig, render_and_assemble

cfg = TermGifConfig(
    cols=80,
    rows=24,
    font_name="Fira Code",
    font_size=14,
    fg_color="#C9D1D9",
    bg_color="#0D1117",
    frame_delay=200,
)

gif_path = render_and_assemble("demo.md", cfg)
print(f"GIF created at {gif_path}")
```

### Low-level pipeline

```python
from termgif import TermGifConfig, render_frames, save_frames, assemble_gif

cfg = TermGifConfig()
images = render_frames("script.md", cfg)
save_frames(images, cfg)
gif_path = assemble_gif(images, cfg)
```

## Project Structure

```
termgif/
├── src/
│   └── termgif/
│       ├── __init__.py     # Package exports, version
│       ├── __main__.py     # python -m support
│       ├── cli.py          # Argument parser & CLI entry point
│       ├── config.py       # TermGifConfig dataclass
│       ├── parser.py       # Markdown script parser
│       └── renderer.py     # Pillow frame renderer + ffmpeg assembly
├── tests/
├── examples/
├── README.md
├── LICENSE
└── pyproject.toml
```

## Development

```bash
git clone https://github.com/yourusername/termgif.git
cd termgif
pip install -e ".[dev]"
pytest
mypy src
ruff check src
```

## License

MIT — see [LICENSE](LICENSE).