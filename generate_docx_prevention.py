#!/usr/bin/env python3
"""
Génère la fiche thématique Prévention au format DOCX avec style bluenove.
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

    run = p_footer.add_run("Fiche Thématique — Prévention  |  ")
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
run = p_theme.add_run("Prévention")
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
run = p_chiffre.add_run("75 815")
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
    "La prévention en santé désigne l'ensemble des actions, attitudes, comportements et environnements de vie qui visent à éviter la survenue de maladies ou de traumatismes, à maintenir et à améliorer la santé des individus et des populations. Selon l'Organisation mondiale de la santé (OMS), elle s'inscrit dans une vision globale de la santé entendue comme un état de complet bien-être physique, mental et social, et non pas seulement comme l'absence de maladie.")

add_paragraph_styled(doc,
    "La prévention se décline en trois niveaux : la **prévention primaire** (éviter l'apparition de la maladie par l'éducation, la vaccination, l'hygiène de vie), la **prévention secondaire** (dépistage précoce et prise en charge rapide) et la **prévention tertiaire** (réduction des complications et des rechutes). En France, la politique de prévention repose sur le Plan national de santé publique « Priorité Prévention » et la Stratégie nationale de santé, qui ciblent la réduction des inégalités sociales et territoriales de santé, la promotion de comportements favorables (activité physique, alimentation, lutte contre les addictions) et l'action sur les déterminants environnementaux et professionnels.")

add_paragraph_styled(doc,
    "Le champ des comportements ayant un impact sur la santé est très large : exercice physique, sommeil, alimentation, consommation de substances, sociabilité. Les conditions de vie — en particulier de travail et de logement —, la qualité de l'environnement et de l'offre de services exercent également une influence déterminante, dont les effets se cumulent tout au long de la vie.")

add_source_line(doc, "Sources : OMS, Ministère de la Santé (sante.gouv.fr), Santé publique France, CESE.")

add_separator(doc)

# =======================
# ENCADRÉ 1 — LE SAVIEZ-VOUS ?
# =======================

add_encadre(doc,
    "Le saviez-vous ?",
    [
        "Le **tabac** tue **75 000 personnes par an** en France, soit environ 13 % des décès. Il constitue la **première cause de mortalité évitable** et la première cause de mortalité par cancer.",
        "En 2024, les **dépenses de prévention** ont progressé de seulement **+0,9 %**, après avoir chuté de **-50,4 %** entre 2021 et 2023 avec la sortie de la crise sanitaire Covid-19.",
        "La **dépense courante de santé** en France s'élève à **333 milliards d'euros** en 2024, dont les soins hospitaliers représentent 47 % (120,8 milliards)."
    ],
    "Sources : DREES, Comptes de la santé 2024 — Édition 2025 ; Programme national de lutte contre le tabac 2023-2027."
)

# =======================
# BLOC 2 — ANALYSE DE LA CONSULTATION
# =======================

add_heading_styled(doc, "BLOC 2 — L'analyse de la consultation", level=2)

add_heading_styled(doc, "Volume et place de la thématique", level=3)

add_paragraph_styled(doc,
    "La prévention mobilise **75 815 verbatims validés uniques** à travers 4 analyses sémantiques couvrant 5 questions de la consultation (Q44, Q45, Q46/idées, Q83, Q84/idées). Elle se positionne comme la **2e thématique la plus contributive**, juste après « Accès aux soins et accompagnement » (87 645 verbatims) et loin devant « Risques santé, prévoyance, perte d'autonomie » (33 280 verbatims).")

add_heading_styled(doc, "Intensité et répartition des contributions", level=3)

add_paragraph_styled(doc, "Les contributions se répartissent principalement sur deux grandes questions :")

add_bullet_list(doc, [
    "**Q45 — « Que faudrait-il faire pour mieux prendre soin de la santé mentale ? »** : 28 558 verbatims validés, la question la plus contributive de la thématique",
    "**Q44 — « Si vous vouliez changer certaines habitudes pour protéger votre santé, de quoi auriez-vous besoin ? »** : 21 015 verbatims validés",
    "**Q83 — Actions de prévention mises en place par les professionnels** : 7 292 verbatims validés",
    "**Analyse 437 — « Vos idées »** (questions Q46 et Q84) : 18 916 verbatims validés, dont le cluster « Renforcer la prévention » rassemble 2 329 contributions"
])

add_heading_styled(doc, "Formulations dominantes", level=3)

add_paragraph_styled(doc,
    "Les mots-clés les plus fréquents dans les groupes sémantiques de la thématique sont : **santé**, **mieux**, **enfants**, **environnement**, **développer**, **soins**, **encourager**, **faciliter**, **favoriser**, **travail**. Ces termes révèlent une approche résolument tournée vers l'action et l'amélioration.")

add_heading_styled(doc, "Tonalité générale", level=3)

add_paragraph_styled(doc,
    "La tonalité dominante est **constructive et propositionnelle**. Les participants formulent des besoins concrets (accompagnement personnalisé, accès au sport, information), des attentes précises envers le système de santé (remboursements, formation des professionnels, éducation à la santé) et des propositions d'action (prévention dès l'école, développement du sport-santé). On note également une dimension **revendicative mesurée**, portant sur le manque de moyens alloués à la prévention et les inégalités d'accès. Quelques contributions expriment un sentiment de lassitude face à des politiques jugées insuffisantes.")

add_source_line(doc, "Source : Consultation — toutes questions de la thématique (échelle clusters).")

add_separator(doc)

# =======================
# BLOC 3 — ENJEUX
# =======================

add_heading_styled(doc, "BLOC 3 — Les enjeux qui ressortent le plus", level=2)

add_paragraph_styled(doc, "Cinq enjeux majeurs émergent de l'analyse des groupes sémantiques de la thématique :")

# Enjeu 1
add_heading_styled(doc, "1. Accompagnement personnalisé et conseil individualisé", level=3)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.LEFT
p.paragraph_format.space_after = Pt(4)
run = p.add_run("~11 970 verbatims ")
set_font(run, size=10, bold=True, color=ORANGE_ACCENT)
run2 = p.add_run("(Analyse 373 — « Les besoins en termes de modalités »)")
set_font(run2, size=9, italic=True, color=GRIS_SOURCE)

add_paragraph_styled(doc,
    "Le premier enjeu porte sur la demande massive d'un accompagnement de proximité et individualisé : conseils du médecin traitant, suivi adapté à la pratique sportive, conseil nutritionnel et diététique, accompagnement dans la gestion du stress et des addictions.")

# Enjeu 2
add_heading_styled(doc, "2. Accès aux soins de santé mentale et qualité de la prise en charge", level=3)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.LEFT
p.paragraph_format.space_after = Pt(4)
run = p.add_run("~10 620 verbatims ")
set_font(run, size=10, bold=True, color=ORANGE_ACCENT)
run2 = p.add_run("(Analyse 374 — « L'accès au soin et qualité de la prise en charge »)")
set_font(run2, size=9, italic=True, color=GRIS_SOURCE)

add_paragraph_styled(doc,
    "Les participants expriment un besoin urgent d'augmenter le nombre de spécialistes (psychologues, psychiatres), de faciliter l'accès aux soins en santé mentale, de mieux rembourser les consultations psychologiques et d'augmenter les capacités d'accueil des structures.")

# Enjeu 3
add_heading_styled(doc, "3. Prévention, sensibilisation et éducation à la santé", level=3)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.LEFT
p.paragraph_format.space_after = Pt(4)
run = p.add_run("~13 550 verbatims cumulés ")
set_font(run, size=10, bold=True, color=ORANGE_ACCENT)
run2 = p.add_run("(Analyses 373 + 374)")
set_font(run2, size=9, italic=True, color=GRIS_SOURCE)

add_paragraph_styled(doc,
    "L'éducation à la santé dès le plus jeune âge (école), l'information et la sensibilisation du public, la lutte contre la stigmatisation des troubles psychiques et la formation des professionnels constituent un bloc majeur de contributions. Le message est clair : la prévention passe d'abord par le savoir et la pédagogie.")

# Enjeu 4
add_heading_styled(doc, "4. Modes de vie et bien-être individuel", level=3)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.LEFT
p.paragraph_format.space_after = Pt(4)
run = p.add_run("~5 660 verbatims ")
set_font(run, size=10, bold=True, color=ORANGE_ACCENT)
run2 = p.add_run("(Analyse 374 — « Les modes de vie & bien-être individuel »)")
set_font(run2, size=9, italic=True, color=GRIS_SOURCE)

add_paragraph_styled(doc,
    "Promotion de l'activité physique, limitation de l'exposition aux écrans et aux réseaux sociaux, amélioration des conditions de travail, encouragement du lien social : les participants appellent à agir sur les déterminants du quotidien.")

# Enjeu 5
add_heading_styled(doc, "5. Actions concrètes des professionnels en matière de prévention", level=3)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.LEFT
p.paragraph_format.space_after = Pt(4)
run = p.add_run("~6 550 verbatims ")
set_font(run, size=10, bold=True, color=ORANGE_ACCENT)
run2 = p.add_run("(Analyse 417 — « Modalités d'action » + « Champs de prévention »)")
set_font(run2, size=9, italic=True, color=GRIS_SOURCE)

add_paragraph_styled(doc,
    "Les professionnels décrivent les actions déjà mises en place (sport-santé, éducation nutritionnelle, dépistage) et celles qu'ils pourraient développer, soulignant le besoin de leviers institutionnels (temps, financement, coordination).")

add_source_line(doc, "Source : Consultation — toutes questions (échelle clusters).")

add_separator(doc)

# =======================
# BLOC 4 — CONSENSUS
# =======================

add_heading_styled(doc, "BLOC 4 — Consensus : les points d'accord forts", level=2)

add_paragraph_styled(doc,
    "L'analyse croisée des contributions citoyens et professionnels révèle plusieurs zones de convergence nette :")

add_heading_styled(doc, "La prévention dès le plus jeune âge fait l'unanimité", level=3)
add_paragraph_styled(doc,
    "Le cluster « Sensibiliser dès le plus jeune âge (à l'école) » rassemble **1 684 verbatims citoyens** sans groupe contradictoire de taille comparable. L'idée d'intégrer l'éducation à la santé dans les programmes scolaires fait l'objet d'un consensus très large.")

add_heading_styled(doc, "L'activité physique comme pilier de prévention", level=3)
add_paragraph_styled(doc,
    "Le « Suivi et conseil à la pratique sportive adaptée » (1 014 verbatims citoyens) et la « Promotion de l'activité physique et lutte contre la sédentarité » (965 verbatims professionnels) convergent fortement. Citoyens et professionnels s'accordent sur le rôle central du sport-santé.")

add_heading_styled(doc, "Le besoin de plus de professionnels de santé mentale", level=3)
add_paragraph_styled(doc,
    "L'augmentation du nombre de spécialistes (1 940 verbatims), la facilitation de l'accès (1 485), le remboursement des soins psychologiques (1 235) et le développement des espaces d'écoute (1 059) forment un ensemble cohérent et massif, sans opposition structurée.")

add_heading_styled(doc, "L'information et l'accompagnement personnalisé", level=3)
add_paragraph_styled(doc,
    "Le besoin d'information claire (1 098 verbatims) et de conseil individualisé (6 499 verbatims citoyens dans le top cluster) est partagé par les deux publics. Les professionnels citent les « actions d'information et d'éducation auprès des patients » (665 verbatims) comme levier prioritaire.")

add_source_line(doc, "Source : Consultation — toutes questions (échelle clusters et verbatims).")

add_separator(doc)

# =======================
# ENCADRÉ 2 — LE SAVIEZ-VOUS ?
# =======================

add_encadre(doc,
    "Le saviez-vous ?",
    [
        "La **Stratégie 2025-2030** de Santé publique France identifie trois axes prioritaires : anticipation des urgences sanitaires, mesure du fardeau des maladies, et intégration de la santé dans toutes les politiques publiques (approche « One Health »).",
        "Le CESE préconise des **rendez-vous de prévention réguliers** tout au long de la vie et une **gouvernance rénovée** associant l'ensemble des ministères, au-delà du seul champ de la santé.",
        "L'édition 2024 du **Baromètre de Santé publique France** confirme un **fort gradient socio-économique** : les personnes socialement moins favorisées présentent des indicateurs de santé systématiquement plus défavorables."
    ],
    "Sources : Santé publique France, Stratégie 2025-2030 ; CESE, « Les enjeux de la prévention en matière de santé » ; Baromètre SPF 2024."
)

# =======================
# BLOC 5 — DISSENSUS
# =======================

add_heading_styled(doc, "BLOC 5 — Dissensus : les points de désaccord", level=2)

add_heading_styled(doc, "Responsabilité individuelle vs. responsabilité collective", level=3)
add_paragraph_styled(doc,
    "Une tension structurante traverse la thématique : d'un côté, le cluster « Responsabiliser les citoyens et professionnels » (832 verbatims) appelle à une plus grande responsabilisation individuelle ; de l'autre, de nombreuses contributions insistent sur les déterminants sociaux et la nécessité d'un accompagnement institutionnel fort. Le groupe « Rien, j'ai besoin de rien » (781 verbatims) exprime une forme de distance vis-à-vis de l'action publique en matière de prévention.")

add_heading_styled(doc, "Médecine conventionnelle vs. approches complémentaires", level=3)
add_paragraph_styled(doc,
    "Des contributions plaident pour le remboursement des médecines douces (ostéopathie, naturopathie) comme levier de prévention, tandis que d'autres appellent à « limiter ou réguler les médecines alternatives qui n'ont pas fait leurs preuves et retardent l'accès aux soins ». Ce clivage, bien que minoritaire en volume, est structuré et récurrent.")

add_heading_styled(doc, "Le rôle de la contrainte en santé publique", level=3)
add_paragraph_styled(doc,
    "Le cluster « Contraindre l'installation et le choix des pratiques des professionnels de santé » (828 verbatims) illustre une tension entre partisans de mesures coercitives (obligation d'installation en zone sous-dotée, interdiction de certains produits) et défenseurs de la liberté professionnelle et individuelle.")

add_heading_styled(doc, "Efficacité des campagnes de prévention", level=3)
add_paragraph_styled(doc,
    "Quelques contributions remettent en cause l'efficacité des campagnes publicitaires de prévention (« Économiser sur les campagnes publicitaires de prévention, elles sont peu efficaces ») alors que la majorité plaide pour davantage d'information et de sensibilisation.")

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
run = p.add_run("Ce qu'ils sont prêts à faire :")
set_font(run, size=10, bold=True, color=BLEU_ACCENT)

add_bullet_list(doc, [
    "Modifier leurs habitudes de vie (alimentation, activité physique, gestion du stress) à condition d'être accompagnés",
    "S'engager dans des démarches de prévention si elles sont accessibles et remboursées",
    "Participer à l'éducation à la santé de leurs enfants"
])

p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(8)
p.paragraph_format.space_after = Pt(4)
run = p.add_run("Leurs attentes :")
set_font(run, size=10, bold=True, color=BLEU_ACCENT)

add_bullet_list(doc, [
    "Un accompagnement personnalisé par le médecin traitant et les professionnels de proximité (6 499 verbatims dans le top cluster)",
    "Un accès facilité et remboursé aux soins de santé mentale (psychologues, psychiatres)",
    "L'éducation à la santé dès l'école, incluant la nutrition, l'activité physique et la santé mentale",
    "La lutte contre les addictions (tabac, alcool, écrans) avec des dispositifs concrets"
])

p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(8)
p.paragraph_format.space_after = Pt(4)
run = p.add_run("Les freins perçus :")
set_font(run, size=10, bold=True, color=BLEU_ACCENT)

add_bullet_list(doc, [
    "Le coût des soins de prévention (consultations non remboursées, sport, diététicien)",
    "Le manque de temps lié aux contraintes professionnelles (« Plus de temps pour faire plus de sport » : 578 verbatims)",
    "Le manque d'information fiable et accessible",
    "L'insuffisance de l'offre de soins en santé mentale (nombre de praticiens, délais d'attente)"
])

# --- PROFESSIONNELS ---
add_heading_styled(doc, "Professionnels de santé", level=3, color=BLEU_FONCE, size=13)

p = doc.add_paragraph()
p.paragraph_format.space_after = Pt(4)
run = p.add_run("Ce qu'ils mettent déjà en place :")
set_font(run, size=10, bold=True, color=BLEU_ACCENT)

add_bullet_list(doc, [
    "Actions de promotion de l'activité physique et lutte contre la sédentarité (965 verbatims — top cluster pros)",
    "Éducation et information individualisée auprès des patients (665 verbatims)",
    "Dépistage, évaluation des troubles (sommeil, addictions, stress, sédentarité)",
    "Actions collectives : interventions en entreprise, en milieu scolaire, lors de salons et manifestations"
])

p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(8)
p.paragraph_format.space_after = Pt(4)
run = p.add_run("Contraintes rencontrées :")
set_font(run, size=10, bold=True, color=BLEU_ACCENT)

add_bullet_list(doc, [
    "Manque de temps dédié à la prévention dans le cadre des consultations",
    "Absence de rémunération spécifique pour les actes de prévention",
    "Difficulté de coordination entre professionnels (médecine de ville, hôpital, médico-social)",
    "Sentiment d'isolement face aux enjeux systémiques (environnement, conditions de travail)"
])

p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(8)
p.paragraph_format.space_after = Pt(4)
run = p.add_run("Attentes organisationnelles et financières :")
set_font(run, size=10, bold=True, color=BLEU_ACCENT)

add_bullet_list(doc, [
    "Valorisation financière des actes de prévention",
    "Développement de leviers institutionnels (temps, formation continue, coordination interprofessionnelle)",
    "Renforcement des moyens alloués à la prévention dans les politiques publiques"
])

add_source_line(doc, "Source : Consultation — toutes questions (clusters + verbatims) — questions spécifiques par public.")

add_separator(doc)

# =======================
# BLOC 7 — VERBATIMS REPRÉSENTATIFS
# =======================

add_heading_styled(doc, "BLOC 7 — Verbatims représentatifs", level=2)

add_heading_styled(doc, "Citoyens", level=3, color=BLEU_FONCE, size=12)

add_verbatim(doc,
    "La psychiatrie en France ne cesse de décliner, les investissements sont sous-évalués. Mieux prendre soin de la santé mentale c'est investir : recruter les soignants en rendant les métiers attractifs, financer l'hôpital public, qu'il y ait un accompagnement des malades — plus de CMP, CMPP.")

add_verbatim(doc,
    "Que les enfants aient une bien meilleure éducation ; cela leur donnera des bases solides et une capacité à mener une vie responsable de leurs actes.")

add_verbatim(doc,
    "Aménagement du temps de travail pour avoir du temps pour bouger et lutter contre la sédentarité.")

add_heading_styled(doc, "Professionnels", level=3, color=BLEU_FONCE, size=12)

add_verbatim(doc,
    "Éducation à la santé personnalisée : explication des mécanismes (digestion, stress, inflammation, sommeil, hormones), mise en lien entre symptômes, mode de vie et terrain. Déculpabilisation : sortir du \"c'est de ma faute\". Je rends le patient acteur, ce qui est un pilier de la prévention.")

add_verbatim(doc,
    "Mettre en place un parcours prévention spécifique à chaque patient : demander aux branches professionnelles les facteurs de risques en lien avec la prévoyance, la famille, l'exposition dans son lieu de vie.")

add_verbatim(doc,
    "Je suis formée en évaluation et dépistage des troubles du sommeil, addictions, stress et sédentarité. Je propose des actions de prévention en entreprises sur ces thématiques et des cours de sport collectifs.")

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
run = p_warn.add_run("Les propositions ci-dessous sont exclusivement issues des contributions des participants. Aucune recommandation interne n'a été ajoutée.")
set_font(run, size=9, italic=True, bold=True, color=GRIS_SOURCE)

# Mesures éducatives
add_heading_styled(doc, "Mesures éducatives", level=3)
add_bullet_list(doc, [
    "**Intégrer l'éducation à la santé dans les programmes scolaires** dès le primaire : nutrition, activité physique, santé mentale, gestion des émotions",
    "Développer la « psychoéducation » des enfants et adolescents pour leur apprendre à gérer leurs émotions",
    "S'inspirer des modèles étrangers performants en matière de promotion de la santé à l'école",
    "Sensibiliser les entreprises et les dirigeants à la santé mentale"
])

# Mesures organisationnelles
add_heading_styled(doc, "Mesures organisationnelles", level=3)
add_bullet_list(doc, [
    "Créer des **rendez-vous de prévention réguliers** tout au long de la vie",
    "Mettre en place des **parcours prévention personnalisés** par patient",
    "Développer des espaces d'écoute et des dispositifs d'accompagnement psychologique accessibles",
    "Renforcer la **médecine du travail** (extension aux enseignants et aux professions non couvertes)",
    "Développer les « cafés parents » et les actions collectives de proximité"
])

# Mesures financières
add_heading_styled(doc, "Mesures financières", level=3)
add_bullet_list(doc, [
    "**Rembourser les consultations de psychologues** et de psychothérapie",
    "Baisser les cotisations pour les personnes effectuant des actions de prévention",
    "Allouer des budgets dédiés aux actions de prévention et en mesurer l'impact",
    "Valoriser financièrement les actes de prévention réalisés par les professionnels"
])

# Mesures réglementaires
add_heading_styled(doc, "Mesures réglementaires", level=3)
add_bullet_list(doc, [
    "Renforcer la réglementation sur la malbouffe et les produits nocifs",
    "Encadrer l'accès des enfants et adolescents aux écrans et réseaux sociaux",
    "Rendre obligatoire la mise en place de dispositifs de prévention en entreprise"
])

# Innovations
add_heading_styled(doc, "Innovations et outils numériques", level=3)
add_bullet_list(doc, [
    "Développer la recherche française en prévention et en santé publique",
    "Mettre les mutuelles au cœur de la prévention avec des actions concrètes",
    "Impliquer les mairies dans les projets de santé publique et de prévention locale"
])

add_source_line(doc, "Source : Consultation — questions « Vos idées » (Q46 citoyens, Q84 professionnels) — échelle clusters et verbatims.")

add_separator(doc)

# =======================
# BLOC 9 — VERBATIMS SOLUTIONS
# =======================

add_heading_styled(doc, "BLOC 9 — Verbatims proposant des solutions concrètes", level=2)

add_heading_styled(doc, "Citoyens", level=3, color=BLEU_FONCE, size=12)

add_verbatim(doc,
    "Agir sur la prévention, en éduquant la population dès l'école, permettant aux individus d'être acteurs de leur santé.")

add_verbatim(doc,
    "Inculquer la prévention dès le jeune âge et tout au long du primaire et secondaire : un investissement sur un comportement plus adapté.")

add_verbatim(doc,
    "Plus de promotion pour la santé dans les écoles, on est mauvais en France sur ce sujet : s'inspirer des modèles dans les pays où ça fonctionne.")

add_heading_styled(doc, "Professionnels", level=3, color=BLEU_FONCE, size=12)

add_verbatim(doc,
    "Ré-orienter en faveur de la prévention, un système très orienté vers les soins et trop peu en prévention.")

add_verbatim(doc,
    "Allouer des budgets pour des actions de prévention et les mesurer.")

add_verbatim(doc,
    "Augmenter les connaissances des citoyens sur la prévention en santé. Améliorer la prévention avec plus de communications entre professionnels de santé.")

add_source_line(doc, "Source : Consultation — questions « Vos idées » (Q46 citoyens, Q84 professionnels) — verbatims issus du cluster « Renforcer la prévention ».")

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
run = p_colophon2.add_run("Données : référentiel sémantique (analyses 373, 374, 417, 437) et base pg-mt")
set_font(run, size=9, italic=True, color=GRIS_SOURCE)

# === SAUVEGARDE ===
output_path = "/Volumes/Extreme SSD/bluenove 2025/Recherche/test1102/Fiche_thematique_Prevention.docx"
doc.save(output_path)
print(f"Document sauvegardé : {output_path}")
