"""Minimal Markdown -> .docx builder (pandoc not available).

Supports: # headings, paragraphs, **bold**, *italic*, `code`, ordered and unordered
lists, pipe tables (real Word tables with a repeating header row), fenced code blocks,
and images written as ![alt text](relative/path.png) (alt text is stored on the picture).

Usage: python build_docx.py [manuscript.md ...]   (defaults to ../manuscript.md)
"""
import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

INLINE = re.compile(r"(\*\*.+?\*\*|(?<![\w*])\*[^*\s][^*]*?\*(?![\w*])|`[^`]+`)")


def add_runs(par, text, size=None):
    for part in INLINE.split(text):
        if not part:
            continue
        if part.startswith("**"):
            run = par.add_run(part[2:-2]); run.bold = True
        elif part.startswith("`"):
            run = par.add_run(part[1:-1]); run.font.name = "Consolas"
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            run = par.add_run(part[1:-1]); run.italic = True
        else:
            run = par.add_run(part)
        if size:
            run.font.size = Pt(size)


def split_row(line):
    cells = re.split(r"(?<!\\)\|", line.strip().strip("|"))
    return [c.strip().replace("\\|", "|") for c in cells]


def add_table(doc, rows):
    n = len(rows[0])
    table = doc.add_table(rows=len(rows), cols=n)
    table.style = "Table Grid"
    for i, row in enumerate(rows):
        for j in range(n):
            cell = table.cell(i, j)
            cell.text = ""
            par = cell.paragraphs[0]
            par.paragraph_format.space_after = Pt(0)
            add_runs(par, row[j] if j < len(row) else "", size=8.5)
            if i == 0:
                for run in par.runs:
                    run.bold = True
    head = table.rows[0]._tr.get_or_add_trPr()
    mark = OxmlElement("w:tblHeader"); mark.set(qn("w:val"), "true"); head.append(mark)
    doc.add_paragraph()


def add_page_number(section):
    par = section.footer.paragraphs[0]
    par.alignment = 1
    fld = OxmlElement("w:fldSimple"); fld.set(qn("w:instr"), "PAGE")
    par._p.append(fld)


def build(md_path: Path):
    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = "Calibri"; style.font.size = Pt(11)
    for name in ("Heading 1", "Heading 2", "Heading 3", "Title"):
        doc.styles[name].font.color.rgb = RGBColor(0x1F, 0x2A, 0x44)
    section = doc.sections[0]
    section.page_width, section.page_height = Inches(8.27), Inches(11.69)
    for side in ("left_margin", "right_margin"):
        setattr(section, side, Inches(0.9))
    add_page_number(section)

    lines = md_path.read_text(encoding="utf-8").split("\n")
    i, first_heading = 0, True
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1; continue
        if line.startswith("```"):
            i += 1; block = []
            while i < len(lines) and not lines[i].startswith("```"):
                block.append(lines[i]); i += 1
            par = doc.add_paragraph()
            run = par.add_run("\n".join(block)); run.font.name = "Consolas"; run.font.size = Pt(8.5)
            i += 1; continue
        m = re.match(r"^(#{1,4})\s+(.*)", line)
        if m:
            level = len(m.group(1))
            if level == 1 and first_heading:
                doc.add_heading(m.group(2), 0); first_heading = False
                doc.core_properties.title = m.group(2)[:250]
            else:
                doc.add_heading(m.group(2), max(1, level - 1))
            i += 1; continue
        m = re.match(r"^!\[(.*?)\]\((.*?)\)\s*$", line)
        if m:
            pic = doc.add_picture(str(md_path.parent / m.group(2)), width=Inches(6.3))
            pic._inline.docPr.set("descr", m.group(1))
            i += 1; continue
        if line.lstrip().startswith("|"):
            block = []
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                block.append(lines[i]); i += 1
            rows = [split_row(b) for b in block if not re.match(r"^\s*\|[\s:|-]+\|\s*$", b)]
            add_table(doc, rows); continue
        m = re.match(r"^\s*([-*]|\d+\.)\s+(.*)", line)
        if m:
            if m.group(1) in "-*":
                add_runs(doc.add_paragraph(style="List Bullet"), m.group(2))
            else:  # keep literal numbers so reference numbering cannot drift
                par = doc.add_paragraph()
                par.paragraph_format.left_indent = Inches(0.35)
                par.paragraph_format.first_line_indent = Inches(-0.35)
                add_runs(par, m.group(1) + " " + m.group(2))
            i += 1; continue
        add_runs(doc.add_paragraph(), line)
        i += 1

    doc.core_properties.author = ""
    out = md_path.with_suffix(".docx")
    doc.save(out)
    print("wrote", out)


if __name__ == "__main__":
    targets = [Path(p) for p in sys.argv[1:]] or [Path(__file__).resolve().parent.parent / "manuscript.md"]
    for t in targets:
        build(t.resolve())
