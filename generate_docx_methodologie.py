#!/usr/bin/env python3
"""
Generate a professional DOCX from Note_methodologique_pipeline_NLP.md
Same styling as the fiches thématiques.
"""

import re
import os
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn, nsdecls
from docx.oxml import parse_xml

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MD_PATH = os.path.join(BASE_DIR, "Note_methodologique_pipeline_NLP.md")
DOCX_PATH = os.path.join(BASE_DIR, "Note_methodologique_pipeline_NLP.docx")

BLUE_DARK = RGBColor(0x1B, 0x3A, 0x5C)
BLUE_MEDIUM = RGBColor(0x2E, 0x5E, 0x8E)
BLUE_LIGHT = RGBColor(0x3D, 0x7E, 0xBB)
TABLE_HEADER_BG = "2E5E8E"
TABLE_ALT_ROW = "EDF2F7"
GRAY_LIGHT_BG = "F2F2F2"
CODE_BG = "F5F5F5"
BLACK = RGBColor(0, 0, 0)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
GRAY_TEXT = RGBColor(0x66, 0x66, 0x66)
BODY_COLOR = RGBColor(0x33, 0x33, 0x33)


def set_cell_shading(cell, color_hex):
    shading_elm = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{color_hex}" w:val="clear"/>')
    cell._tc.get_or_add_tcPr().append(shading_elm)


def set_table_borders(table, sz="4", color="BFBFBF"):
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
    pPr = paragraph._p.get_or_add_pPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{color_hex}" w:val="clear"/>')
    existing = pPr.find(qn('w:shd'))
    if existing is not None:
        pPr.remove(existing)
    pPr.append(shd)


def add_formatted_text(paragraph, text, base_size=Pt(11), base_color=BODY_COLOR,
                       base_italic=False, base_bold=False, font_name="Calibri"):
    pattern = re.compile(r'(\*\*\*(.+?)\*\*\*|\*\*(.+?)\*\*|\*(.+?)\*|`(.+?)`)')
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
        elif match.group(5):  # `code`
            run = paragraph.add_run(match.group(5))
            run.font.name = "Consolas"
            run.font.size = Pt(9.5)
            run.font.color.rgb = RGBColor(0xC7, 0x25, 0x4E)
            last_end = match.end()
            continue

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


def add_formatted_cell_text(cell, text, size=Pt(10), color=BLACK, bold=False,
                            italic=False, font_name="Calibri"):
    paragraph = cell.paragraphs[0]
    paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf = paragraph.paragraph_format
    pf.space_before = Pt(2)
    pf.space_after = Pt(2)
    add_formatted_text(paragraph, text, base_size=size, base_color=color,
                       base_italic=italic, base_bold=bold, font_name=font_name)


def create_document():
    doc = Document()
    section = doc.sections[0]
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.5)
    section.bottom_margin = Cm(2.5)
    section.left_margin = Cm(2.5)
    section.right_margin = Cm(2.5)

    style = doc.styles['Normal']
    font = style.font
    font.name = 'Calibri'
    font.size = Pt(11)
    font.color.rgb = BODY_COLOR
    pf = style.paragraph_format
    pf.space_after = Pt(6)
    pf.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    pf.line_spacing = 1.15

    h1_style = doc.styles['Heading 1']
    h1_style.font.name = 'Calibri'
    h1_style.font.size = Pt(22)
    h1_style.font.color.rgb = BLUE_DARK
    h1_style.font.bold = True
    h1_style.paragraph_format.space_before = Pt(0)
    h1_style.paragraph_format.space_after = Pt(6)

    h2_style = doc.styles['Heading 2']
    h2_style.font.name = 'Calibri'
    h2_style.font.size = Pt(16)
    h2_style.font.color.rgb = BLUE_DARK
    h2_style.font.bold = True
    h2_style.paragraph_format.space_before = Pt(18)
    h2_style.paragraph_format.space_after = Pt(8)
    h2_style.paragraph_format.keep_with_next = True

    h3_style = doc.styles['Heading 3']
    h3_style.font.name = 'Calibri'
    h3_style.font.size = Pt(13)
    h3_style.font.color.rgb = BLUE_MEDIUM
    h3_style.font.bold = True
    h3_style.paragraph_format.space_before = Pt(12)
    h3_style.paragraph_format.space_after = Pt(6)
    h3_style.paragraph_format.keep_with_next = True

    # Heading 4
    h4_style = doc.styles['Heading 4']
    h4_style.font.name = 'Calibri'
    h4_style.font.size = Pt(11.5)
    h4_style.font.color.rgb = BLUE_LIGHT
    h4_style.font.bold = True
    h4_style.paragraph_format.space_before = Pt(10)
    h4_style.paragraph_format.space_after = Pt(4)
    h4_style.paragraph_format.keep_with_next = True

    # Header
    header = section.header
    header.is_linked_to_previous = False
    hp = header.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = hp.add_run("Note méthodologique — Pipeline NLP")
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

    # Footer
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
    run = fp.add_run("Note méthodologique  |  Page ")
    run.font.name = 'Calibri'
    run.font.size = Pt(8)
    run.font.color.rgb = GRAY_TEXT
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


def parse_table_lines(lines):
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
            if j >= num_cols:
                break
            cell = row.cells[j]
            if i == 0:
                set_cell_shading(cell, TABLE_HEADER_BG)
                add_formatted_cell_text(cell, cell_text, size=Pt(9.5), color=WHITE,
                                        bold=True, font_name="Calibri")
            else:
                if i % 2 == 0:
                    set_cell_shading(cell, TABLE_ALT_ROW)
                add_formatted_cell_text(cell, cell_text, size=Pt(9.5), color=BLACK,
                                        font_name="Calibri")

    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)


def add_code_block(doc, code_lines):
    """Add a code block with monospace font and gray background."""
    for line in code_lines:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.left_indent = Cm(1.0)
        set_paragraph_shading(p, CODE_BG)
        run = p.add_run(line)
        run.font.name = "Consolas"
        run.font.size = Pt(9)
        run.font.color.rgb = RGBColor(0x33, 0x33, 0x33)


def add_horizontal_rule(doc):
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

    add_formatted_text(p, text, base_size=Pt(11), base_color=BODY_COLOR, font_name="Calibri")


def add_source_line(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(8)
    clean = text.strip().strip('*').strip()
    run = p.add_run(clean)
    run.font.name = 'Calibri'
    run.font.size = Pt(9)
    run.font.italic = True
    run.font.color.rgb = GRAY_TEXT


def parse_and_generate(md_path, docx_path):
    with open(md_path, 'r', encoding='utf-8') as f:
        content = f.read()

    lines = content.split('\n')
    doc = create_document()

    i = 0
    in_code_block = False
    code_lines = []

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        # Code block handling
        if stripped.startswith('```'):
            if in_code_block:
                # End of code block
                add_code_block(doc, code_lines)
                code_lines = []
                in_code_block = False
                i += 1
                continue
            else:
                # Start of code block
                in_code_block = True
                code_lines = []
                i += 1
                continue

        if in_code_block:
            code_lines.append(line.rstrip())
            i += 1
            continue

        # Blank lines
        if not stripped:
            i += 1
            continue

        # Title (# )
        if stripped.startswith('# ') and not stripped.startswith('## '):
            title_text = stripped[2:].strip()
            doc.add_heading(title_text, level=1)
            i += 1
            continue

        # Subtitle (bold line right after title)
        if stripped.startswith('**Projet') or stripped.startswith('**Date'):
            clean = stripped.strip('*').strip()
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(4)
            run = p.add_run(clean)
            run.font.name = 'Calibri'
            run.font.size = Pt(11)
            run.font.color.rgb = BLUE_MEDIUM
            run.font.italic = True
            i += 1
            continue

        # Horizontal rule
        if re.match(r'^-{3,}$', stripped):
            add_horizontal_rule(doc)
            i += 1
            continue

        # Heading 2
        if stripped.startswith('## ') and not stripped.startswith('### '):
            heading_text = stripped[3:].strip()
            doc.add_heading(heading_text, level=2)
            i += 1
            continue

        # Heading 3
        if stripped.startswith('### ') and not stripped.startswith('#### '):
            heading_text = stripped[4:].strip()
            doc.add_heading(heading_text, level=3)
            i += 1
            continue

        # Heading 4
        if stripped.startswith('#### '):
            heading_text = stripped[5:].strip()
            doc.add_heading(heading_text, level=4)
            i += 1
            continue

        # Table
        if stripped.startswith('|') and '|' in stripped[1:]:
            table_lines = []
            while i < len(lines) and lines[i].strip().startswith('|'):
                table_lines.append(lines[i])
                i += 1
            rows = parse_table_lines(table_lines)
            add_table_to_doc(doc, rows)
            continue

        # Source/date lines
        if stripped.startswith('*Note méthodologique') or stripped.startswith('*Version') or stripped.startswith('*Date'):
            add_source_line(doc, stripped)
            i += 1
            continue

        # Bullet points
        if stripped.startswith('- '):
            text = stripped[2:].strip()
            add_bullet_point(doc, text, indent_level=0)
            i += 1
            while i < len(lines):
                next_stripped = lines[i].strip()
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

        # Numbered list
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
            add_formatted_text(p, text, base_size=Pt(11), base_color=BODY_COLOR, font_name="Calibri")
            i += 1
            continue

        # Regular paragraph
        p = doc.add_paragraph()
        add_formatted_text(p, stripped, base_size=Pt(11), base_color=BODY_COLOR, font_name="Calibri")
        i += 1

    doc.save(docx_path)
    print(f"Document saved to: {docx_path}")
    print(f"File size: {os.path.getsize(docx_path) / 1024:.1f} KB")


if __name__ == '__main__':
    parse_and_generate(MD_PATH, DOCX_PATH)
