#!/usr/bin/env python3
"""
Génère la fiche thématique Accès aux soins v2 au format DOCX avec style bluenove.
Enrichie par les résultats du pipeline NLP (TF-IDF, Chi2, tonalité, MMR).
Police : Montserrat. Texte justifié. Couleurs bluenove.
"""

from docx import Document
from docx.shared import Pt, Cm, Inches, RGBColor, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn, nsdecls
from docx.oxml import parse_xml
import re

# === COULEURS BLUENOVE ===
BLEU_FONCE = RGBColor(0x1B, 0x3A, 0x5C)
BLEU_ACCENT = RGBColor(0x00, 0x71, 0xCE)
BLEU_CLAIR_BG = "D6EAF8"
GRIS_TEXTE = RGBColor(0x33, 0x33, 0x33)
GRIS_SOURCE = RGBColor(0x66, 0x66, 0x66)
BLANC = RGBColor(0xFF, 0xFF, 0xFF)
BLEU_VERBATIM_BG = "EBF5FB"
GRIS_CLAIR_BG = "F4F6F7"
ORANGE_ACCENT = RGBColor(0xE6, 0x7E, 0x22)
VERT_ACCENT = RGBColor(0x27, 0xAE, 0x60)
ROUGE_ACCENT = RGBColor(0xC0, 0x39, 0x2B)

FONT_NAME = "Montserrat"

# === HELPERS ===

def set_font(run, name=FONT_NAME, size=None, bold=False, italic=False, color=None):
    run.font.name = name
    run._element.rPr.rFonts.set(qn('w:eastAsia'), name)
    if size:
        run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    if color:
        run.font.color.rgb = color

def add_paragraph_styled(doc, text, size=10, bold=False, italic=False, color=GRIS_TEXTE,
                         alignment=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=Pt(6), space_before=Pt(0)):
    p = doc.add_paragraph()
    p.alignment = alignment
    p.paragraph_format.space_after = space_after
    p.paragraph_format.space_before = space_before
    parts = re.split(r'(\*\*.*?\*\*)', text)
    for part in parts:
        if part.startswith('**') and part.endswith('**'):
            run = p.add_run(part[2:-2])
            set_font(run, size=size, bold=True, color=color)
        else:
            run = p.add_run(part)
            set_font(run, size=size, bold=bold, italic=italic, color=color)
    return p

def add_heading_styled(doc, text, level=1, color=BLEU_FONCE, size=None):
    sizes = {1: 20, 2: 15, 3: 12, 4: 11}
    if size is None:
        size = sizes.get(level, 11)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(18 if level <= 2 else 12)
    p.paragraph_format.space_after = Pt(8)
    if level == 2:
        p.paragraph_format.space_before = Pt(24)
        pPr = p._element.get_or_add_pPr()
        pBdr = parse_xml(
            f'<w:pBdr {nsdecls("w")}>'
            f'  <w:top w:val="single" w:sz="12" w:space="4" w:color="0071CE"/>'
            f'</w:pBdr>'
        )
        pPr.append(pBdr)
    run = p.add_run(text)
    set_font(run, size=size, bold=True, color=color if level <= 2 else BLEU_ACCENT)
    return p

def add_separator(doc):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(6)
    pPr = p._element.get_or_add_pPr()
    pBdr = parse_xml(
        f'<w:pBdr {nsdecls("w")}>'
        f'  <w:bottom w:val="single" w:sz="4" w:space="1" w:color="0071CE"/>'
        f'</w:pBdr>'
    )
    pPr.append(pBdr)

def add_encadre(doc, title, bullets, source_text):
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = table.cell(0, 0)
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{BLEU_CLAIR_BG}" w:val="clear"/>')
    cell._element.get_or_add_tcPr().append(shading)
    tc = cell._element
    tcPr = tc.get_or_add_tcPr()
    tcMar = parse_xml(
        f'<w:tcMar {nsdecls("w")}>'
        f'  <w:top w:w="180" w:type="dxa"/>'
        f'  <w:left w:w="240" w:type="dxa"/>'
        f'  <w:bottom w:w="180" w:type="dxa"/>'
        f'  <w:right w:w="240" w:type="dxa"/>'
        f'</w:tcMar>'
    )
    tcPr.append(tcMar)
    tcBorders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        f'  <w:top w:val="single" w:sz="8" w:space="0" w:color="0071CE"/>'
        f'  <w:left w:val="single" w:sz="8" w:space="0" w:color="0071CE"/>'
        f'  <w:bottom w:val="single" w:sz="8" w:space="0" w:color="0071CE"/>'
        f'  <w:right w:val="single" w:sz="8" w:space="0" w:color="0071CE"/>'
        f'</w:tcBorders>'
    )
    tcPr.append(tcBorders)
    p_title = cell.paragraphs[0]
    p_title.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_title.paragraph_format.space_after = Pt(8)
    run = p_title.add_run(title)
    set_font(run, size=12, bold=True, color=BLEU_FONCE)
    for bullet in bullets:
        p = cell.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.space_before = Pt(2)
        run_bullet = p.add_run("\u2022  ")
        set_font(run_bullet, size=10, color=BLEU_ACCENT)
        parts = re.split(r'(\*\*.*?\*\*)', bullet)
        for part in parts:
            if part.startswith('**') and part.endswith('**'):
                run = p.add_run(part[2:-2])
                set_font(run, size=10, bold=True, color=BLEU_FONCE)
            else:
                run = p.add_run(part)
                set_font(run, size=10, color=GRIS_TEXTE)
    p_src = cell.add_paragraph()
    p_src.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_src.paragraph_format.space_before = Pt(6)
    run = p_src.add_run(source_text)
    set_font(run, size=8, italic=True, color=GRIS_SOURCE)
    p_after = doc.add_paragraph()
    p_after.paragraph_format.space_before = Pt(2)
    p_after.paragraph_format.space_after = Pt(2)

def add_verbatim(doc, text, label=None):
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = table.cell(0, 0)
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{BLEU_VERBATIM_BG}" w:val="clear"/>')
    cell._element.get_or_add_tcPr().append(shading)
    tc = cell._element
    tcPr = tc.get_or_add_tcPr()
    tcMar = parse_xml(
        f'<w:tcMar {nsdecls("w")}>'
        f'  <w:top w:w="120" w:type="dxa"/>'
        f'  <w:left w:w="240" w:type="dxa"/>'
        f'  <w:bottom w:w="120" w:type="dxa"/>'
        f'  <w:right w:w="240" w:type="dxa"/>'
        f'</w:tcMar>'
    )
    tcPr.append(tcMar)
    tcBorders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        f'  <w:top w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        f'  <w:left w:val="single" w:sz="18" w:space="0" w:color="0071CE"/>'
        f'  <w:bottom w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        f'  <w:right w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        f'</w:tcBorders>'
    )
    tcPr.append(tcBorders)
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_after = Pt(2)
    run_open = p.add_run("\u00AB ")
    set_font(run_open, size=10, italic=True, color=BLEU_ACCENT)
    run_text = p.add_run(text)
    set_font(run_text, size=10, italic=True, color=GRIS_TEXTE)
    run_close = p.add_run(" \u00BB")
    set_font(run_close, size=10, italic=True, color=BLEU_ACCENT)
    if label:
        p_label = cell.add_paragraph()
        p_label.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p_label.paragraph_format.space_before = Pt(2)
        run = p_label.add_run(label)
        set_font(run, size=8, italic=True, color=GRIS_SOURCE)
    p_after = doc.add_paragraph()
    p_after.paragraph_format.space_before = Pt(1)
    p_after.paragraph_format.space_after = Pt(3)

def add_bullet_list(doc, items, color=GRIS_TEXTE, bullet_color=BLEU_ACCENT):
    for item in items:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.left_indent = Cm(0.8)
        p.paragraph_format.first_line_indent = Cm(-0.4)
        run_bullet = p.add_run("\u2022  ")
        set_font(run_bullet, size=10, color=bullet_color)
        parts = re.split(r'(\*\*.*?\*\*)', item)
        for part in parts:
            if part.startswith('**') and part.endswith('**'):
                run = p.add_run(part[2:-2])
                set_font(run, size=10, bold=True, color=color)
            else:
                run = p.add_run(part)
                set_font(run, size=10, color=color)

def add_source_line(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run(text)
    set_font(run, size=8.5, italic=True, color=GRIS_SOURCE)

def set_default_font(doc):
    style = doc.styles['Normal']
    font = style.font
    font.name = FONT_NAME
    font.size = Pt(10)
    font.color.rgb = GRIS_TEXTE
    style.element.rPr.rFonts.set(qn('w:eastAsia'), FONT_NAME)
    pf = style.paragraph_format
    pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf.space_after = Pt(6)
    pf.line_spacing = 1.15

def setup_page(doc):
    section = doc.sections[0]
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2)
    section.bottom_margin = Cm(2)
    section.left_margin = Cm(2.5)
    section.right_margin = Cm(2.5)

def add_header_footer(doc):
    section = doc.sections[0]
    header = section.header
    header.is_linked_to_previous = False
    p_header = header.paragraphs[0]
    p_header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = p_header.add_run("États Généraux de la Santé et de la Protection Sociale")
    set_font(run, size=8, italic=True, color=BLEU_ACCENT)
    pPr = p_header._element.get_or_add_pPr()
    pBdr = parse_xml(
        f'<w:pBdr {nsdecls("w")}>'
        f'  <w:bottom w:val="single" w:sz="4" w:space="4" w:color="0071CE"/>'
        f'</w:pBdr>'
    )
    pPr.append(pBdr)
    footer = section.footer
    footer.is_linked_to_previous = False
    p_footer = footer.paragraphs[0]
    p_footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pPr = p_footer._element.get_or_add_pPr()
    pBdr = parse_xml(
        f'<w:pBdr {nsdecls("w")}>'
        f'  <w:top w:val="single" w:sz="4" w:space="4" w:color="0071CE"/>'
        f'</w:pBdr>'
    )
    pPr.append(pBdr)
    run = p_footer.add_run("Fiche Thématique — Accès aux soins  |  ")
    set_font(run, size=8, color=GRIS_SOURCE)
    fldChar1 = parse_xml(f'<w:fldChar {nsdecls("w")} w:fldCharType="begin"/>')
    run1 = p_footer.add_run()
    run1._element.append(fldChar1)
    instrText = parse_xml(f'<w:instrText {nsdecls("w")} xml:space="preserve"> PAGE </w:instrText>')
    run2 = p_footer.add_run()
    set_font(run2, size=8, color=GRIS_SOURCE)
    run2._element.append(instrText)
    fldChar2 = parse_xml(f'<w:fldChar {nsdecls("w")} w:fldCharType="end"/>')
    run3 = p_footer.add_run()
    run3._element.append(fldChar2)

def add_table_simple(doc, headers, rows, col_widths=None):
    """Ajoute un tableau simple avec en-tête bleu."""
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    # En-tête
    for i, h in enumerate(headers):
        cell = table.cell(0, i)
        shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="1B3A5C" w:val="clear"/>')
        cell._element.get_or_add_tcPr().append(shading)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.space_before = Pt(2)
        run = p.add_run(h)
        set_font(run, size=9, bold=True, color=BLANC)

    # Lignes
    for r_idx, row in enumerate(rows):
        for c_idx, val in enumerate(row):
            cell = table.cell(r_idx + 1, c_idx)
            if r_idx % 2 == 1:
                shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{GRIS_CLAIR_BG}" w:val="clear"/>')
                cell._element.get_or_add_tcPr().append(shading)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_idx > 0 else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.space_before = Pt(2)
            is_bold = (r_idx == 1 and "Accès" in str(row[0])) if c_idx == 0 else False
            run = p.add_run(str(val))
            set_font(run, size=9, bold=is_bold, color=GRIS_TEXTE)

    # Bordures du tableau
    tbl = table._tbl
    tblPr = tbl.tblPr if tbl.tblPr is not None else parse_xml(f'<w:tblPr {nsdecls("w")}/>')
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'  <w:top w:val="single" w:sz="4" w:space="0" w:color="1B3A5C"/>'
        f'  <w:left w:val="single" w:sz="4" w:space="0" w:color="1B3A5C"/>'
        f'  <w:bottom w:val="single" w:sz="4" w:space="0" w:color="1B3A5C"/>'
        f'  <w:right w:val="single" w:sz="4" w:space="0" w:color="1B3A5C"/>'
        f'  <w:insideH w:val="single" w:sz="2" w:space="0" w:color="AAAAAA"/>'
        f'  <w:insideV w:val="single" w:sz="2" w:space="0" w:color="AAAAAA"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)

    p_after = doc.add_paragraph()
    p_after.paragraph_format.space_before = Pt(4)
    p_after.paragraph_format.space_after = Pt(4)

def add_tonality_bar(doc, label, pct, color_rgb):
    """Ajoute une barre de tonalité visuelle."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.left_indent = Cm(0.5)
    run = p.add_run(f"{label} : ")
    set_font(run, size=9, bold=True, color=GRIS_TEXTE)
    bar_chars = int(pct / 2)
    run_bar = p.add_run("█" * bar_chars)
    set_font(run_bar, size=9, color=color_rgb)
    run_pct = p.add_run(f"  {pct} %")
    set_font(run_pct, size=9, bold=True, color=GRIS_TEXTE)


# ===========================
# CONSTRUCTION DU DOCUMENT
# ===========================

doc = Document()
set_default_font(doc)
setup_page(doc)
add_header_footer(doc)

# ---- PAGE DE TITRE ----
for _ in range(4):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(12)

p_title = doc.add_paragraph()
p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_title.paragraph_format.space_after = Pt(4)
run = p_title.add_run("FICHE THÉMATIQUE")
set_font(run, size=28, bold=True, color=BLEU_FONCE)

p_line = doc.add_paragraph()
p_line.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_line.paragraph_format.space_after = Pt(8)
run = p_line.add_run("━" * 30)
set_font(run, size=14, color=BLEU_ACCENT)

p_theme = doc.add_paragraph()
p_theme.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_theme.paragraph_format.space_after = Pt(8)
run = p_theme.add_run("Accès aux soins")
set_font(run, size=36, bold=True, color=BLEU_ACCENT)

p_theme2 = doc.add_paragraph()
p_theme2.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_theme2.paragraph_format.space_after = Pt(24)
run = p_theme2.add_run("et accompagnement à tous les âges de la vie")
set_font(run, size=18, bold=True, color=BLEU_ACCENT)

p_consult = doc.add_paragraph()
p_consult.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_consult.paragraph_format.space_after = Pt(8)
run = p_consult.add_run("Consultation")
set_font(run, size=14, color=GRIS_TEXTE)

p_consult2 = doc.add_paragraph()
p_consult2.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_consult2.paragraph_format.space_after = Pt(40)
run = p_consult2.add_run("États Généraux de la Santé\net de la Protection Sociale")
set_font(run, size=16, bold=True, color=BLEU_FONCE)

# Chiffre clé
p_chiffre = doc.add_paragraph()
p_chiffre.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_chiffre.paragraph_format.space_after = Pt(4)
run = p_chiffre.add_run("87 611")
set_font(run, size=32, bold=True, color=ORANGE_ACCENT)

p_chiffre_label = doc.add_paragraph()
p_chiffre_label.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_chiffre_label.paragraph_format.space_after = Pt(4)
run = p_chiffre_label.add_run("verbatims validés")
set_font(run, size=12, color=GRIS_TEXTE)

p_rang = doc.add_paragraph()
p_rang.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_rang.paragraph_format.space_after = Pt(8)
run = p_rang.add_run("2e thématique la plus contributive")
set_font(run, size=11, bold=True, color=BLEU_ACCENT)

# Tonalité en accroche
p_tona = doc.add_paragraph()
p_tona.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_tona.paragraph_format.space_after = Pt(60)
run = p_tona.add_run("Tonalité dominante : revendicatif (53,3 %)")
set_font(run, size=10, italic=True, color=GRIS_SOURCE)

p_prod = doc.add_paragraph()
p_prod.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p_prod.add_run("bluenove")
set_font(run, size=12, bold=True, color=BLEU_FONCE)

p_date = doc.add_paragraph()
p_date.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_date.paragraph_format.space_before = Pt(4)
run = p_date.add_run("Février 2026 — v2 (enrichie pipeline NLP)")
set_font(run, size=9, italic=True, color=GRIS_SOURCE)

doc.add_page_break()

# =======================
# BLOC 1 — DÉFINITION
# =======================

add_heading_styled(doc, "BLOC 1 — Thématique : Définition", level=2)

add_paragraph_styled(doc,
    "L'accès aux soins désigne la capacité effective de chaque personne à recourir aux services de santé "
    "dont elle a besoin, quels que soient son lieu de résidence, sa situation financière ou son âge. "
    "Cette thématique englobe l'ensemble du parcours de soins : trouver un médecin traitant ou un spécialiste, "
    "obtenir un rendez-vous dans un délai raisonnable, accéder à des soins hospitaliers, bénéficier d'un "
    "accompagnement adapté lors de pathologies chroniques ou de situations de perte d'autonomie.")

add_paragraph_styled(doc,
    "En France, l'accès aux soins constitue un pilier du modèle de protection sociale fondé sur les principes "
    "de solidarité et d'universalité. Il est garanti par l'article L.1110-1 du Code de la santé publique qui "
    "pose le droit fondamental à la protection de la santé. La notion d'accompagnement « à tous les âges de la vie » "
    "traduit l'ambition d'une prise en charge globale, de la naissance au grand âge, incluant la prévention, "
    "le soin curatif, le suivi des maladies chroniques et l'accompagnement médico-social.")

add_paragraph_styled(doc,
    "Les enjeux actuels portent notamment sur les déserts médicaux, les délais d'attente, le reste à charge "
    "pour les patients, la coordination entre professionnels et le maintien d'une offre hospitalière de proximité.")

add_source_line(doc, "Sources : Code de la santé publique, DREES, Ministère de la Santé.")

add_separator(doc)

# =======================
# ENCADRÉ 1
# =======================

add_encadre(doc,
    "Le saviez-vous ?",
    [
        "**87,4 %** des Français se déclarent en bonne ou très bonne santé, mais **30,4 %** d'entre eux "
        "ont renoncé à au moins un soin pour raisons financières en 2023 (DREES, 2024).",
        "**6 millions** de Français vivent dans un « désert médical » avec moins de 2,5 consultations "
        "accessibles par an et par habitant (DREES, 2023).",
        "Le nombre de médecins généralistes a baissé de **6 %** entre 2012 et 2023, tandis que la population "
        "a augmenté de **3 %** sur la même période (CNOM, 2023).",
        "Le délai moyen pour obtenir un rendez-vous chez un ophtalmologue est de **80 jours** au niveau "
        "national, avec des écarts de 40 à plus de 150 jours selon les départements."
    ],
    "Sources : DREES, CNOM (Atlas démographie médicale), INSEE."
)

# =======================
# BLOC 2 — ANALYSE
# =======================

add_heading_styled(doc, "BLOC 2 — L'analyse de la consultation", level=2)

add_heading_styled(doc, "Volume et place de la thématique", level=3)

add_paragraph_styled(doc,
    "L'accès aux soins et l'accompagnement à tous les âges de la vie est la **2e thématique la plus investie** "
    "de la consultation, avec **87 611 verbatims validés** (sur 12 thématiques). Elle se situe juste derrière "
    "le « Financement et épargne » (88 092) et devant la « Prévention » (75 781). Ce volume massif traduit "
    "une préoccupation centrale et partagée par les répondants.")

add_table_simple(doc,
    ["Rang", "Thématique", "Verbatims"],
    [
        ["1", "Financement et épargne", "88 092"],
        ["2", "Accès aux soins et accompagnement", "87 611"],
        ["3", "Prévention", "75 781"],
        ["4", "Santé au travail", "70 639"],
        ["5", "Efficience", "62 770"],
    ]
)

add_heading_styled(doc, "Tonalité générale (analyse NLP automatisée)", level=3)

add_paragraph_styled(doc,
    "L'analyse de tonalité par classification automatique (modèle DistilCamemBERT, n = 60 verbatims "
    "échantillonnés) révèle un ton **majoritairement revendicatif** :")

add_tonality_bar(doc, "Revendicatif", 53.3, ROUGE_ACCENT)
add_tonality_bar(doc, "Témoignage vécu", 11.7, BLEU_ACCENT)
add_tonality_bar(doc, "Inquiétude", 11.7, ORANGE_ACCENT)
add_tonality_bar(doc, "Constructif", 10.0, VERT_ACCENT)
add_tonality_bar(doc, "Indignation", 8.3, ROUGE_ACCENT)
add_tonality_bar(doc, "Satisfaction", 5.0, VERT_ACCENT)

add_paragraph_styled(doc,
    "**Différences par public :** Les citoyens expriment davantage d'**inquiétude** (20 % vs 3,3 % chez les pros) "
    "et de **témoignage vécu** (16,7 % vs 6,7 %). Les professionnels sont plus **constructifs** (16,7 % vs 3,3 %) "
    "tout en restant majoritairement revendicatifs (56,7 %).",
    space_before=Pt(8))

add_heading_styled(doc, "Formulations dominantes (TF-IDF)", level=3)

add_paragraph_styled(doc,
    "L'analyse des formulations par pondération TF-IDF fait ressortir les termes les plus caractéristiques :")

add_paragraph_styled(doc,
    "**santé** (1,37) — **urgences** (1,20) — **système** (0,86) — **soins** (0,70) — **accès** (0,67) — "
    "**accès soins** (0,62) — **médecin** (0,61) — **système santé** (0,60) — **professionnels** (0,57) — "
    "**médecins** (0,52)",
    size=9, italic=True, color=BLEU_ACCENT, alignment=WD_ALIGN_PARAGRAPH.CENTER)

add_paragraph_styled(doc,
    "Le champ lexical dominant articule les notions d'**accès**, de **système de santé** et de "
    "**professionnels/médecins**, confirmant que les contributions se concentrent sur les difficultés "
    "structurelles d'accès au parcours de soins.")

add_source_line(doc, "Source : Consultation — toutes questions — analyse TF-IDF et classification NLP (DistilCamemBERT).")

add_separator(doc)

# =======================
# BLOC 3 — ENJEUX
# =======================

add_heading_styled(doc, "BLOC 3 — Les enjeux qui ressortent le plus", level=2)

add_paragraph_styled(doc,
    "L'analyse croisée du référentiel sémantique et du scoring composite (volume, transversalité, "
    "richesse sémantique, profondeur) identifie **5 enjeux majeurs** :")

# Enjeu 1
add_heading_styled(doc, "1. L'accès aux soins et à l'accompagnement", level=3)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.LEFT
p.paragraph_format.space_after = Pt(4)
run = p.add_run("Score : 0,74 — 16 478 verbatims ")
set_font(run, size=10, bold=True, color=ORANGE_ACCENT)
run2 = p.add_run("(Analyse 342)")
set_font(run2, size=9, italic=True, color=GRIS_SOURCE)

add_paragraph_styled(doc,
    "Enjeu dominant et transversal. Les difficultés d'accès à un professionnel de santé constituent le cœur "
    "des préoccupations : trouver un spécialiste (3 381 vb), un généraliste (1 941 vb), un médecin traitant "
    "(1 607 vb), un dermatologue (1 501 vb). Les délais d'attente (2 062 vb), les situations particulières "
    "(examens, soins dentaires, accompagnement psy) et le coût des soins (857 vb) complètent ce bloc massif.")

# Enjeu 2
add_heading_styled(doc, "2. Le soutien ressenti par les professionnels de santé", level=3)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.LEFT
p.paragraph_format.space_after = Pt(4)
run = p.add_run("Score : 0,43 — 6 657 verbatims ")
set_font(run, size=10, bold=True, color=ORANGE_ACCENT)
run2 = p.add_run("(Analyse 341)")
set_font(run2, size=9, italic=True, color=GRIS_SOURCE)

add_paragraph_styled(doc,
    "Les citoyens témoignent du rôle central de leur médecin traitant (4 112 vb), des spécialistes (1 377 vb) "
    "et du personnel paramédical (665 vb). Ce soutien est vécu comme un ancrage essentiel dans le parcours de soins.")

# Enjeu 3
add_heading_styled(doc, "3. Les moments-clé et pathologies", level=3)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.LEFT
p.paragraph_format.space_after = Pt(4)
run = p.add_run("Score : 0,43 — 5 982 verbatims ")
set_font(run, size=10, bold=True, color=ORANGE_ACCENT)
run2 = p.add_run("(Analyse 341)")
set_font(run2, size=9, italic=True, color=GRIS_SOURCE)

add_paragraph_styled(doc,
    "Les contributions documentent des expériences vécues lors de moments critiques : hospitalisations et "
    "interventions (2 274 vb), maladies graves ou chroniques (1 574 vb), qui cristallisent les attentes "
    "en matière de qualité de prise en charge.")

# Enjeu 4
add_heading_styled(doc, "4. Un accès aux soins pour tous sur le territoire", level=3)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.LEFT
p.paragraph_format.space_after = Pt(4)
run = p.add_run("Score : 0,42 — 6 657 verbatims ")
set_font(run, size=10, bold=True, color=ORANGE_ACCENT)
run2 = p.add_run("(Analyse 439 — professionnels)")
set_font(run2, size=9, italic=True, color=GRIS_SOURCE)

add_paragraph_styled(doc,
    "Enjeu porté prioritairement par les **professionnels de santé** : améliorer l'accès aux soins (5 002 vb), "
    "former davantage de professionnels (889 vb), réduire le coût d'accès (649 vb). Traduit une vision "
    "systémique portée par les acteurs du soin.")

# Enjeu 5
add_heading_styled(doc, "5. Maîtriser les dépenses et lutter contre le gaspillage", level=3)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.LEFT
p.paragraph_format.space_after = Pt(4)
run = p.add_run("Score : 0,39 — 4 726 verbatims ")
set_font(run, size=10, bold=True, color=ORANGE_ACCENT)
run2 = p.add_run("(Analyse 437 — Vos idées)")
set_font(run2, size=9, italic=True, color=GRIS_SOURCE)

add_paragraph_styled(doc,
    "Enjeu transversal touchant à la soutenabilité du système : contrôle des fraudes, distribution au juste "
    "besoin des médicaments, rationalisation des parcours de soins.")

add_source_line(doc, "Source : Consultation — scoring composite : 50 % volume + 20 % transversalité + 20 % richesse sémantique + 10 % profondeur.")

add_separator(doc)

# =======================
# BLOC 4 — CONSENSUS
# =======================

add_heading_styled(doc, "BLOC 4 — Consensus : les points d'accord forts", level=2)

add_paragraph_styled(doc,
    "L'analyse statistique croisée (test du Chi², p < 0,001) entre citoyens (n = 28 259) et professionnels "
    "(n = 2 346) identifie **4 zones de convergence** où les deux publics s'expriment dans des proportions comparables :")

add_heading_styled(doc, "Mieux contrôler les fraudes", level=3)
add_paragraph_styled(doc,
    "Citoyens : 5,49 % | Professionnels : 6,14 % — écart : **0,65 pt**. "
    "Convergence la plus forte : les deux publics s'accordent sur le contrôle des abus dans le système de santé.")

add_heading_styled(doc, "Contraindre l'installation des professionnels de santé", level=3)
add_paragraph_styled(doc,
    "Citoyens : 2,93 % | Professionnels : 3,15 % — écart : **0,22 pt**. "
    "Convergence quasi parfaite sur la régulation de l'installation en zones sous-dotées (déserts médicaux).")

add_heading_styled(doc, "Augmenter les effectifs et la formation", level=3)
add_paragraph_styled(doc,
    "Citoyens : 3,61 % | Professionnels : 6,22 % — écart : **2,61 pts**. "
    "Accord transversal sur le besoin de former davantage de professionnels de santé.")

add_heading_styled(doc, "Responsabiliser les citoyens et les professionnels", level=3)
add_paragraph_styled(doc,
    "Citoyens : 2,94 % | Professionnels : 5,75 % — écart : **2,81 pts**. "
    "Consensus sur la nécessité d'une responsabilisation partagée des acteurs du système.")

add_paragraph_styled(doc,
    "Ces convergences dessinent un socle partagé autour de la **régulation** (fraudes, installation), "
    "de la **formation** (effectifs) et de la **responsabilisation** mutuelle.",
    bold=True, space_before=Pt(8))

add_source_line(doc, "Source : Consultation — analyse croisée Chi² (χ² = 15 278,69, ddl = 21, p < 0,001).")

add_separator(doc)

# =======================
# ENCADRÉ 2
# =======================

add_encadre(doc,
    "Le saviez-vous ?",
    [
        "La France compte **3,2 médecins** pour 1 000 habitants, contre 4,5 en Allemagne et 4,1 en Autriche "
        "(OCDE, Panorama de la santé, 2023).",
        "**72 %** des communes françaises n'ont aucun médecin généraliste installé sur leur territoire "
        "(INSEE, 2023).",
        "Le reste à charge moyen des ménages en santé est de **210 €** par personne et par an, mais atteint "
        "**1 500 €** pour les 10 % les plus consommateurs de soins (DREES, 2024).",
        "Les infirmiers libéraux réalisent plus de **1 milliard** d'actes par an, faisant d'eux le premier "
        "réseau de soins de proximité."
    ],
    "Sources : OCDE, INSEE, DREES, Assurance Maladie."
)

# =======================
# BLOC 5 — DISSENSUS
# =======================

add_heading_styled(doc, "BLOC 5 — Dissensus : les points de désaccord", level=2)

add_paragraph_styled(doc,
    "L'analyse Chi² révèle **18 divergences significatives** entre citoyens et professionnels. "
    "Les plus marquantes traduisent des différences structurelles de perspective.")

add_heading_styled(doc, "Les citoyens parlent de leur vécu", level=3)

add_paragraph_styled(doc, "**Surreprésentation chez les citoyens (absent chez les professionnels) :**")

add_table_simple(doc,
    ["Thème", "Citoyens", "Pros"],
    [
        ["Par mon médecin traitant / généraliste", "14,55 %", "0 %"],
        ["Pour trouver un spécialiste", "11,96 %", "0 %"],
        ["À l'hôpital public", "9,28 %", "0 %"],
        ["Lors d'une hospitalisation", "8,05 %", "0 %"],
        ["Les délais d'attente", "7,30 %", "0 %"],
    ]
)

add_heading_styled(doc, "Les professionnels portent une vision systémique", level=3)

add_paragraph_styled(doc, "**Surreprésentation chez les professionnels (absent chez les citoyens) :**")

add_table_simple(doc,
    ["Thème", "Citoyens", "Pros"],
    [
        ["Renforcer le financement et la prévention", "0 %", "11,81 %"],
        ["Renforcer la reconnaissance des pros", "0 %", "11,68 %"],
        ["Simplifier les démarches admin.", "0 %", "6,73 %"],
        ["Responsabiliser patients et pros", "0 %", "6,14 %"],
        ["Mieux rémunérer les professionnels", "0 %", "5,16 %"],
    ]
)

add_heading_styled(doc, "Les tensions sur les thèmes partagés", level=3)

add_table_simple(doc,
    ["Thème", "Citoyens", "Pros", "Écart"],
    [
        ["Faciliter l'accès aux soins pour tous", "3,66 %", "12,87 %", "-9,21 pts"],
        ["Développer la prévention", "3,24 %", "10,40 %", "-7,16 pts"],
        ["Préserver le système de protection", "5,82 %", "10,53 %", "-4,70 pts"],
    ]
)

add_paragraph_styled(doc,
    "Sur ces thèmes **partagés**, les professionnels s'y investissent **2 à 3 fois plus** que les citoyens, "
    "traduisant une vision plus systémique et politique du système de santé.")

add_source_line(doc, "Source : Consultation — analyse croisée Chi² par segment (χ² = 15 278,69, ddl = 21, p < 0,001).")

add_separator(doc)

# =======================
# BLOC 6 — FOCUS PAR PUBLICS
# =======================

add_heading_styled(doc, "BLOC 6 — Focus par publics", level=2)

# --- CITOYENS ---
add_heading_styled(doc, "Citoyens", level=3, color=BLEU_FONCE, size=13)

p = doc.add_paragraph()
p.paragraph_format.space_after = Pt(4)
run = p.add_run("Ce qu'ils expriment en priorité :")
set_font(run, size=10, bold=True, color=BLEU_ACCENT)

add_bullet_list(doc, [
    "Les **difficultés concrètes d'accès** : trouver un médecin, délais d'attente, éloignement géographique",
    "Le **coût** : dépassements d'honoraires, reste à charge, prix des mutuelles",
    "Les **expériences vécues** : urgences, hospitalisations, maladies chroniques, renoncement aux soins"
])

p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(8)
p.paragraph_format.space_after = Pt(4)
run = p.add_run("Leurs attentes :")
set_font(run, size=10, bold=True, color=BLEU_ACCENT)

add_bullet_list(doc, [
    "Trouver un médecin traitant et des spécialistes dans un délai raisonnable",
    "Réduire les restes à charge et améliorer les remboursements",
    "Maintenir et renforcer l'hôpital public de proximité",
    "Accéder à des soins de qualité quel que soit le territoire"
])

p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(8)
p.paragraph_format.space_after = Pt(4)
run = p.add_run("Les freins perçus :")
set_font(run, size=10, bold=True, color=BLEU_ACCENT)

add_bullet_list(doc, [
    "Déserts médicaux et pénurie de médecins",
    "Complexité administrative et opacité des remboursements",
    "Sentiment d'un système « à deux vitesses » entre riches et précaires"
])

p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(8)
p.paragraph_format.space_after = Pt(4)
run = p.add_run("Tonalité dominante :")
set_font(run, size=10, bold=True, color=BLEU_ACCENT)

add_paragraph_styled(doc,
    "Revendicatif (50 %), avec une forte composante d'**inquiétude** (20 %) et de **témoignage vécu** (16,7 %).")

# --- PROFESSIONNELS ---
add_heading_styled(doc, "Professionnels de santé", level=3, color=BLEU_FONCE, size=13)

p = doc.add_paragraph()
p.paragraph_format.space_after = Pt(4)
run = p.add_run("Ce qu'ils mettent en avant :")
set_font(run, size=10, bold=True, color=BLEU_ACCENT)

add_bullet_list(doc, [
    "Une **vision systémique** : préserver le modèle de protection sociale, garantir l'accès sur tout le territoire",
    "La **prévention** comme levier prioritaire (11,81 %)",
    "La **reconnaissance** de leur métier et de leurs conditions d'exercice (11,68 %)"
])

p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(8)
p.paragraph_format.space_after = Pt(4)
run = p.add_run("Leurs attentes :")
set_font(run, size=10, bold=True, color=BLEU_ACCENT)

add_bullet_list(doc, [
    "Simplification des démarches administratives (6,73 %)",
    "Meilleure rémunération (5,16 %) et reconnaissance du métier",
    "Augmentation des effectifs et amélioration de la formation",
    "Aller vers le 100 % Sécu (3,41 %)"
])

p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(8)
p.paragraph_format.space_after = Pt(4)
run = p.add_run("Les contraintes identifiées :")
set_font(run, size=10, bold=True, color=BLEU_ACCENT)

add_bullet_list(doc, [
    "Charge administrative excessive",
    "Manque de reconnaissance et d'attractivité des métiers de santé",
    "Insuffisance des effectifs face à la demande",
    "Précarité financière de certains professionnels libéraux"
])

p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(8)
p.paragraph_format.space_after = Pt(4)
run = p.add_run("Tonalité dominante :")
set_font(run, size=10, bold=True, color=BLEU_ACCENT)

add_paragraph_styled(doc,
    "Revendicatif (56,7 %), mais plus **constructif** (16,7 %) que les citoyens.")

add_source_line(doc, "Source : Consultation — focus par segment, analyse NLP par public.")

add_separator(doc)

# =======================
# BLOC 7 — VERBATIMS REPRÉSENTATIFS
# =======================

add_heading_styled(doc, "BLOC 7 — Verbatims représentatifs", level=2)

add_heading_styled(doc, "Citoyens", level=3, color=BLEU_FONCE, size=12)

add_verbatim(doc,
    "Qu'on arrive à trouver l'équilibre dans notre système de santé, permettant une santé accessible "
    "mais pas aux dépens des soignants",
    "— Citoyen, sélection MMR (similarité au centroïde : 0,83)")

add_verbatim(doc,
    "Il faut 6 mois pour avoir un rdv chez mon médecin. Je vis dans un désert médical.",
    "— Citoyen, analyse de tonalité : témoignage vécu")

add_verbatim(doc,
    "Difficultés à trouver un médecin traitant, un dentiste, et une gynécologue, et surtout à trouver "
    "des professionnels de santé compétents et avec qui on peut échanger aisément.",
    "— Citoyen, contexte : difficultés rencontrées")

add_heading_styled(doc, "Professionnels", level=3, color=BLEU_FONCE, size=12)

add_verbatim(doc,
    "Privilégier l'accès aux soins plutôt que le rendement économique",
    "— Professionnel, sélection MMR (similarité au centroïde : 0,80)")

add_verbatim(doc,
    "Adapter la formation des professionnels de santé pour que le système produise les professionnels "
    "dont le pays a besoin",
    "— Professionnel, sélection MMR (similarité au centroïde : 0,77)")

add_verbatim(doc,
    "Remettre la santé au centre : fidéliser les professionnels, les former, les reconnaître",
    "— Professionnel, contexte : vœux et espoirs")

add_source_line(doc, "Source : Consultation — sélection MMR (λ = 0,6) et échantillonnage par contexte.")

add_separator(doc)

# =======================
# BLOC 8 — PISTES DE SOLUTION
# =======================

add_heading_styled(doc, "BLOC 8 — Les pistes de solution proposées", level=2)

# Avertissement
p_warn = doc.add_paragraph()
p_warn.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
p_warn.paragraph_format.space_after = Pt(8)
pPr = p_warn._element.get_or_add_pPr()
pBdr = parse_xml(
    f'<w:pBdr {nsdecls("w")}>'
    f'  <w:left w:val="single" w:sz="12" w:space="8" w:color="E67E22"/>'
    f'</w:pBdr>'
)
pPr.append(pBdr)
run = p_warn.add_run("Les propositions ci-dessous sont exclusivement issues des contributions des participants. "
                      "Aucune recommandation interne n'a été ajoutée.")
set_font(run, size=9, italic=True, bold=True, color=GRIS_SOURCE)

# Mesures organisationnelles
add_heading_styled(doc, "Mesures organisationnelles", level=3)
add_bullet_list(doc, [
    "**Réorganiser le système de santé** (1 790 verbatims) : maisons de santé pluriprofessionnelles, "
    "décloisonnement ville-hôpital, coordination entre acteurs",
    "**Améliorer la gouvernance** (311 verbatims) : simplifier les circuits de décision, renforcer la démocratie sanitaire",
    "**Réduire les délais d'attente** : télémédecine, accès direct à certains spécialistes"
])

# Mesures financières
add_heading_styled(doc, "Mesures financières", level=3)
add_bullet_list(doc, [
    "**Réajuster le financement** (1 864 verbatims) : revoir le modèle ne reposant pas sur les seuls salariés et actifs",
    "**Maîtriser les dépenses** (4 726 verbatims) : délivrance de médicaments à l'unité, lutte contre les prescriptions "
    "inutiles, contrôle des fraudes",
    "**Revaloriser les métiers** (2 090 verbatims) : meilleure rémunération, attractivité des carrières",
    "**Aller vers le 100 % Sécu** (80 verbatims pros) : supprimer le recours obligatoire aux mutuelles"
])

# Mesures réglementaires
add_heading_styled(doc, "Mesures réglementaires", level=3)
add_bullet_list(doc, [
    "**Contraindre l'installation** en zones sous-dotées : obligation d'exercice pour les jeunes diplômés",
    "**Supprimer les dépassements d'honoraires** (209 verbatims) et encadrer les tarifs",
    "**Préserver le caractère public et non lucratif** (946 verbatims) : limiter la marchandisation de la santé"
])

# Mesures éducatives
add_heading_styled(doc, "Mesures éducatives et préventives", level=3)
add_bullet_list(doc, [
    "**Renforcer la prévention** (2 329 verbatims) : prévention dès le plus jeune âge, actions de dépistage",
    "**Augmenter les effectifs et la formation** (convergence citoyens-pros) : ouvrir les numerus clausus",
    "**Responsabiliser citoyens et professionnels** : éducation à la santé, lutte contre les comportements à risque"
])

# Innovations
add_heading_styled(doc, "Innovations et outils numériques", level=3)
add_bullet_list(doc, [
    "**Développer le numérique** (345 verbatims) : téléconsultation, dossier médical partagé, aide au diagnostic",
    "**Adapter la prise en charge** (432 verbatims) : médecines complémentaires, approches personnalisées"
])

add_source_line(doc, "Source : Consultation — questions « Vos idées » Q46/Q84 — analyse sémantique 437.")

add_separator(doc)

# =======================
# BLOC 9 — VERBATIMS SOLUTIONS
# =======================

add_heading_styled(doc, "BLOC 9 — Verbatims proposant des solutions concrètes", level=2)

add_heading_styled(doc, "Citoyens", level=3, color=BLEU_FONCE, size=12)

add_verbatim(doc,
    "Simplifier l'accès aux études de santé pour diminuer le recours aux soignants étrangers, obliger les "
    "jeunes diplômés à s'installer dans les déserts médicaux.",
    "— Citoyen, sélection MMR (similarité : 0,69)")

add_verbatim(doc,
    "Réduire, voire supprimer, les écarts de tarifs entre établissements publics et établissements privés. "
    "Si les très riches n'avaient pas la possibilité de se faire soigner là où personne d'autre ne peut, "
    "ils contribueraient volontairement à la sécurité sociale.",
    "— Citoyen, question « Vos idées »")

add_verbatim(doc,
    "Rendre plus attractifs les métiers de soin et d'aide aux personnes pour rouvrir des lits, voire des "
    "hôpitaux, et avoir plus de proximité avec les soignants, sans que cela nous coûte plus cher",
    "— Citoyen, question « Vos idées »")

add_heading_styled(doc, "Professionnels", level=3, color=BLEU_FONCE, size=12)

add_verbatim(doc,
    "Trouver un système encourageant ou contraignant les professionnels de santé à mieux se répartir sur "
    "le territoire (déserts médicaux vs zones surdotées)",
    "— Professionnel, question « Vos idées »")

add_verbatim(doc,
    "Réduire les gaspillages à la délivrance de médicaments (exemple : ne pas donner le maximum de boîtes "
    "de paracétamol si c'est prescrit « en cas de douleurs », donner au compte-goutte).",
    "— Professionnel, question « Vos idées »")

add_verbatim(doc,
    "Redonner l'envie de soigner, d'accompagner, de soutenir le patient dans de bonnes conditions.",
    "— Professionnel, sélection MMR (similarité : 0,74)")

add_source_line(doc, "Source : Consultation — sélection MMR et questions « Vos idées » (Q46 citoyens, Q84 professionnels).")

# =======================
# COLOPHON
# =======================

add_separator(doc)

p_colophon = doc.add_paragraph()
p_colophon.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_colophon.paragraph_format.space_before = Pt(12)
run = p_colophon.add_run("Fiche produite à partir de la consultation « États Généraux de la Santé et de la Protection Sociale »")
set_font(run, size=9, italic=True, color=GRIS_SOURCE)

p_colophon2 = doc.add_paragraph()
p_colophon2.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p_colophon2.add_run("Données : référentiel sémantique (analyses 341, 342, 420, 437, 439) et base pg-mt")
set_font(run, size=9, italic=True, color=GRIS_SOURCE)

p_colophon3 = doc.add_paragraph()
p_colophon3.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p_colophon3.add_run("Enrichissements NLP : TF-IDF, scoring composite, Chi², DistilCamemBERT (tonalité), MMR (verbatims)")
set_font(run, size=9, italic=True, color=GRIS_SOURCE)

p_colophon4 = doc.add_paragraph()
p_colophon4.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p_colophon4.add_run("Février 2026 — v2")
set_font(run, size=9, bold=True, color=BLEU_ACCENT)

# === SAUVEGARDE ===
output_path = "/Volumes/Extreme SSD/bluenove 2025/Recherche/test1102/Fiche_thematique_Acces_aux_soins_v2.docx"
doc.save(output_path)
print(f"Document sauvegardé : {output_path}")
