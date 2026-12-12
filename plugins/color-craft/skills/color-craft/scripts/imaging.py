"""write an svg, or render it to png when the path ends in .png."""
import os
import shutil
import subprocess
import sys
import tempfile

RSVG = "rsvg-convert"


def render_png(svg_text, path):
    if shutil.which(RSVG):
        with tempfile.NamedTemporaryFile("w", suffix=".svg", delete=False, encoding="utf-8") as handle:
            handle.write(svg_text)
        try:
            subprocess.run([RSVG, "-o", path, handle.name], check=True)
        finally:
            os.unlink(handle.name)
        return True
    try:
        import cairosvg
    except ImportError:
        return False
    cairosvg.svg2png(bytestring=svg_text.encode("utf-8"), write_to=path)
    return True


def save(svg_text, path):
    """returns the path actually written; falls back to .svg when no png renderer exists."""
    if path.lower().endswith(".png") and render_png(svg_text, path):
        return path
    if path.lower().endswith(".png"):
        path = path[:-4] + ".svg"
        print("no png renderer found (rsvg-convert or cairosvg); wrote svg instead", file=sys.stderr)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(svg_text)
    return path
