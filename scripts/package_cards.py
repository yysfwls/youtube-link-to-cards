#!/usr/bin/env python3
"""Package numbered card images and a lightweight HTML preview into a ZIP."""

from __future__ import annotations

import argparse
import html
import zipfile
from pathlib import Path


IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument(
        "--overwrite-preview",
        action="store_true",
        help="Overwrite an existing index.html in --input-dir with the default preview.",
    )
    args = parser.parse_args()

    source = args.input_dir.resolve()
    if not source.is_dir():
        raise SystemExit(f"Input directory does not exist: {source}")

    images = sorted(
        p for p in source.iterdir()
        if p.is_file()
        and p.suffix.lower() in IMAGE_EXTENSIONS
        and len(p.name) >= 4
        and p.name[:2].isdigit()
        and p.name[2] == "-"
    )
    if not images:
        raise SystemExit(f"No card images found in: {source}")

    title = source.name.replace("-", " ").replace("_", " ").title()
    cards = "\n".join(
        f'<figure><img src="{html.escape(p.name)}" alt="{html.escape(p.stem)}">'
        f"<figcaption>{html.escape(p.stem)}</figcaption></figure>"
        for p in images
    )
    preview = f"""<!doctype html>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title>
<style>body{{font-family:system-ui,sans-serif;max-width:1100px;margin:2rem auto;padding:0 1rem;background:#f5f5f0;color:#171717}}.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:1rem}}figure{{margin:0;background:white;padding:.6rem;border-radius:12px;box-shadow:0 2px 12px #0001}}img{{display:block;width:100%;height:auto;border-radius:8px}}figcaption{{padding:.5rem .2rem;font-size:.9rem}}</style>
<h1>{html.escape(title)}</h1><div class="grid">{cards}</div>
"""

    preview_path = source / "index.html"
    if args.overwrite_preview or not preview_path.exists():
        preview_path.write_text(preview, encoding="utf-8")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(args.output, "w", compression=zipfile.ZIP_DEFLATED) as bundle:
        for image in images:
            bundle.write(image, image.name)
        for extra_name in ("index.html", "summary.md", "structure.md"):
            extra = source / extra_name
            if extra.is_file():
                bundle.write(extra, extra.name)

    print(f"Packaged {len(images)} images: {args.output.resolve()}")


if __name__ == "__main__":
    main()
