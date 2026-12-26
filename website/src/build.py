"""Put page.html and its pictures together into ../index.html, with the white paper beside it. Nothing is loaded from elsewhere."""
import base64
import pathlib
import re
import shutil

here = pathlib.Path(__file__).parent
kinds = {".svg": "image/svg+xml", ".webp": "image/webp", ".woff": "font/woff"}


def inline(match):
    path = here / match[1]
    return f"data:{kinds[path.suffix]};base64," + base64.b64encode(path.read_bytes()).decode()


page = re.sub(r"\{\{([\w.-]+)\}\}", inline, (here / "page.html").read_text(encoding="utf-8"))
(here.parent / "index.html").write_text(page, encoding="utf-8", newline="\n")
shutil.copyfile(here.parent.parent / "docs/Qilvano-whitepaper.pdf", here.parent / "Qilvano-whitepaper.pdf")
print(f"index.html: {len(page) // 1024} KB")
