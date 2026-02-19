#!/usr/bin/env python3
"""
Generate professional DOCX files for all thematic sheets in the /vf folder.

Uses the same styling as generate_docx_prevention_v2.py:
Calibri, blue headers, orange "Le saviez-vous" boxes, blue-bordered verbatim quotes,
tables with alternating rows, headers/footers.
"""

import re
import os
import glob
from docx import Document
from docx.shared import Pt, Cm, Inches, RGBColor, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_ORIENT
from docx.oxml.ns import qn, nsdecls
from docx.oxml import parse_xml

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
VF_DIR = os.path.join(BASE_DIR, "vf")

# ---------------------------------------------------------------------------
# Color constants
# ---------------------------------------------------------------------------
BLUE_DARK = RGBColor(0x1B, 0x3A, 0x5C)       # Dark blue for headings
BLUE_MEDIUM = RGBColor(0x2E, 0x5E, 0x8E)      # Medium blue for H3
BLUE_LIGHT_BG = "D6E4F0"                       # Light blue background (hex without #)
GRAY_LIGHT_BG = "F2F2F2"                       # Light gray background
GRAY_BORDER = RGBColor(0x99, 0x99, 0x99)
ORANGE_ACCENT = "FFF3E0"                       # Light orange for "Le saviez-vous?"
ORANGE_BORDER = "E65100"                       # Dark orange border
TABLE_HEADER_BG = "2E5E8E"                     # Blue header for tables
TABLE_ALT_ROW = "EDF2F7"                       # Alternating row color
BLACK = RGBColor(0, 0, 0)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
GRAY_TEXT = RGBColor(0x66, 0x66, 0x66)


# ---------------------------------------------------------------------------
# Helper: set cell shading
# ---------------------------------------------------------------------------
def set_cell_shading(cell, color_hex):
    """Apply background shading to a table cell."""
    shading_elm = parse_xml(
        f'<w:shd {nsdecls("w")} w:fill="{color_hex}" w:val="clear"/>'
    )
    cell._tc.get_or_add_tcPr().append(shading_elm)


def set_cell_borders(cell, top=None, bottom=None, left=None, right=None):
    """Set borders on a cell. Each border is a dict with sz, color, val."""
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcBorders = tcPr.find(qn('w:tcBorders'))
    if tcBorders is None:
        tcBorders = parse_xml(f'<w:tcBorders {nsdecls("w")}/>')
        tcPr.append(tcBorders)

    for side, props in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
        if props:
            border = parse_xml(
                f'<w:{side} {nsdecls("w")} w:val="{props.get("val", "single")}" '
                f'w:sz="{props.get("sz", "4")}" w:space="0" '
                f'w:color="{props.get("color", "000000")}"/>'
            )
            existing = tcBorders.find(qn(f'w:{side}'))
            if existing is not None:
                tcBorders.remove(existing)
            tcBorders.append(border)


def set_table_borders(table, sz="4", color="BFBFBF"):
    """Set borders on the entire table."""
    tbl = table._tbl
    tblPr = tbl.tblPr if tbl.tblPr is not None else parse_xml(f'<w:tblPr {nsdecls("w")}/>')
    borders_xml = (
        f'<w:tblBorders {nsdecls("w")}>'
        f'  <w:top w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:left w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:right w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:insideH w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:insideV w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'</w:tblBorders>'
    )
    existing = tblPr.find(qn('w:tblBorders'))
    if existing is not None:
        tblPr.remove(existing)
    tblPr.append(parse_xml(borders_xml))


def set_paragraph_shading(paragraph, color_hex):
    """Set background shading on a paragraph."""
    pPr = paragraph._p.get_or_add_pPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{color_hex}" w:val="clear"/>')
    existing = pPr.find(qn('w:shd'))
    if existing is not None:
        pPr.remove(existing)
    pPr.append(shd)


def set_paragraph_left_border(paragraph, color_hex="2E5E8E", sz="24"):
    """Set a left border on a paragraph (for blockquote styling)."""
    pPr = paragraph._p.get_or_add_pPr()
    pBdr = pPr.find(qn('w:pBdr'))
    if pBdr is None:
        pBdr = parse_xml(f'<w:pBdr {nsdecls("w")}/>')
        pPr.append(pBdr)
    left_border = parse_xml(
        f'<w:left {nsdecls("w")} w:val="single" w:sz="{sz}" w:space="4" w:color="{color_hex}"/>'
    )
    existing = pBdr.find(qn('w:left'))
    if existing is not None:
        pBdr.remove(existing)
    pBdr.append(left_border)


# ---------------------------------------------------------------------------
# Helper: add formatted runs to a paragraph (handles **bold** and *italic*)
# ---------------------------------------------------------------------------
def add_formatted_text(paragraph, text, base_size=Pt(11), base_color=BLACK, base_italic=False, base_bold=False, font_name="Calibri"):
    """Parse inline markdown (**bold**, *italic*) and add runs to paragraph."""
    pattern = re.compile(r'(\*\*\*(.+?)\*\*\*|\*\*(.+?)\*\*|\*(.+?)\*)')
    last_end = 0

    for match in pattern.finditer(text):
        if match.start() > last_end:
            before_text = text[last_end:match.start()]
            if before_text:
                run = paragraph.add_run(before_text)
                run.font.size = base_size
                run.font.color.rgb = base_color
                run.font.name = font_name
                run.font.italic = base_italic
                run.font.bold = base_bold

        if match.group(2):  # ***bold italic***
            run = paragraph.add_run(match.group(2))
            run.font.bold = True
            run.font.italic = True
        elif match.group(3):  # **bold**
            run = paragraph.add_run(match.group(3))
            run.font.bold = True
            run.font.italic = base_italic
        elif match.group(4):  # *italic*
            run = paragraph.add_run(match.group(4))
            run.font.italic = True
            run.font.bold = base_bold

        run.font.size = base_size
        run.font.color.rgb = base_color
        run.font.name = font_name
        last_end = match.end()

    if last_end < len(text):
        remaining = text[last_end:]
        if remaining:
            run = paragraph.add_run(remaining)
            run.font.size = base_size
            run.font.color.rgb = base_color
            run.font.name = font_name
            run.font.italic = base_italic
            run.font.bold = base_bold


def add_formatted_cell_text(cell, text, size=Pt(10), color=BLACK, bold=False, italic=False, alignment=WD_ALIGN_PARAGRAPH.LEFT, font_name="Calibri"):
    """Add formatted text to a table cell, handling inline markdown."""
    paragraph = cell.paragraphs[0]
    paragraph.alignment = alignment
    pf = paragraph.paragraph_format
    pf.space_before = Pt(2)
    pf.space_after = Pt(2)
    add_formatted_text(paragraph, text, base_size=size, base_color=color,
                       base_italic=italic, base_bold=bold, font_name=font_name)


# ---------------------------------------------------------------------------
# Document setup
# ---------------------------------------------------------------------------
def create_document(theme_name="Fiche"):
    doc = Document()

    # -- Page setup (A4, 2.5cm margins) --
    section = doc.sections[0]
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.5)
    section.bottom_margin = Cm(2.5)
    section.left_margin = Cm(2.5)
    section.right_margin = Cm(2.5)

    # -- Default font --
    style = doc.styles['Normal']
    font = style.font
    font.name = 'Calibri'
    font.size = Pt(11)
    font.color.rgb = RGBColor(0x33, 0x33, 0x33)
    pf = style.paragraph_format
    pf.space_after = Pt(6)
    pf.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    pf.line_spacing = 1.15

    # -- Heading 1 --
    h1_style = doc.styles['Heading 1']
    h1_style.font.name = 'Calibri'
    h1_style.font.size = Pt(22)
    h1_style.font.color.rgb = BLUE_DARK
    h1_style.font.bold = True
    h1_style.paragraph_format.space_before = Pt(0)
    h1_style.paragraph_format.space_after = Pt(6)
    h1_style.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE

    # -- Heading 2 --
    h2_style = doc.styles['Heading 2']
    h2_style.font.name = 'Calibri'
    h2_style.font.size = Pt(16)
    h2_style.font.color.rgb = BLUE_DARK
    h2_style.font.bold = True
    h2_style.paragraph_format.space_before = Pt(18)
    h2_style.paragraph_format.space_after = Pt(8)
    h2_style.paragraph_format.keep_with_next = True

    # -- Heading 3 --
    h3_style = doc.styles['Heading 3']
    h3_style.font.name = 'Calibri'
    h3_style.font.size = Pt(13)
    h3_style.font.color.rgb = BLUE_MEDIUM
    h3_style.font.bold = True
    h3_style.paragraph_format.space_before = Pt(12)
    h3_style.paragraph_format.space_after = Pt(6)
    h3_style.paragraph_format.keep_with_next = True

    # -- Header --
    header = section.header
    header.is_linked_to_previous = False
    hp = header.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = hp.add_run("États Généraux de la Santé et de la Protection Sociale")
    run.font.name = 'Calibri'
    run.font.size = Pt(8)
    run.font.color.rgb = GRAY_TEXT
    run.font.italic = True
    pPr = hp._p.get_or_add_pPr()
    pBdr = parse_xml(
        f'<w:pBdr {nsdecls("w")}>'
        f'  <w:bottom w:val="single" w:sz="4" w:space="1" w:color="BFBFBF"/>'
        f'</w:pBdr>'
    )
    pPr.append(pBdr)

    # -- Footer with page numbers --
    footer = section.footer
    footer.is_linked_to_previous = False
    fp = footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pPr_f = fp._p.get_or_add_pPr()
    pBdr_f = parse_xml(
        f'<w:pBdr {nsdecls("w")}>'
        f'  <w:top w:val="single" w:sz="4" w:space="1" w:color="BFBFBF"/>'
        f'</w:pBdr>'
    )
    pPr_f.append(pBdr_f)
    run = fp.add_run(f"Fiche {theme_name}  |  Page ")
    run.font.name = 'Calibri'
    run.font.size = Pt(8)
    run.font.color.rgb = GRAY_TEXT
    # PAGE field
    fld_char_begin = parse_xml(f'<w:fldChar {nsdecls("w")} w:fldCharType="begin"/>')
    run_page = fp.add_run()
    run_page._r.append(fld_char_begin)
    run_instr = fp.add_run()
    instrText = parse_xml(f'<w:instrText {nsdecls("w")} xml:space="preserve"> PAGE </w:instrText>')
    run_instr._r.append(instrText)
    fld_char_end = parse_xml(f'<w:fldChar {nsdecls("w")} w:fldCharType="end"/>')
    run_end = fp.add_run()
    run_end._r.append(fld_char_end)

    return doc


# ---------------------------------------------------------------------------
# Parsing helpers
# ---------------------------------------------------------------------------
def parse_table_lines(lines):
    """Parse markdown table lines into rows of cells."""
    rows = []
    for line in lines:
        line = line.strip()
        if line.startswith('|') and line.endswith('|'):
            cells = [c.strip() for c in line.split('|')[1:-1]]
            if all(re.match(r'^[-:]+$', c) for c in cells):
                continue
            rows.append(cells)
    return rows


def add_table_to_doc(doc, rows):
    """Add a formatted table to the document."""
    if not rows:
        return
    num_cols = len(rows[0])
    table = doc.add_table(rows=0, cols=num_cols)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(table, sz="4", color="BFBFBF")

    tbl = table._tbl
    tblPr = tbl.tblPr
    tblW = parse_xml(f'<w:tblW {nsdecls("w")} w:type="pct" w:w="5000"/>')
    existing_w = tblPr.find(qn('w:tblW'))
    if existing_w is not None:
        tblPr.remove(existing_w)
    tblPr.append(tblW)

    for i, row_data in enumerate(rows):
        row = table.add_row()
        for j, cell_text in enumerate(row_data):
            cell = row.cells[j]
            if i == 0:
                set_cell_shading(cell, TABLE_HEADER_BG)
                add_formatted_cell_text(cell, cell_text, size=Pt(10), color=WHITE,
                                        bold=True, font_name="Calibri")
            else:
                if i % 2 == 0:
                    set_cell_shading(cell, TABLE_ALT_ROW)
                add_formatted_cell_text(cell, cell_text, size=Pt(10), color=BLACK,
                                        font_name="Calibri")

    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)


def add_saviez_vous_box(doc, content_lines):
    """Create a 'Le saviez-vous?' styled box using a single-cell table."""
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    tbl = table._tbl
    tblPr = tbl.tblPr
    tblW = parse_xml(f'<w:tblW {nsdecls("w")} w:type="pct" w:w="5000"/>')
    existing_w = tblPr.find(qn('w:tblW'))
    if existing_w is not None:
        tblPr.remove(existing_w)
    tblPr.append(tblW)

    cell = table.cell(0, 0)
    set_cell_shading(cell, ORANGE_ACCENT)

    border_props = {"val": "single", "sz": "24", "color": ORANGE_BORDER}
    subtle_border = {"val": "single", "sz": "4", "color": "E0E0E0"}
    set_cell_borders(cell,
                     left=border_props,
                     top=subtle_border,
                     bottom=subtle_border,
                     right=subtle_border)

    cell.paragraphs[0].clear()

    title_p = cell.paragraphs[0]
    title_p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    title_p.paragraph_format.space_before = Pt(8)
    title_p.paragraph_format.space_after = Pt(6)
    run = title_p.add_run("Le saviez-vous ?")
    run.font.name = 'Calibri'
    run.font.size = Pt(13)
    run.font.bold = True
    run.font.color.rgb = RGBColor(0xE6, 0x51, 0x00)

    for line in content_lines:
        line = line.strip()
        if not line:
            continue
        if line.startswith('- '):
            p = cell.add_paragraph()
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.left_indent = Cm(0.5)
            run = p.add_run("\u2022 ")
            run.font.name = 'Calibri'
            run.font.size = Pt(10)
            run.font.color.rgb = RGBColor(0xE6, 0x51, 0x00)
            add_formatted_text(p, line[2:], base_size=Pt(10), base_color=RGBColor(0x33, 0x33, 0x33),
                               font_name="Calibri")
        elif line.startswith('*') and line.endswith('*') and 'Source' in line:
            p = cell.add_paragraph()
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(4)
            clean_text = line.strip('*').strip()
            run = p.add_run(clean_text)
            run.font.name = 'Calibri'
            run.font.size = Pt(8)
            run.font.italic = True
            run.font.color.rgb = GRAY_TEXT

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_before = Pt(2)
    spacer.paragraph_format.space_after = Pt(6)


def add_blockquote_verbatim(doc, lines):
    """Add a verbatim blockquote with left border styling."""
    full_text = ' '.join(l.strip() for l in lines if l.strip())

    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(1.0)
    p.paragraph_format.right_indent = Cm(0.5)
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(6)

    set_paragraph_left_border(p, color_hex="2E5E8E", sz="18")
    set_paragraph_shading(p, GRAY_LIGHT_BG)

    add_formatted_text(p, full_text, base_size=Pt(10), base_color=RGBColor(0x33, 0x33, 0x33),
                       base_italic=True, font_name="Calibri")


def add_source_line(doc, text):
    """Add a source citation in small italic."""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(8)
    clean = text.strip()
    if clean.startswith('*') and clean.endswith('*'):
        clean = clean[1:-1].strip()
    run = p.add_run(clean)
    run.font.name = 'Calibri'
    run.font.size = Pt(9)
    run.font.italic = True
    run.font.color.rgb = GRAY_TEXT


def add_horizontal_rule(doc):
    """Add a visual separator (thin horizontal line)."""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(6)
    pPr = p._p.get_or_add_pPr()
    pBdr = parse_xml(
        f'<w:pBdr {nsdecls("w")}>'
        f'  <w:bottom w:val="single" w:sz="6" w:space="1" w:color="BFBFBF"/>'
        f'</w:pBdr>'
    )
    pPr.append(pBdr)


def add_bullet_point(doc, text, indent_level=0):
    """Add a bullet point with proper formatting."""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)
    base_indent = 1.0 + (indent_level * 0.7)
    p.paragraph_format.left_indent = Cm(base_indent)
    p.paragraph_format.first_line_indent = Cm(-0.4)

    bullet_char = "\u2022" if indent_level == 0 else "\u25E6"
    run = p.add_run(f"{bullet_char} ")
    run.font.name = 'Calibri'
    run.font.size = Pt(11)
    run.font.color.rgb = BLUE_MEDIUM

    add_formatted_text(p, text, base_size=Pt(11), base_color=RGBColor(0x33, 0x33, 0x33),
                       font_name="Calibri")


def add_keyword_line(doc, text):
    """Add a keyword/term line (the TF-IDF terms with --- separators)."""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(6)
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT

    segments = text.split(' --- ')
    for i, seg in enumerate(segments):
        seg = seg.strip()
        if i > 0:
            run = p.add_run("  \u2014  ")
            run.font.name = 'Calibri'
            run.font.size = Pt(10)
            run.font.color.rgb = GRAY_TEXT
        add_formatted_text(p, seg, base_size=Pt(10), base_color=RGBColor(0x33, 0x33, 0x33),
                           font_name="Calibri")


# ---------------------------------------------------------------------------
# Main parsing and document generation
# ---------------------------------------------------------------------------
def extract_theme_name(md_path):
    """Extract theme name from the markdown file."""
    with open(md_path, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line.startswith('# Fiche thématique :'):
                return line.replace('# Fiche thématique :', '').strip()
    # Fallback: extract from filename
    basename = os.path.basename(md_path)
    name = basename.replace('Fiche_thematique_', '').replace('.md', '')
    return name.replace('_', ' ').title()


def parse_and_generate(md_path, docx_path, theme_name=None):
    with open(md_path, 'r', encoding='utf-8') as f:
        content = f.read()

    if theme_name is None:
        theme_name = extract_theme_name(md_path)

    lines = content.split('\n')
    doc = create_document(theme_name)

    i = 0
    first_hr_seen = False

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        # ----- Blank lines -----
        if not stripped:
            i += 1
            continue

        # ----- Title (# Heading 1) -----
        if stripped.startswith('# ') and not stripped.startswith('## '):
            title_text = stripped[2:].strip()
            p = doc.add_heading(title_text, level=1)
            i += 1
            continue

        # ----- Subtitle line (bold consultation line) -----
        if stripped.startswith('**Consultation') or stripped.startswith('**consultation'):
            clean = stripped.strip('*').strip()
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(16)
            run = p.add_run(clean)
            run.font.name = 'Calibri'
            run.font.size = Pt(14)
            run.font.color.rgb = BLUE_MEDIUM
            run.font.italic = True
            i += 1
            continue

        # ----- Horizontal rule (---) -----
        if re.match(r'^-{3,}$', stripped):
            if not first_hr_seen:
                first_hr_seen = True
                add_horizontal_rule(doc)
            else:
                add_horizontal_rule(doc)
            i += 1
            continue

        # ----- "Le saviez-vous?" block (blockquote starting with ### Le saviez-vous) -----
        if stripped.startswith('>') and '### Le saviez-vous' in stripped:
            saviez_lines = []
            i += 1  # skip the title line
            while i < len(lines):
                l = lines[i].strip()
                if l.startswith('>'):
                    inner = l[1:].strip() if len(l) > 1 else ''
                    if inner and not inner.startswith('### Le saviez-vous'):
                        saviez_lines.append(inner)
                    i += 1
                elif l == '':
                    if i + 1 < len(lines) and lines[i + 1].strip().startswith('>'):
                        i += 1
                        continue
                    else:
                        break
                else:
                    break
            add_saviez_vous_box(doc, saviez_lines)
            continue

        # ----- Heading 2 (## ) -----
        if stripped.startswith('## ') and not stripped.startswith('### '):
            heading_text = stripped[3:].strip()
            doc.add_heading(heading_text, level=2)
            i += 1
            continue

        # ----- Heading 3 (### ) -----
        if stripped.startswith('### '):
            heading_text = stripped[4:].strip()
            doc.add_heading(heading_text, level=3)
            i += 1
            continue

        # ----- Table -----
        if stripped.startswith('|') and '|' in stripped[1:]:
            table_lines = []
            while i < len(lines) and lines[i].strip().startswith('|'):
                table_lines.append(lines[i])
                i += 1
            rows = parse_table_lines(table_lines)
            add_table_to_doc(doc, rows)
            continue

        # ----- Blockquote (verbatim) -----
        if stripped.startswith('> ') or stripped == '>':
            quote_lines = []
            while i < len(lines):
                l = lines[i].strip()
                if l.startswith('>'):
                    inner = l[1:].strip() if len(l) > 1 else ''
                    quote_lines.append(inner)
                    i += 1
                elif l == '':
                    if i + 1 < len(lines) and lines[i + 1].strip().startswith('>'):
                        i += 1
                        continue
                    else:
                        break
                else:
                    break
            full_text = ' '.join(ql for ql in quote_lines if ql).strip()
            if full_text:
                add_blockquote_verbatim(doc, [full_text])
            continue

        # ----- Source line (*Source : ...*) -----
        if (stripped.startswith('*Source') or stripped.startswith('*source') or
            stripped.startswith('*Sélection') or stripped.startswith('*sélection') or
            stripped.startswith('*Scores') or stripped.startswith('*Date')):
            add_source_line(doc, stripped)
            i += 1
            continue

        # ----- Bullet points -----
        if stripped.startswith('- '):
            text = stripped[2:].strip()
            add_bullet_point(doc, text, indent_level=0)
            i += 1
            while i < len(lines):
                next_l = lines[i]
                next_stripped = next_l.strip()
                if next_stripped.startswith('  - ') or next_stripped.startswith('    - '):
                    sub_text = next_stripped.lstrip('- ').strip()
                    add_bullet_point(doc, sub_text, indent_level=1)
                    i += 1
                elif next_stripped.startswith('- '):
                    break
                elif next_stripped == '':
                    if i + 1 < len(lines) and lines[i + 1].strip().startswith('- '):
                        i += 1
                        break
                    else:
                        break
                else:
                    break
            continue

        # ----- Numbered list items (e.g., "1. **TF-IDF** : ...") -----
        m = re.match(r'^(\d+)\.\s+(.*)', stripped)
        if m:
            num = m.group(1)
            text = m.group(2)
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.left_indent = Cm(1.0)
            p.paragraph_format.first_line_indent = Cm(-0.5)
            run = p.add_run(f"{num}. ")
            run.font.name = 'Calibri'
            run.font.size = Pt(11)
            run.font.color.rgb = BLUE_MEDIUM
            run.font.bold = True
            add_formatted_text(p, text, base_size=Pt(11), base_color=RGBColor(0x33, 0x33, 0x33),
                               font_name="Calibri")
            i += 1
            continue

        # ----- TF-IDF keyword lines (bold terms separated by ---) -----
        if '---' in stripped and '**' in stripped and stripped.count('---') >= 3:
            add_keyword_line(doc, stripped)
            i += 1
            continue

        # ----- Regular paragraph -----
        p = doc.add_paragraph()
        add_formatted_text(p, stripped, base_size=Pt(11), base_color=RGBColor(0x33, 0x33, 0x33),
                           font_name="Calibri")
        i += 1

    # Save
    doc.save(docx_path)
    return docx_path


def generate_all_docx():
    """Generate DOCX files for all MD files in the VF directory."""
    md_files = glob.glob(os.path.join(VF_DIR, "Fiche_thematique_*.md"))
    # Filter out macOS hidden files
    md_files = [f for f in md_files if not os.path.basename(f).startswith('._')]

    print(f"Found {len(md_files)} markdown files in {VF_DIR}")
    print("-" * 60)

    generated = []
    for md_path in sorted(md_files):
        basename = os.path.basename(md_path)
        docx_name = basename.replace('.md', '.docx')
        docx_path = os.path.join(VF_DIR, docx_name)

        try:
            theme_name = extract_theme_name(md_path)
            parse_and_generate(md_path, docx_path, theme_name)
            size_kb = os.path.getsize(docx_path) / 1024
            print(f"[OK] {docx_name} ({size_kb:.1f} KB)")
            generated.append(docx_name)
        except Exception as e:
            print(f"[ERROR] {basename}: {e}")

    print("-" * 60)
    print(f"Generated {len(generated)}/{len(md_files)} DOCX files")
    return generated


if __name__ == '__main__':
    generate_all_docx()
