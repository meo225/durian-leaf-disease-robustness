"""Test slide: index.html phải khớp với mã tạo ra nó, và mọi file được nhắc tới đều có trong repo."""

import re
import sys
from pathlib import Path

SLIDES = Path(__file__).resolve().parents[1] / "slides"
sys.path.insert(0, str(SLIDES))

import so_do
import tao_slide

PAGE = (SLIDES / "index.html").read_text(encoding="utf-8")


def test_index_is_up_to_date():
    assert PAGE == tao_slide.build(), "Chạy lại: python slides/tao_slide.py"


def test_exported_diagrams_are_up_to_date():
    for name, draw in so_do.SO_DO.items():
        assert (SLIDES / f"assets/so-do/{name}.svg").read_text(encoding="utf-8") == so_do.embed(draw()), "Chạy lại: python slides/so_do.py"


def test_every_referenced_file_exists():
    files = set(re.findall(r'(?:src|href)="((?:assets/|style|deck)[^"]+)"', PAGE)) | set(re.findall(r"url\((assets/[^)]+)\)", (SLIDES / "style.css").read_text(encoding="utf-8")))
    files |= {f"assets/giua-ky/{int(page):02d}.png" for pages in re.findall(r'data-old="([\d,]*)"', PAGE) for page in filter(None, pages.split(","))}
    assert files and not [name for name in files if not (SLIDES / name).is_file()]


def test_every_slide_has_speaker_notes():
    notes = re.findall(r'<aside class="notes">(.*?)</aside>', PAGE, re.S)
    assert len(notes) == len(tao_slide.SLIDES) and all(notes)
