#!/usr/bin/env python3
"""
Génère la fiche thématique Accès aux soins et accompagnement au format DOCX avec style bluenove.
Police : Montserrat. Texte justifié. Couleurs bluenove.
"""

from docx import Document
from docx.shared import Pt, Cm, Inches, RGBColor, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_ORIENT
from docx.oxml.ns import qn, nsdecls
from docx.oxml import parse_xml
import re

# === COULEURS BLUENOVE ===
BLEU_FONCE = RGBColor(0x1B, 0x3A, 0x5C)      # #1B3A5C - titres principaux
BLEU_ACCENT = RGBColor(0x00, 0x71, 0xCE)      # #0071CE - titres secondaires
BLEU_CLAIR_BG = "D6EAF8"                       # fond encadrés
GRIS_TEXTE = RGBColor(0x33, 0x33, 0x33)        # #333333 - corps de texte
GRIS_SOURCE = RGBColor(0x66, 0x66, 0x66)       # #666666 - sources/italique
BLANC = RGBColor(0xFF, 0xFF, 0xFF)
BLEU_VERBATIM_BG = "EBF5FB"                    # fond verbatims
GRIS_CLAIR_BG = "F4F6F7"                       # fond alternatif
ORANGE_ACCENT = RGBColor(0xE6, 0x7E, 0x22)     # #E67E22 - accents chiffres

FONT_NAME = "Montserrat"

# === HELPERS ===

def set_font(run, name=FONT_NAME, size=None, bold=False, italic=False, color=None):
    """Configure une run avec les propriétés de police."""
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
    """Ajoute un paragraphe stylé."""
    p = doc.add_paragraph()
    p.alignment = alignment
    p.paragraph_format.space_after = space_after
    p.paragraph_format.space_before = space_before

    # Gérer le texte avec du gras inline (**texte**)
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
    """Ajoute un titre stylé."""
    sizes = {1: 20, 2: 15, 3: 12, 4: 11}
    if size is None:
        size = sizes.get(level, 11)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(18 if level <= 2 else 12)
    p.paragraph_format.space_after = Pt(8)

    # Ligne bleue au-dessus pour les titres de niveau 2
    if level == 2:
        p.paragraph_format.space_before = Pt(24)
        # Bordure supérieure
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
    """Ajoute un séparateur visuel."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(6)
    # Fine ligne
    pPr = p._element.get_or_add_pPr()
    pBdr = parse_xml(
        f'<w:pBdr {nsdecls("w")}>'
        f'  <w:bottom w:val="single" w:sz="4" w:space="1" w:color="0071CE"/>'
        f'</w:pBdr>'
    )
    pPr.append(pBdr)

def add_encadre(doc, title, bullets, source_text):
    """Ajoute un encadré 'Le saviez-vous ?' avec fond bleu clair."""
    # Tableau 1 cellule pour simuler l'encadré
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    cell = table.cell(0, 0)
    # Fond bleu clair
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{BLEU_CLAIR_BG}" w:val="clear"/>')
    cell._element.get_or_add_tcPr().append(shading)

    # Marges internes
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

    # Bordures
    tcBorders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        f'  <w:top w:val="single" w:sz="8" w:space="0" w:color="0071CE"/>'
        f'  <w:left w:val="single" w:sz="8" w:space="0" w:color="0071CE"/>'
        f'  <w:bottom w:val="single" w:sz="8" w:space="0" w:color="0071CE"/>'
        f'  <w:right w:val="single" w:sz="8" w:space="0" w:color="0071CE"/>'
        f'</w:tcBorders>'
    )
    tcPr.append(tcBorders)

    # Titre de l'encadré
    p_title = cell.paragraphs[0]
    p_title.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_title.paragraph_format.space_after = Pt(8)
    run = p_title.add_run(title)
    set_font(run, size=12, bold=True, color=BLEU_FONCE)

    # Bullets
    for bullet in bullets:
        p = cell.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.space_before = Pt(2)

        # Puce bleue
        run_bullet = p.add_run("\u2022  ")
        set_font(run_bullet, size=10, color=BLEU_ACCENT)

        # Texte avec gras
        parts = re.split(r'(\*\*.*?\*\*)', bullet)
        for part in parts:
            if part.startswith('**') and part.endswith('**'):
                run = p.add_run(part[2:-2])
                set_font(run, size=10, bold=True, color=BLEU_FONCE)
            else:
                run = p.add_run(part)
                set_font(run, size=10, color=GRIS_TEXTE)

    # Source
    p_src = cell.add_paragraph()
    p_src.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_src.paragraph_format.space_before = Pt(6)
    run = p_src.add_run(source_text)
    set_font(run, size=8, italic=True, color=GRIS_SOURCE)

    # Espacement après le tableau
    p_after = doc.add_paragraph()
    p_after.paragraph_format.space_before = Pt(2)
    p_after.paragraph_format.space_after = Pt(2)

def add_verbatim(doc, text, label=None):
    """Ajoute un verbatim avec style citation."""
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    cell = table.cell(0, 0)
    # Fond léger
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{BLEU_VERBATIM_BG}" w:val="clear"/>')
    cell._element.get_or_add_tcPr().append(shading)

    # Marges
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

    # Bordure gauche bleue épaisse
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

    # Guillemets + texte
    run_open = p.add_run("\u00AB ")
    set_font(run_open, size=10, italic=True, color=BLEU_ACCENT)
    run_text = p.add_run(text)
    set_font(run_text, size=10, italic=True, color=GRIS_TEXTE)
    run_close = p.add_run(" \u00BB")
    set_font(run_close, size=10, italic=True, color=BLEU_ACCENT)

    # Petit espacement
    p_after = doc.add_paragraph()
    p_after.paragraph_format.space_before = Pt(1)
    p_after.paragraph_format.space_after = Pt(3)

def add_bullet_list(doc, items, color=GRIS_TEXTE, bullet_color=BLEU_ACCENT):
    """Ajoute une liste à puces."""
    for item in items:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.left_indent = Cm(0.8)
        p.paragraph_format.first_line_indent = Cm(-0.4)

        run_bullet = p.add_run("\u2022  ")
        set_font(run_bullet, size=10, color=bullet_color)

        # Gérer le gras inline
        parts = re.split(r'(\*\*.*?\*\*)', item)
        for part in parts:
            if part.startswith('**') and part.endswith('**'):
                run = p.add_run(part[2:-2])
                set_font(run, size=10, bold=True, color=color)
            else:
                run = p.add_run(part)
                set_font(run, size=10, color=color)

def add_source_line(doc, text):
    """Ajoute une ligne de source en italique."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run(text)
    set_font(run, size=8.5, italic=True, color=GRIS_SOURCE)

def set_default_font(doc):
    """Configure la police par défaut du document."""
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
    """Configure la mise en page."""
    section = doc.sections[0]
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2)
    section.bottom_margin = Cm(2)
    section.left_margin = Cm(2.5)
    section.right_margin = Cm(2.5)

def add_header_footer(doc):
    """Ajoute en-tête et pied de page."""
    section = doc.sections[0]

    # En-tête
    header = section.header
    header.is_linked_to_previous = False
    p_header = header.paragraphs[0]
    p_header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = p_header.add_run("États Généraux de la Santé et de la Protection Sociale")
    set_font(run, size=8, italic=True, color=BLEU_ACCENT)

    # Bordure inférieure de l'en-tête
    pPr = p_header._element.get_or_add_pPr()
    pBdr = parse_xml(
        f'<w:pBdr {nsdecls("w")}>'
        f'  <w:bottom w:val="single" w:sz="4" w:space="4" w:color="0071CE"/>'
        f'</w:pBdr>'
    )
    pPr.append(pBdr)

    # Pied de page
    footer = section.footer
    footer.is_linked_to_previous = False
    p_footer = footer.paragraphs[0]
    p_footer.alignment = WD_ALIGN_PARAGRAPH.CENTER

    # Bordure supérieure
    pPr = p_footer._element.get_or_add_pPr()
    pBdr = parse_xml(
        f'<w:pBdr {nsdecls("w")}>'
        f'  <w:top w:val="single" w:sz="4" w:space="4" w:color="0071CE"/>'
        f'</w:pBdr>'
    )
    pPr.append(pBdr)

    run = p_footer.add_run("Fiche Thématique — Accès aux soins  |  ")
    set_font(run, size=8, color=GRIS_SOURCE)

    # Numéro de page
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


# ===========================
# CONSTRUCTION DU DOCUMENT
# ===========================

doc = Document()
set_default_font(doc)
setup_page(doc)
add_header_footer(doc)

# ---- PAGE DE TITRE ----

# Espacement haut
for _ in range(4):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(12)

# Titre principal
p_title = doc.add_paragraph()
p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_title.paragraph_format.space_after = Pt(4)
run = p_title.add_run("FICHE THÉMATIQUE")
set_font(run, size=28, bold=True, color=BLEU_FONCE)

# Ligne décorative
p_line = doc.add_paragraph()
p_line.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_line.paragraph_format.space_after = Pt(8)
run = p_line.add_run("━" * 30)
set_font(run, size=14, color=BLEU_ACCENT)

# Nom de la thématique
p_theme = doc.add_paragraph()
p_theme.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_theme.paragraph_format.space_after = Pt(24)
run = p_theme.add_run("Accès aux soins\net accompagnement")
set_font(run, size=36, bold=True, color=BLEU_ACCENT)

# Sous-titre consultation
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

# Chiffre clé sur la page de titre
p_chiffre = doc.add_paragraph()
p_chiffre.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_chiffre.paragraph_format.space_after = Pt(4)
run = p_chiffre.add_run("87 645")
set_font(run, size=32, bold=True, color=ORANGE_ACCENT)

p_chiffre_label = doc.add_paragraph()
p_chiffre_label.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_chiffre_label.paragraph_format.space_after = Pt(4)
run = p_chiffre_label.add_run("verbatims validés uniques")
set_font(run, size=12, color=GRIS_TEXTE)

p_rang = doc.add_paragraph()
p_rang.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_rang.paragraph_format.space_after = Pt(60)
run = p_rang.add_run("2e thématique la plus contributive")
set_font(run, size=11, bold=True, color=BLEU_ACCENT)

# Producteur
p_prod = doc.add_paragraph()
p_prod.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p_prod.add_run("bluenove")
set_font(run, size=12, bold=True, color=BLEU_FONCE)

# Saut de page
doc.add_page_break()

# =======================
# BLOC 1 — DÉFINITION
# =======================

add_heading_styled(doc, "BLOC 1 — Thématique : Définition", level=2)

add_paragraph_styled(doc,
    "L’accès aux soins désigne la capacité effective de chaque individu à obtenir les services de santé dont il a besoin, au bon moment, au bon endroit et à un coût supportable. Il englobe l’accès géographique (proximité de l’offre de soins), l’accès financier (reste à charge, dépassements d’honoraires), l’accès temporel (délais d’attente) et l’accès qualitatif (adéquation de la prise en charge aux besoins). L’accompagnement, quant à lui, recouvre l’ensemble des dispositifs de soutien qui permettent aux patients de naviguer dans le parcours de soins : orientation, coordination entre professionnels, aide administrative et soutien psychologique.")

add_paragraph_styled(doc,
    "En France, l’accès aux soins est un droit fondamental garanti par la Sécurité sociale depuis 1945. Pourtant, 87 % du territoire était classé en désert médical en 2024, et six millions de Français n’avaient pas de médecin traitant. Le nombre de médecins généralistes libéraux a chuté de 10 % entre 2012 et 2022, avant de connaître une légère reprise (+1 % au 1er janvier 2025, avec 100 000 généralistes en activité). Face à cette situation, le gouvernement a présenté en avril 2025 un Pacte de lutte contre les déserts médicaux, prévoyant notamment une mission de solidarité obligatoire pour les médecins libéraux dans 151 zones prioritaires.")

add_paragraph_styled(doc,
    "La problématique de l’accès aux soins se situe au croisement de plusieurs enjeux : démographie médicale, organisation territoriale, financement du système de santé, et évolution des besoins liée au vieillissement de la population et à l’augmentation des maladies chroniques.")

add_source_line(doc, "Sources : Ministère de la Santé (sante.gouv.fr), DREES, Pacte de lutte contre les déserts médicaux (avril 2025), Vie publique.")

add_separator(doc)

# =======================
# ENCADRÉ 1 — LE SAVIEZ-VOUS ?
# =======================

add_encadre(doc,
    "Le saviez-vous ?",
    [
        "**87 %** du territoire français était classé en **désert médical** en 2024, et **6 millions de Français** n’avaient pas de médecin traitant.",
        "En 2024, **1 personne sur 3** a déclaré avoir **renoncé à se faire soigner**, notamment en raison des délais d’attente ou du coût des soins.",
        "Au 1er janvier 2025, **237 200 médecins** sont en activité en France. Selon les départements, la densité varie de **49 à 290 médecins pour 100 000 habitants**."
    ],
    "Sources : DREES, Démographie des professionnels de santé 2025 ; Ministère de la Santé, Pacte déserts médicaux 2025."
)

# =======================
# BLOC 2 — ANALYSE DE LA CONSULTATION
# =======================

add_heading_styled(doc, "BLOC 2 — L’analyse de la consultation", level=2)

add_heading_styled(doc, "Volume et place de la thématique", level=3)

add_paragraph_styled(doc,
    "L’accès aux soins et accompagnement mobilise **87 645 verbatims validés uniques** à travers 5 analyses sémantiques couvrant 6 questions de la consultation (Q14, Q16, Q46/idées, Q47/vœux, Q84/idées, Q85/vœux). Elle se positionne comme la **2e thématique la plus contributive** (juste après « Financement et épargne » avec 88 125 verbatims), et devant « Prévention » (75 815 verbatims).")

add_heading_styled(doc, "Intensité et répartition des contributions", level=3)

add_paragraph_styled(doc, "Les contributions se répartissent sur quatre grandes analyses actives :")

add_bullet_list(doc, [
    "**Analyse 439 — « Un vœu, un espoir pour les générations futures »** (Q47 + Q85) : 24 506 verbatims validés, la plus contributive",
    "**Analyse 342 — « Où avez-vous rencontré des difficultés ? »** (Q16) : 22 590 verbatims validés",
    "**Analyse 341 — « Où vous êtes-vous senti pleinement soutenu ? »** (Q14) : 21 596 verbatims validés",
    "**Analyse 437 — « Vos idées »** (Q46 + Q84) : 18 916 verbatims validés"
])

add_heading_styled(doc, "Formulations dominantes", level=3)

add_paragraph_styled(doc,
    "Les mots-clés les plus fréquents sont : **soin(s)**, **prise en charge**, **santé**, **professionnels**, **système**, **médecin**, **médical**, **soigner**, **personnes**, **faire**. Le champ lexical est centré sur la relation soignant-soigné et le fonctionnement du système de santé.")

add_heading_styled(doc, "Tonalité générale", level=3)

add_paragraph_styled(doc,
    "La tonalité est **contrastée** : elle mêle **reconnaissance et gratitude** envers les professionnels de santé (analyse 341 : expériences positives d’accompagnement) et **frustration voire colère** face aux dysfonctionnements du système (analyse 342 : déserts médicaux, délais insupportables, coûts). La dimension des vœux (analyse 439) révèle un **attachement profond** au modèle français de protection sociale, couplé à une **inquiétude** pour sa pérennité. Le ton est globalement **engagé et revendicatif**, avec une forte demande de solutions concrètes.")

add_source_line(doc, "Source : Consultation — toutes questions de la thématique (échelle clusters).")

add_separator(doc)

# =======================
# BLOC 3 — ENJEUX
# =======================

add_heading_styled(doc, "BLOC 3 — Les enjeux qui ressortent le plus", level=2)

add_paragraph_styled(doc, "Cinq enjeux majeurs émergent de l’analyse des groupes sémantiques :")

# Enjeu 1
add_heading_styled(doc, "1. L’accès aux médecins et spécialistes : la pénurie au quotidien", level=3)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.LEFT
p.paragraph_format.space_after = Pt(4)
run = p.add_run("~16 480 verbatims ")
set_font(run, size=10, bold=True, color=ORANGE_ACCENT)
run2 = p.add_run("(Analyse 342 — « Dans l’accès aux soins et à de l’accompagnement »)")
set_font(run2, size=9, italic=True, color=GRIS_SOURCE)

add_paragraph_styled(doc,
    "Premier enjeu massif : la difficulté à trouver un spécialiste (3 381 verbatims), un médecin généraliste (1 941), un médecin traitant (1 607), un dermatologue (1 501). Les participants témoignent d’une pénurie vécue au quotidien, y compris dans les grandes villes.")

# Enjeu 2
add_heading_styled(doc, "2. La préservation du modèle de protection sociale", level=3)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.LEFT
p.paragraph_format.space_after = Pt(4)
run = p.add_run("~6 140 verbatims ")
set_font(run, size=10, bold=True, color=ORANGE_ACCENT)
run2 = p.add_run("(Analyse 439 — « La préservation du modèle de protection sociale »)")
set_font(run2, size=9, italic=True, color=GRIS_SOURCE)

add_paragraph_styled(doc,
    "Les participants expriment un attachement viscéral au système de Sécurité sociale français et une inquiétude forte quant à sa pérennité pour les générations futures.")

# Enjeu 3
add_heading_styled(doc, "3. L’accès territorial : soigner partout, pour tous", level=3)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.LEFT
p.paragraph_format.space_after = Pt(4)
run = p.add_run("~6 660 verbatims ")
set_font(run, size=10, bold=True, color=ORANGE_ACCENT)
run2 = p.add_run("(Analyse 439 — « Un accès aux soins pour tous, sur l’ensemble du territoire »)")
set_font(run2, size=9, italic=True, color=GRIS_SOURCE)

add_paragraph_styled(doc,
    "La lutte contre les déserts médicaux, la réduction des inégalités territoriales et le maintien d’une offre de soins de proximité constituent un bloc de revendications puissant.")

# Enjeu 4
add_heading_styled(doc, "4. La qualité de la relation soignant-soigné", level=3)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.LEFT
p.paragraph_format.space_after = Pt(4)
run = p.add_run("~6 660 verbatims ")
set_font(run, size=10, bold=True, color=ORANGE_ACCENT)
run2 = p.add_run("(Analyse 341 — « Je me suis senti soutenu par les professionnels de santé »)")
set_font(run2, size=9, italic=True, color=GRIS_SOURCE)

add_paragraph_styled(doc,
    "En miroir des difficultés, les participants valorisent massivement la relation humaine avec leur médecin traitant (4 112 verbatims), les équipes hospitalières (2 623) et les spécialistes (1 377). L’écoute, la bienveillance et la compétence sont les marqueurs les plus cités.")

# Enjeu 5
add_heading_styled(doc, "5. Les délais d’attente et le parcours de soins", level=3)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.LEFT
p.paragraph_format.space_after = Pt(4)
run = p.add_run("~2 060 verbatims ")
set_font(run, size=10, bold=True, color=ORANGE_ACCENT)
run2 = p.add_run("(Analyse 342 — « Les délais d’attente »)")
set_font(run2, size=9, italic=True, color=GRIS_SOURCE)

add_paragraph_styled(doc,
    "Les temps d’attente pour obtenir un rendez-vous ou une place en établissement sont dénoncés comme un frein majeur, avec des témoignages de plusieurs mois voire plus d’un an d’attente.")

add_source_line(doc, "Source : Consultation — toutes questions (échelle clusters).")

add_separator(doc)

# =======================
# BLOC 4 — CONSENSUS
# =======================

add_heading_styled(doc, "BLOC 4 — Consensus : les points d’accord forts", level=2)

add_heading_styled(doc, "Le médecin traitant comme pilier du parcours de soins", level=3)
add_paragraph_styled(doc,
    "Le rôle central du médecin traitant/généraliste fait l’unanimité : 4 112 verbatims citoyens saluent le soutien reçu (analyse 341), tandis que 1 941 déplorent la difficulté à en trouver un (analyse 342). Citoyens et professionnels convergent sur la nécessité de renforcer ce maillon essentiel.")

add_heading_styled(doc, "L’urgence de lutter contre les déserts médicaux", level=3)
add_paragraph_styled(doc,
    "Les clusters « Améliorer l’offre de soin sur l’ensemble du territoire » (659 verbatims citoyens) et « Faciliter et améliorer l’accès aux soins pour tous » (1 035 citoyens + 431 professionnels dans analyse 439) confirment un consensus large. La pénurie de spécialistes est dénoncée sans contradiction.")

add_heading_styled(doc, "La préservation du système de Sécurité sociale", level=3)
add_paragraph_styled(doc,
    "Le cluster « Préserver notre système de protection sociale » rassemble 1 646 verbatims citoyens et 363 professionnels, sans opposition structurée de taille comparable.")

add_heading_styled(doc, "L’augmentation du nombre de professionnels de santé", level=3)
add_paragraph_styled(doc,
    "Le besoin d’augmenter les effectifs médicaux et paramédicaux (1 021 verbatims citoyens dans analyse 437, 206 professionnels) et la revalorisation des métiers (2 090 verbatims dans « Vos idées ») font consensus entre les deux publics.")

add_source_line(doc, "Source : Consultation — toutes questions (échelle clusters et verbatims).")

add_separator(doc)

# =======================
# ENCADRÉ 2 — LE SAVIEZ-VOUS ?
# =======================

add_encadre(doc,
    "Le saviez-vous ?",
    [
        "En avril 2025, le gouvernement a identifié **151 zones prioritaires** pour la mise en œuvre d’une **mission de solidarité obligatoire** des médecins libéraux, prévoyant jusqu’à **2 jours par mois** de consultations dans ces territoires.",
        "La DREES note une **dégradation continue de l’accessibilité aux médecins généralistes** en 2023, mais une **amélioration** pour les kinésithérapeutes, sages-femmes et chirurgiens-dentistes.",
        "Plus de **30 % des Français** vivaient en 2023 dans une **zone sous-dotée** en médecins généralistes, avec des **primo-installations en baisse** de 9,8 % en 2024."
    ],
    "Sources : Ministère de la Santé, Pacte déserts médicaux 2025 ; DREES, Accessibilité aux soins 2023 ; DREES, Démographie médicale 2025."
)

# =======================
# BLOC 5 — DISSENSUS
# =======================

add_heading_styled(doc, "BLOC 5 — Dissensus : les points de désaccord", level=2)

add_heading_styled(doc, "Contrainte à l’installation vs. liberté professionnelle", level=3)
add_paragraph_styled(doc,
    "Le cluster « Contraindre l’installation et le choix des pratiques des professionnels de santé » (828 verbatims citoyens) s’oppose au principe de liberté d’installation défendu par les professionnels. Les verbatims pros expriment la crainte que la contrainte produise l’effet inverse : « Pouvoir donner envie aux jeunes soignants de s’installer mais sans les obliger (cela n’aurait que l’effet contraire) ».")

add_heading_styled(doc, "100 % Sécu vs. maintien des mutuelles", level=3)
add_paragraph_styled(doc,
    "Le cluster « Aller vers le 100 % Sécu (supprimer les mutuelles et complémentaires santé) » (643 verbatims citoyens, 116 professionnels) porte une revendication structurée mais controversée, face à ceux qui défendent le rôle des complémentaires dans l’accès aux soins.")

add_heading_styled(doc, "Aide médicale d’État (AME) et accès des étrangers", level=3)
add_paragraph_styled(doc,
    "Le cluster « Supprimer l’AME » (536 verbatims citoyens) et les contributions sur le « tourisme médical » révèlent une tension sociétale forte, avec des positions polarisées entre solidarité universelle et restriction des bénéficiaires.")

add_heading_styled(doc, "Remboursement des médecines douces vs. déremboursement des soins de confort", level=3)
add_paragraph_styled(doc,
    "Des contributions plaident pour le remboursement de l’ostéopathie, la naturopathie et l’homéopathie, tandis que d’autres demandent le déremboursement des « soins de confort ». Ce clivage est structuré et récurrent.")

add_source_line(doc, "Source : Consultation — toutes questions (échelle clusters et verbatims).")

add_separator(doc)

# =======================
# BLOC 6 — FOCUS PAR PUBLICS
# =======================

add_heading_styled(doc, "BLOC 6 — Focus par publics", level=2)

# --- CITOYENS ---
add_heading_styled(doc, "Citoyens", level=3, color=BLEU_FONCE, size=13)

p = doc.add_paragraph()
p.paragraph_format.space_after = Pt(4)
run = p.add_run("Ce qu’ils valorisent :")
set_font(run, size=10, bold=True, color=BLEU_ACCENT)

add_bullet_list(doc, [
    "Le soutien du médecin traitant et du généraliste (4 112 verbatims)",
    "La qualité de la prise en charge hospitalière lors d’hospitalisations et interventions (2 274)",
    "L’écoute et la bienveillance des soignants (730)",
    "L’efficacité des dispositifs de prévention et dépistage (577)"
])

p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(8)
p.paragraph_format.space_after = Pt(4)
run = p.add_run("Leurs difficultés :")
set_font(run, size=10, bold=True, color=BLEU_ACCENT)

add_bullet_list(doc, [
    "Trouver un spécialiste (3 381), un généraliste (1 941), un médecin traitant (1 607), un dermatologue (1 501)",
    "Les délais d’attente (2 062) : de plusieurs mois à plus d’un an",
    "Le coût des soins : dépassements d’honoraires, restes à charge élevés (857)",
    "Les déserts médicaux, y compris en Île-de-France (533)",
    "Le passage aux urgences par défaut d’alternative (1 288)"
])

p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(8)
p.paragraph_format.space_after = Pt(4)
run = p.add_run("Leurs attentes :")
set_font(run, size=10, bold=True, color=BLEU_ACCENT)

add_bullet_list(doc, [
    "Un accès territorial équitable, la fin des déserts médicaux",
    "La préservation du système de Sécurité sociale (1 646)",
    "L’augmentation du nombre de médecins et la réduction des délais",
    "Des soins remboursés et accessibles financièrement"
])

# --- PROFESSIONNELS ---
add_heading_styled(doc, "Professionnels de santé", level=3, color=BLEU_FONCE, size=13)

p = doc.add_paragraph()
p.paragraph_format.space_after = Pt(4)
run = p.add_run("Ce qu’ils constatent :")
set_font(run, size=10, bold=True, color=BLEU_ACCENT)

add_bullet_list(doc, [
    "Un système trop orienté vers le curatif, pas assez vers la prévention",
    "Une charge administrative croissante éloignant du soin",
    "Un manque de reconnaissance et de valorisation des métiers"
])

p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(8)
p.paragraph_format.space_after = Pt(4)
run = p.add_run("Leurs attentes :")
set_font(run, size=10, bold=True, color=BLEU_ACCENT)

add_bullet_list(doc, [
    "Faciliter et améliorer l’accès aux soins pour tous (431 verbatims pros dans analyse 439)",
    "Renforcer les actions de prévention (409)",
    "Renforcer la reconnaissance des professionnels de santé (392)",
    "Simplifier les démarches administratives (213)",
    "Augmenter les effectifs et mieux rémunérer (206 + 181)",
    "Réduire les délais d’attente (165)"
])

add_source_line(doc, "Source : Consultation — toutes questions (clusters + verbatims) — questions spécifiques par public.")

add_separator(doc)

# =======================
# BLOC 7 — VERBATIMS REPRÉSENTATIFS
# =======================

add_heading_styled(doc, "BLOC 7 — Verbatims représentatifs", level=2)

add_heading_styled(doc, "Citoyens", level=3, color=BLEU_FONCE, size=12)

add_verbatim(doc,
    "Je vis dans un désert médical en Île-de-France. Suite au départ à la retraite de mon médecin traitant, je suis en déshérence médicale. Pas un médecin généraliste pour me prendre en consultation. Seuls moyens actuels : les petits bobos sont traités en téléconsultations, sinon ce sont directement les urgences.")

add_verbatim(doc,
    "Très difficile, même à Lyon, de trouver un médecin traitant, un gynécologue qui accepte de nouvelles patientes, un dermatologue.")

add_verbatim(doc,
    "Plus d’une année d’attente entre la demande de prise de RDV et l’obtention du RDV pour un examen du sommeil.")

add_heading_styled(doc, "Professionnels", level=3, color=BLEU_FONCE, size=12)

add_verbatim(doc,
    "Remettre le soin au centre, et surtout le patient. Ne pas laisser des administratifs dans un bureau contrôler et gérer des choses qu’ils ne connaissent pas et ne maîtrisent pas.")

add_verbatim(doc,
    "Faciliter l’accès aux soins, aux services administratifs de manière directe, en évitant le passage systématique par des boîtes vocales, des répondeurs, ce qui complexifie les situations et les patients les plus en difficulté stoppent les démarches.")

add_verbatim(doc,
    "J’espère que nous garderons notre sécurité sociale et que le nombre de médecins en France va augmenter.")

add_source_line(doc, "Source : Consultation — verbatims issus des clusters dominants.")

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
run = p_warn.add_run("Les propositions ci-dessous sont exclusivement issues des contributions des participants. Aucune recommandation interne n’a été ajoutée.")
set_font(run, size=9, italic=True, bold=True, color=GRIS_SOURCE)

# Mesures organisationnelles
add_heading_styled(doc, "Mesures organisationnelles", level=3)
add_bullet_list(doc, [
    "**Garantir l’accès aux soins pour toutes et tous** sur l’ensemble du territoire (2 201 verbatims dans « Vos idées »)",
    "Réduire les délais d’attente par la réorganisation des parcours de soins",
    "Développer les **maisons de santé pluridisciplinaires** et les équipes traitantes",
    "Faciliter l’accès aux soins de proximité : maintenir les établissements de proximité",
    "Développer la **téléconsultation** et les outils numériques de suivi"
])

# Mesures financières
add_heading_styled(doc, "Mesures financières", level=3)
add_bullet_list(doc, [
    "**Maîtriser les dépenses et lutter contre le gaspillage** (4 726 verbatims — 1er cluster « Vos idées »)",
    "Réajuster le financement de la protection sociale (1 864)",
    "Supprimer les dépassements d’honoraires",
    "Délivrer les médicaments à l’unité pour réduire le gaspillage (681)",
    "Sensibiliser au coût réel des soins"
])

# Mesures relatives aux effectifs
add_heading_styled(doc, "Mesures relatives aux effectifs", level=3)
add_bullet_list(doc, [
    "**Revaloriser les métiers de la santé, du social et du médico-social** (2 090 verbatims)",
    "**Augmenter les effectifs et la formation** des professionnels de santé (1 021)",
    "Augmenter le nombre de médecins et renforcer l’attractivité des territoires sous-dotés"
])

# Mesures réglementaires
add_heading_styled(doc, "Mesures réglementaires", level=3)
add_bullet_list(doc, [
    "Renforcer les contrôles et lutter contre les fraudes (1 550 citoyens + 625 dans vœux)",
    "Responsabiliser les citoyens et les professionnels (832)",
    "Simplifier les démarches administratives (594)"
])

# Vision systémique
add_heading_styled(doc, "Vision systémique", level=3)
add_bullet_list(doc, [
    "Préserver le modèle de protection sociale français pour les générations futures",
    "Adopter une vision systémique de la santé intégrant prévention, environnement et social (5 967)",
    "Renforcer la solidarité intergénérationnelle (673)"
])

add_source_line(doc, "Source : Consultation — questions « Vos idées » (Q46 citoyens, Q84 professionnels) et « Vœux » (Q47, Q85) — échelle clusters et verbatims.")

add_separator(doc)

# =======================
# BLOC 9 — VERBATIMS SOLUTIONS
# =======================

add_heading_styled(doc, "BLOC 9 — Verbatims proposant des solutions concrètes", level=2)

add_heading_styled(doc, "Citoyens", level=3, color=BLEU_FONCE, size=12)

add_verbatim(doc,
    "Faisons tout pour maintenir nos droits, pour que chacun et chacune ait un accès aux soins facile, libre et peu coûteux.")

add_verbatim(doc,
    "Former davantage de médecins généralistes pour un accès facile et rapide.")

add_verbatim(doc,
    "Moins d’attente dans un centre médical — on y vient car nous n’avons plus de médecin traitant.")

add_heading_styled(doc, "Professionnels", level=3, color=BLEU_FONCE, size=12)

add_verbatim(doc,
    "Soutenir les établissements de santé de proximité pour garantir un accès aux soins de proximité de qualité : les patients ne devraient plus faire 2h de route pour se faire soigner alors qu’un établissement de proximité devrait pouvoir proposer le même service de soins.")

add_verbatim(doc,
    "Adapter le système au vieillissement de la population : renforcer la gériatrie, le maintien à domicile, le soutien aux aidants, et repenser l’hébergement des seniors.")

add_verbatim(doc,
    "Impliquer le patient dans le constat du coût des soins en permettant la vérification de la réalité du soin par la délivrance systématique d’une facture.")

add_source_line(doc, "Source : Consultation — questions « Vos idées » (Q46 citoyens, Q84 professionnels) — verbatims issus des clusters « Accès aux soins » et « Vos idées ».")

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

# === SAUVEGARDE ===
output_path = "/Volumes/Extreme SSD/bluenove 2025/Recherche/test1102/Fiche_thematique_Acces_aux_soins.docx"
doc.save(output_path)
print(f"Document sauvegardé : {output_path}")
