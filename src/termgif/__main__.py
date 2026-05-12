"""Support ``python -m termgif`` invocation."""

from termgif.cli import main

if __name__ == "__main__":
    import sys
    sys.exit(main())