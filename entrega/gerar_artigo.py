# -*- coding: utf-8 -*-
"""Gera o relatório de impacto no formato do Modelo Artigo-com-capa da UniFil."""

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor, Twips
from docx.table import Table

OUT = r"C:\Users\Felipe Bortoto\Documents\GitHub\SmokeAhead\entrega\Relatorio_de_Impacto_Smoke_Ahead.docx"
FIG = r"C:\Users\Felipe Bortoto\Documents\GitHub\SmokeAhead\entrega\figuras"

TITULO = (
    "SMOKE AHEAD: JOGO DIGITAL DE EXTENSÃO SOBRE "
    "PREVENÇÃO DE INCÊNDIOS FLORESTAIS"
)
TITULO_EN = (
    "SMOKE AHEAD: AN EXTENSION GAME ABOUT WILDFIRE PREVENTION"
)

AUTORES = [
    ("Felipe Bortoto dos Santos", "¹", "Graduando do Centro Universitário Filadélfia – UniFil, Londrina, Paraná."),
    ("Matheus Gusmão Marques", "²", "Graduando do Centro Universitário Filadélfia – UniFil, Londrina, Paraná."),
    ("Luiz Fernando Timoteo de Oliveira", "³", "Graduando do Centro Universitário Filadélfia – UniFil, Londrina, Paraná."),
    ("Mateus Curti Rodrigues", "⁴", "Graduando do Centro Universitário Filadélfia – UniFil, Londrina, Paraná."),
    ("Nathan Rodrigues Fraile Veiga", "⁵", "Graduando do Centro Universitário Filadélfia – UniFil, Londrina, Paraná."),
    ("Luiz Felipe Gonsalves Silva", "⁶", "Orientador. Professor do Centro Universitário Filadélfia – UniFil, Londrina, Paraná."),
    ("Tânia Camila Kochmanscky Goulart", "⁷", "Orientadora. Professora mestra do Centro Universitário Filadélfia – UniFil, Londrina, Paraná."),
]

RESUMO = (
    "Este artigo apresenta o Smoke Ahead, jogo digital desenvolvido como atividade de extensão "
    "no Centro Universitário Filadélfia (UniFil). O objetivo foi produzir um jogo curto, controlado "
    "pelo mouse, que trate da prevenção de incêndios florestais de um jeito jogável, e não apenas "
    "como aviso escrito. O jogador percorre uma floresta em pixel art e apaga focos de fogo antes "
    "que o tempo de cada foco acabe. O protótipo foi construído no Godot Engine 4.6, em GDScript, "
    "com quatro níveis de dificuldade, pontuação, vidas, áudio e uma tela final com frases de "
    "cuidado com a mata. O resultado é um jogo funcional para computador, no qual a pressa de "
    "apagar o fogo e a mensagem da derrota ficam no mesmo fluxo. O trabalho não mediu mudança de "
    "comportamento do público; o que se entrega é o protótipo e o registro de como ele foi feito, "
    "para uso em ações de educação ambiental."
)

ABSTRACT = (
    "This article presents Smoke Ahead, a digital game developed as an extension activity at "
    "Centro Universitário Filadélfia (UniFil). The aim was to build a short, mouse-driven game "
    "about wildfire prevention that could actually be played, rather than only read as a warning. "
    "The player moves across a pixel-art forest and puts out fires before each flame runs out of "
    "time. The prototype was made in Godot Engine 4.6, using GDScript, with four difficulty levels, "
    "a score, lives, audio, and an end screen that shows a short message about caring for the "
    "woods. The result is a working desktop game in which the rush to extinguish the fire and the "
    "message after defeat belong to the same match. The study did not measure changes in players' "
    "behavior. What it delivers is the prototype and a record of how it was built, so the game can "
    "be used in environmental education activities."
)


def set_run_font(run, size=12, bold=False, italic=False, color=None, all_caps=False):
    run.font.name = "Times New Roman"
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    run.font.all_caps = all_caps
    run.font.color.rgb = RGBColor(0, 0, 0) if color is None else color
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.append(rFonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rFonts.set(qn(attr), "Times New Roman")


def set_paragraph_format(p, align="justify", before=0, after=0, line=1.5, first_cm=0, single=False):
    pf = p.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = 1.0 if single else line
    if single:
        pf.line_spacing_rule = WD_LINE_SPACING.SINGLE
    else:
        pf.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    pf.first_line_indent = Cm(first_cm) if first_cm else Cm(0)
    align_map = {
        "justify": WD_ALIGN_PARAGRAPH.JUSTIFY,
        "center": WD_ALIGN_PARAGRAPH.CENTER,
        "left": WD_ALIGN_PARAGRAPH.LEFT,
        "right": WD_ALIGN_PARAGRAPH.RIGHT,
    }
    p.alignment = align_map[align]
    pPr = p._p.get_or_add_pPr()
    # widow/orphan
    wo = pPr.find(qn("w:widowControl"))
    if wo is None:
        wo = OxmlElement("w:widowControl")
        pPr.append(wo)
    wo.set(qn("w:val"), "true")


def add_text(p, text, size=12, bold=False, italic=False):
    run = p.add_run(text)
    set_run_font(run, size=size, bold=bold, italic=italic)
    return run


def add_page_number(paragraph):
    run = paragraph.add_run()
    set_run_font(run, size=10)
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run2 = paragraph.add_run()
    set_run_font(run2, size=10)
    run2._r.append(instr)
    run3 = paragraph.add_run()
    set_run_font(run3, size=10)
    run3._r.append(fld_end)


def shade_cell(cell, color_hex):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), color_hex)
    shd.set(qn("w:val"), "clear")
    tcPr.append(shd)


def set_cell_text(cell, text, size=10, bold=False, align="center"):
    cell.text = ""
    p = cell.paragraphs[0]
    set_paragraph_format(p, align=align, before=2, after=2, single=True)
    add_text(p, text, size=size, bold=bold)
    # vertical align center
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    vAlign = OxmlElement("w:vAlign")
    vAlign.set(qn("w:val"), "center")
    tcPr.append(vAlign)


def set_table_widths(table, widths_cm):
    table.autofit = False
    table.allow_autofit = False
    tbl = table._tbl
    tblPr = tbl.tblPr
    tblW = tblPr.find(qn("w:tblW"))
    if tblW is None:
        tblW = OxmlElement("w:tblW")
        tblPr.append(tblW)
    total = int(sum(widths_cm) * 567)
    tblW.set(qn("w:w"), str(total))
    tblW.set(qn("w:type"), "dxa")
    grid = tbl.find(qn("w:tblGrid"))
    if grid is not None:
        for child in list(grid):
            grid.remove(child)
    else:
        grid = OxmlElement("w:tblGrid")
        tblPr.addnext(grid)
    for w in widths_cm:
        gc = OxmlElement("w:gridCol")
        gc.set(qn("w:w"), str(int(w * 567)))
        grid.append(gc)
    for row in table.rows:
        tr = row._tr
        trPr = tr.get_or_add_trPr()
        cant = OxmlElement("w:cantSplit")
        trPr.append(cant)
        for i, cell in enumerate(row.cells):
            tc = cell._tc
            tcPr = tc.get_or_add_tcPr()
            tcW = tcPr.find(qn("w:tcW"))
            if tcW is None:
                tcW = OxmlElement("w:tcW")
                tcPr.append(tcW)
            tcW.set(qn("w:w"), str(int(widths_cm[i] * 567)))
            tcW.set(qn("w:type"), "dxa")


def border_el(tag, val, sz="0", color="000000"):
    el = OxmlElement(f"w:{tag}")
    el.set(qn("w:val"), val)
    el.set(qn("w:sz"), sz)
    el.set(qn("w:space"), "0")
    el.set(qn("w:color"), color)
    return el


def set_tbl_borders(table, mode="ibge"):
    tbl = table._tbl
    tblPr = tbl.tblPr
    existing = tblPr.find(qn("w:tblBorders"))
    if existing is not None:
        tblPr.remove(existing)
    borders = OxmlElement("w:tblBorders")
    if mode == "ibge":
        borders.append(border_el("top", "single", "12"))
        borders.append(border_el("left", "nil"))
        borders.append(border_el("bottom", "single", "12"))
        borders.append(border_el("right", "nil"))
        borders.append(border_el("insideH", "nil"))
        borders.append(border_el("insideV", "nil"))
    else:
        for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
            borders.append(border_el(edge, "single", "6"))
    tblPr.append(borders)


def set_cell_bottom_border(cell):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcBorders = tcPr.find(qn("w:tcBorders"))
    if tcBorders is None:
        tcBorders = OxmlElement("w:tcBorders")
        tcPr.append(tcBorders)
    tcBorders.append(border_el("bottom", "single", "6"))


def prevent_row_break(table):
    for row in table.rows:
        trPr = row._tr.get_or_add_trPr()
        if trPr.find(qn("w:cantSplit")) is None:
            trPr.append(OxmlElement("w:cantSplit"))


def add_body(doc, text):
    p = doc.add_paragraph()
    set_paragraph_format(p, align="justify", before=0, after=0, line=1.5, first_cm=1.25)
    add_text(p, text, size=12)
    return p


def add_heading_custom(doc, text, level=1):
    p = doc.add_paragraph()
    # um espaço de 1,5 antes e depois (12 pt * 1,5 = 18 pt)
    set_paragraph_format(p, align="left", before=18, after=12, line=1.5, first_cm=0)
    add_text(p, text, size=12, bold=True)
    return p


def add_caption(doc, text):
    p = doc.add_paragraph()
    set_paragraph_format(p, align="center", before=12, after=3, single=True)
    p.paragraph_format.keep_with_next = True
    add_text(p, text, size=12, bold=False)
    return p


def add_source(doc, text):
    p = doc.add_paragraph()
    set_paragraph_format(p, align="center", before=2, after=6, single=True)
    add_text(p, text, size=10)
    return p


def add_picture(doc, path, width_cm=15.2):
    p = doc.add_paragraph()
    set_paragraph_format(p, align="center", before=0, after=0, single=True)
    p.paragraph_format.keep_with_next = True
    run = p.add_run()
    run.add_picture(path, width=Cm(width_cm))
    return p


def spacer(doc, pt=12):
    p = doc.add_paragraph()
    set_paragraph_format(p, align="center", before=0, after=0, single=True)
    add_text(p, "", size=12)
    p.paragraph_format.space_after = Pt(pt)
    return p


def cover_line(doc, text, size=12, bold=False, before=0, after=0, italic=False):
    p = doc.add_paragraph()
    set_paragraph_format(p, align="center", before=before, after=after, single=True)
    add_text(p, text, size=size, bold=bold, italic=italic)
    return p


def build():
    doc = Document()

    # fonte padrão do documento
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12)
    normal.font.color.rgb = RGBColor(0, 0, 0)
    rPr = normal.element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.append(rFonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rFonts.set(qn(attr), "Times New Roman")

    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.left_margin = Cm(3.0)
    section.right_margin = Cm(2.0)
    section.top_margin = Cm(3.0)
    section.bottom_margin = Cm(2.0)
    section.header_distance = Cm(1.25)
    section.footer_distance = Cm(1.0)
    section.different_first_page_header_footer = False

    footer = section.footer
    footer.is_linked_to_previous = False
    fp = footer.paragraphs[0]
    set_paragraph_format(fp, align="right", single=True)
    add_page_number(fp)

    # ---------- CAPA ----------
    cover_line(doc, "CENTRO UNIVERSITÁRIO FILADÉLFIA", size=14, bold=True, before=0, after=0)
    cover_line(doc, "UniFil", size=14, bold=True, before=0, after=0)
    cover_line(doc, "Londrina – Paraná", size=12, before=0, after=0)

    cover_line(doc, "Felipe Bortoto dos Santos", size=12, bold=True, before=48, after=0)
    cover_line(doc, "Matheus Gusmão Marques", size=12, bold=True, before=2, after=0)
    cover_line(doc, "Luiz Fernando Timoteo de Oliveira", size=12, bold=True, before=2, after=0)
    cover_line(doc, "Mateus Curti Rodrigues", size=12, bold=True, before=2, after=0)
    cover_line(doc, "Nathan Rodrigues Fraile Veiga", size=12, bold=True, before=2, after=0)
    cover_line(doc, "Luiz Felipe Gonsalves Silva", size=12, bold=True, before=10, after=0)
    cover_line(doc, "Tânia Camila Kochmanscky Goulart", size=12, bold=True, before=2, after=0)

    cover_line(doc, TITULO, size=14, bold=True, before=48, after=0)

    cover_line(doc, "Londrina", size=12, before=72, after=0)
    cover_line(doc, "2026", size=12, before=0, after=0)

    doc.add_page_break()

    # ---------- FOLHA DE ROSTO ----------
    cover_line(doc, "Felipe Bortoto dos Santos", size=12, bold=True, before=0, after=0)
    cover_line(doc, "Matheus Gusmão Marques", size=12, bold=True, before=2, after=0)
    cover_line(doc, "Luiz Fernando Timoteo de Oliveira", size=12, bold=True, before=2, after=0)
    cover_line(doc, "Mateus Curti Rodrigues", size=12, bold=True, before=2, after=0)
    cover_line(doc, "Nathan Rodrigues Fraile Veiga", size=12, bold=True, before=2, after=0)
    cover_line(doc, "Luiz Felipe Gonsalves Silva", size=12, bold=True, before=10, after=0)
    cover_line(doc, "Tânia Camila Kochmanscky Goulart", size=12, bold=True, before=2, after=0)

    cover_line(doc, TITULO, size=14, bold=True, before=36, after=0)

    natureza = doc.add_paragraph()
    set_paragraph_format(natureza, align="justify", before=36, after=6, single=True, first_cm=0)
    natureza.paragraph_format.left_indent = Cm(7.0)
    add_text(
        natureza,
        "Relatório de impacto apresentado à unidade curricular Práticas de Extensão II: "
        "Publicação e Defesa, do Centro Universitário Filadélfia – UniFil, como registro "
        "da atividade de extensão que resultou no jogo digital Smoke Ahead.",
        size=12,
    )

    orient = doc.add_paragraph()
    set_paragraph_format(orient, align="justify", before=12, after=0, single=True)
    orient.paragraph_format.left_indent = Cm(7.0)
    add_text(
        orient,
        "Orientadores: Prof. Luiz Felipe Gonsalves Silva e Profa. Me. Tânia Camila Kochmanscky Goulart.",
        size=12,
    )

    cover_line(doc, "Londrina", size=12, before=72, after=0)
    cover_line(doc, "2026", size=12, before=0, after=0)

    doc.add_page_break()

    # ---------- FOLHA DE APROVAÇÃO ----------
    cover_line(doc, "Felipe Bortoto dos Santos", size=12, bold=True, before=0, after=0)
    cover_line(doc, "Matheus Gusmão Marques", size=12, bold=True, before=2, after=0)
    cover_line(doc, "Luiz Fernando Timoteo de Oliveira", size=12, bold=True, before=2, after=0)
    cover_line(doc, "Mateus Curti Rodrigues", size=12, bold=True, before=2, after=0)
    cover_line(doc, "Nathan Rodrigues Fraile Veiga", size=12, bold=True, before=2, after=0)
    cover_line(doc, "Luiz Felipe Gonsalves Silva", size=12, bold=True, before=8, after=0)
    cover_line(doc, "Tânia Camila Kochmanscky Goulart", size=12, bold=True, before=2, after=0)
    cover_line(doc, TITULO, size=12, bold=True, before=18, after=6)

    nat2 = doc.add_paragraph()
    set_paragraph_format(nat2, align="justify", before=6, after=6, single=True)
    nat2.paragraph_format.left_indent = Cm(7.0)
    add_text(
        nat2,
        "Relatório de impacto apresentado à unidade curricular Práticas de Extensão II: "
        "Publicação e Defesa, do Centro Universitário Filadélfia – UniFil.",
        size=12,
    )

    cover_line(doc, "BANCA EXAMINADORA", size=12, bold=True, before=18, after=12)

    def assinatura(nome, cargo):
        cover_line(doc, "________________________________________", size=12, before=10, after=0)
        p = doc.add_paragraph()
        set_paragraph_format(p, align="center", before=0, after=0, single=True)
        add_text(p, nome, size=12)
        p2 = doc.add_paragraph()
        set_paragraph_format(p2, align="center", before=0, after=0, single=True)
        add_text(p2, cargo, size=12)
        p3 = doc.add_paragraph()
        set_paragraph_format(p3, align="center", before=0, after=0, single=True)
        add_text(p3, "Centro Universitário Filadélfia – UniFil", size=12)

    assinatura("Prof. Luiz Felipe Gonsalves Silva", "Orientador")
    assinatura("Profa. Me. Tânia Camila Kochmanscky Goulart", "Orientadora")
    assinatura("Componente da banca", "Avaliador")

    cover_line(doc, "Londrina, 6 de dezembro de 2026.", size=12, before=18, after=0)

    doc.add_page_break()

    # ---------- ARTIGO ----------
    t = doc.add_paragraph()
    set_paragraph_format(t, align="center", before=0, after=6, line=1.5)
    add_text(t, TITULO, size=12, bold=True)

    te = doc.add_paragraph()
    set_paragraph_format(te, align="center", before=0, after=10, line=1.5)
    add_text(te, TITULO_EN, size=12, bold=True)

    for nome, num, _nota in AUTORES:
        p = doc.add_paragraph()
        set_paragraph_format(p, align="center", before=0, after=0, single=True)
        add_text(p, nome, size=12)
        add_text(p, num, size=12)

    for _nome, num, nota in AUTORES:
        p = doc.add_paragraph()
        set_paragraph_format(p, align="left", before=0, after=0, single=True)
        add_text(p, f"{num} {nota}", size=10)

    # RESUMO
    h = doc.add_paragraph()
    set_paragraph_format(h, align="center", before=14, after=6, single=True)
    add_text(h, "RESUMO", size=12, bold=True)

    r = doc.add_paragraph()
    set_paragraph_format(r, align="justify", before=0, after=6, single=True)
    add_text(r, RESUMO, size=12)

    pk = doc.add_paragraph()
    set_paragraph_format(pk, align="justify", before=0, after=8, single=True)
    add_text(pk, "Palavras-chave: ", size=12, bold=True)
    add_text(pk, "jogo digital; incêndio florestal; extensão universitária; educação ambiental; Godot Engine.", size=12)

    h = doc.add_paragraph()
    set_paragraph_format(h, align="center", before=8, after=6, single=True)
    add_text(h, "ABSTRACT", size=12, bold=True)

    r = doc.add_paragraph()
    set_paragraph_format(r, align="justify", before=0, after=6, single=True)
    add_text(r, ABSTRACT, size=12)

    pk = doc.add_paragraph()
    set_paragraph_format(pk, align="justify", before=0, after=6, single=True)
    add_text(pk, "Keywords: ", size=12, bold=True)
    add_text(pk, "digital game; wildfire; university extension; environmental education; Godot Engine.", size=12)

    # 1 INTRODUÇÃO
    add_heading_custom(doc, "1 INTRODUÇÃO")
    add_body(
        doc,
        "Incêndio florestal deixou de ser assunto só de noticiário de seca. O Relatório Anual do "
        "Fogo do MapBiomas, com a série de 1985 a 2024, registrou cerca de 30 milhões de hectares "
        "queimados no Brasil em 2024. O valor fica 62% acima da média anual de 18,5 milhões de "
        "hectares do período. Naquele ano, a formação florestal foi a classe de cobertura mais "
        "atingida, com cerca de 7,7 milhões de hectares, 287% acima da média histórica (MAPBIOMAS, 2025). "
        "O número ajuda a ver o tamanho do problema. Não diz, sozinho, o que uma turma consegue fazer com ele.",
    )
    add_body(
        doc,
        "A extensão, do modo como a Resolução CNE/CES nº 7, de 18 de dezembro de 2018, a define, "
        "não é um evento solto no calendário. Ela entra na formação e precisa dialogar com gente "
        "de fora da sala (BRASIL, 2018). O Fórum de Pró-Reitores de Extensão das Instituições "
        "Públicas de Educação Superior já tratava essa relação como via de mão dupla: a universidade "
        "oferece o que sabe fazer e também escuta a demanda de fora (FORPROEX, 2012). Neste grupo, "
        "o que sabíamos fazer era programar um jogo. O tema escolhido foi a pressa de apagar um foco "
        "pequeno antes que ele vire perda. A metáfora é simples de propósito.",
    )
    add_body(
        doc,
        "O Smoke Ahead é um jogo de arcade, do tipo em que alvos aparecem e somem. O jogador protege "
        "uma floresta. Um clique do mouse apaga o fogo. Se o foco fica tempo demais na tela, uma vida "
        "é perdida. Quando as três vidas acabam, a partida termina e entra uma frase sobre cuidado com "
        "a mata. O objetivo do trabalho foi construir esse protótipo, descrever as telas e deixar o "
        "jogo em condições de ser usado numa ação curta, sem manual.",
    )
    add_body(
        doc,
        "O texto segue o modelo de artigo com capa adotado pela biblioteca da UniFil e o manual de "
        "trabalhos acadêmicos da instituição (CERVELIN, 2026). A seção 2 reúne extensão, jogo e o "
        "tema do fogo. A seção 3 descreve as etapas e as ferramentas. A seção 4 mostra as telas, "
        "com a função de cada uma e a linguagem usada. A seção 5 fecha o que o protótipo entrega "
        "e o que ainda não foi feito.",
    )

    # 2
    add_heading_custom(doc, "2 FUNDAMENTAÇÃO TEÓRICA")
    add_heading_custom(doc, "2.1 Extensão e o produto da disciplina")
    add_body(
        doc,
        "A Política Nacional de Extensão Universitária organiza a atividade em cinco diretrizes: "
        "interação dialógica, interdisciplinaridade e interprofissionalidade, indissociabilidade "
        "entre ensino, pesquisa e extensão, impacto na formação do estudante e impacto social "
        "(FORPROEX, 2012). Nem todo produto de uma disciplina cumpre as cinco com a mesma força. "
        "Aqui, a indissociabilidade aparece de forma bem concreta. O conteúdo da unidade virou "
        "código, cena e tela, e este artigo é o registro público dessa construção.",
    )
    add_body(
        doc,
        "A Resolução nº 7/2018 trata a extensão como atividade que se integra à matriz curricular "
        "e se articula com o ensino e a pesquisa, voltada a questões da sociedade (BRASIL, 2018). "
        "Um jogo não substitui brigada, aceiro ou fiscalização. Pode, no máximo, ser o material de "
        "uma conversa. Foi com esse limite que o grupo trabalhou. O Smoke Ahead não simula o "
        "comportamento real do fogo. Ele pede atenção e, na derrota, devolve uma frase curta.",
    )

    add_heading_custom(doc, "2.2 Jogo com finalidade e jogo que ainda precisa ser jogo")
    add_body(
        doc,
        "Michael e Chen (2006) usam a expressão serious games para jogos em que a finalidade "
        "principal é educar, treinar ou informar, e não apenas entreter. O rótulo cabe no Smoke "
        "Ahead só em parte. A partida é curta e a regra cabe numa frase. A informação entra "
        "sobretudo no fim, quando a pontuação já está na tela. Durante o jogo, o que o jogador "
        "exercita é o olhar: achar o foco, clicar e não deixar o tempo estourar.",
    )
    add_body(
        doc,
        "Savi e Ulbricht (2008) retomam um problema antigo dos jogos feitos para a escola. Quando "
        "quem projeta pensa só na mensagem, o jogo fica sem graça e a pessoa abandona. Quando pensa "
        "só na diversão, a mensagem some. Os autores insistem que o jogo educativo precisa das duas "
        "coisas ao mesmo tempo, senão vira lista de exercício com desenho. Prensky (2001) chega a "
        "um ponto parecido por outro caminho: o jogador permanece na atividade porque recebe resposta "
        "na hora e porque o desafio sobe. No Smoke Ahead, a resposta na hora é o som, a partícula e "
        "o “+1”. O desafio sobe pela dificuldade, não por um texto maior.",
    )
    add_body(
        doc,
        "Por isso o grupo não colocou uma tela de lição antes da partida. A frase fica para o fim "
        "do jogo, quando a pessoa já perdeu e ainda está olhando o placar. É um lugar ruim para um "
        "sermão longo e um lugar razoável para uma frase.",
    )

    add_heading_custom(doc, "2.3 O fogo como tema, e não como simulação")
    add_body(
        doc,
        "O MapBiomas mapeia cicatriz de fogo com imagens do satélite Landsat. A área queimada "
        "reúne, no mesmo número, queima com manejo e incêndio, sem separar a causa (MAPBIOMAS, 2025). "
        "O dado serve para situar o problema na introdução. Não serve para dizer que o jogo "
        "reproduz um incêndio de verdade. A floresta da partida é um mapa de tiles, o fogo é um "
        "sprite animado e o dano é uma vida a menos.",
    )
    add_body(
        doc,
        "A ligação com o tema está na regra e nas frases. Elas falam de cigarro jogado na mata, "
        "de descuido e do tempo que uma árvore leva para crescer. São textos escritos pelo grupo "
        "e assinados como “Bombeiro Florestal”. Não são depoimento coletado em campo. Registrar "
        "isso evita apresentar o jogo como se fosse pesquisa com profissionais do fogo.",
    )

    # 3
    add_heading_custom(doc, "3 METODOLOGIA")
    add_body(
        doc,
        "O trabalho é de desenvolvimento aplicado. O produto é um protótipo jogável. O percurso "
        "foi o de um jogo pequeno: documento de desenho, cenas, regras, cenário, áudio e o ajuste "
        "do que a partida pedia depois de ser jogada pelo próprio grupo.",
    )
    add_body(
        doc,
        "O desenho inicial, no documento de game design, fixou o gênero (arcade de ponto e clique), "
        "o controle (mouse), o fluxo de telas e a ideia de dificuldade por tempo. A ferramenta foi "
        "o Godot Engine 4.6, com scripts em GDScript. A engine entrou na escolha por ser gratuita, "
        "por trabalhar bem com cena 2D e por permitir exportar o jogo depois, inclusive para a web, "
        "sem trocar de linguagem (GODOT ENGINE, 2026). A apresentação deste relatório segue o manual "
        "da UniFil para trabalhos acadêmicos (CERVELIN, 2026).",
    )
    add_body(
        doc,
        "O desenvolvimento foi feito pelos cinco discentes autores, com orientação do Prof. Luiz "
        "Felipe Gonsalves Silva e da Profa. Me. Tânia Camila Kochmanscky Goulart. A organização "
        "acompanhou as etapas, sem cargo fixo para cada pessoa. Houve quem puxasse a regra e as "
        "cenas, quem cuidasse da floresta e da interface em pixel, e quem revisasse som, frases e "
        "este texto. As decisões de regra ficaram num autoload, o script Global.gd, para o menu, "
        "a partida e o fim de jogo lerem o mesmo estado: dificuldade, pontos, vidas e recorde da sessão.",
    )
    add_body(
        doc,
        "As cenas principais são quatro. Menu.tscn abre o jogo e também guarda a escolha de "
        "dificuldade, no mesmo painel. Jogo.tscn sustenta a floresta, o relógio de surgimento dos "
        "focos e o placar. Fogo.tscn é o foco, criado várias vezes durante a partida. GameOver.tscn "
        "encerra. Um segundo autoload, AudioManager.gd, gera a música e os efeitos em código, no "
        "estilo 8-bit, a 148 batidas por minuto, para o jogo não depender de uma faixa pronta de terceiro.",
    )
    add_body(
        doc,
        "O cenário usa TileMap a partir da folha forest-palette01-day, com tiles de 16 por 16 pixels. "
        "O chão é grama. As árvores ficam numa camada de decoração. O fogo usa spritesheet animado, "
        "em AnimatedSprite2D, com a animação “queimando”. O clique é lido por uma Area2D com "
        "input_pickable. Não houve teste formal com pessoas de fora do grupo. A verificação foi a "
        "de quem construiu: percorrer o fluxo, apagar foco, perder vida, chegar ao fim e voltar ao menu.",
    )

    # 4
    add_heading_custom(doc, "4 RESULTADOS E FUNCIONALIDADES")
    add_heading_custom(doc, "4.1 Regra da partida")
    add_body(
        doc,
        "Cada partida começa com zero pontos e três vidas. O temporizador de surgimento usa o "
        "intervalo da dificuldade escolhida. A cada disparo, o jogo cria um ou dois focos, em "
        "posição aleatória, com margem de 48 pixels, para o fogo não nascer colado na borda da "
        "tela. O tempo de vida é definido antes de o foco entrar na árvore da cena, porque o "
        "script do fogo lê esse valor assim que inicia.",
    )
    add_body(
        doc,
        "Um clique com o botão esquerdo apaga o foco, soma um ponto, toca um arpejo curto e solta "
        "partículas no lugar da chama. Se o tempo acaba, o jogador perde uma vida e ouve outro "
        "efeito. Com zero vidas, os focos somem e a cena muda para o fim de jogo. O recorde vale "
        "só enquanto o programa está aberto. Fechar o jogo zera essa memória. Foi escolha de "
        "escopo: gravar o recorde em arquivo ficou para uma versão seguinte.",
    )
    add_body(
        doc,
        "Na segunda metade da vida de cada foco, o sprite pisca. A frequência começa em torno de "
        "2 Hz e chega perto de 10 Hz no fim do tempo. É o alerta de que aquele fogo está para "
        "consumir uma vida. A Tabela 1 reúne os números que o script Global.gd devolve para cada nível.",
    )

    add_caption(doc, "Tabela 1 – Parâmetros de dificuldade do Smoke Ahead")
    table = doc.add_table(rows=5, cols=4)
    table.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_table_widths(table, [3.6, 4.4, 4.4, 2.8])
    set_tbl_borders(table, "ibge")
    headers = [
        "Dificuldade",
        "Intervalo entre surgimentos (s)",
        "Tempo de vida do foco (s)",
        "Focos por surgimento",
    ]
    dados = [
        ["Fácil", "2,50", "5,00", "1"],
        ["Médio", "2,125", "4,25", "1"],
        ["Difícil", "1,75", "3,50", "2"],
        ["Insano", "1,75", "1,75", "2"],
    ]
    for i, htxt in enumerate(headers):
        set_cell_text(table.rows[0].cells[i], htxt, size=10, bold=True, align="center")
        set_cell_bottom_border(table.rows[0].cells[i])
    for r_i, row in enumerate(dados):
        for c_i, val in enumerate(row):
            set_cell_text(table.rows[r_i + 1].cells[c_i], val, size=10, bold=False, align="center")
    prevent_row_break(table)
    add_source(doc, "Fonte: Os autores (2026).")

    add_body(
        doc,
        "A base do jogo, usada no nível fácil, é um novo ciclo a cada 2,50 segundos e 5,00 segundos "
        "de vida para cada foco, sempre um foco por ciclo. O nível médio multiplica intervalo e "
        "tempo de vida por 0,85, o que dá 2,125 segundos e 4,25 segundos. O difícil multiplica por "
        "0,70, o que dá 1,75 segundos e 3,50 segundos, e passa a criar dois focos por ciclo. O "
        "insano repete o ritmo e a quantidade do difícil, mas corta pela metade o tempo em que o "
        "fogo permanece na tela, ficando em 1,75 segundos. São quatro botões na interface, e não "
        "três, porque o quarto nível foi acrescentado depois do desenho inicial.",
    )

    add_heading_custom(doc, "4.2 Telas do aplicativo")
    add_body(
        doc,
        "As figuras desta seção foram capturadas da versão jogável. Em todas elas, a ferramenta é "
        "o Godot Engine 4.6 e a linguagem é GDScript. A interface usa a fonte Press Start 2P e "
        "painéis montados no editor de cenas do Godot. Cada figura vem com a cena, o script e o "
        "que o jogador faz naquela tela.",
    )

    add_caption(doc, "Figura 1 – Menu principal do Smoke Ahead")
    add_picture(doc, FIG + r"\captura_1_menu.png")
    add_source(doc, "Fonte: Os autores (2026).")
    add_body(
        doc,
        "A Figura 1 é a cena Menu.tscn, controlada pelo script menu.gd. O título SMOKE AHEAD "
        "aparece sobre a arte de um bombeiro diante da mata em chamas. A frase “Proteja a floresta "
        "dos focos de fogo!” antecipa a tarefa. O botão “> JOGAR <” abre a escolha de dificuldade "
        "no mesmo painel, sem trocar de cena. Abaixo, o bloco “AJUSTES DE SOM” controla música e "
        "efeitos numa escala de 0 a 10. O valor segue para o AudioManager, que converte a escala "
        "em decibéis. No zero, o canal vai para o silêncio. Ferramenta e linguagem: Godot Engine "
        "4.6 e GDScript.",
    )

    add_caption(doc, "Figura 2 – Seleção de dificuldade (Fácil, Médio, Difícil e Insano)")
    add_picture(doc, FIG + r"\captura_2_dificuldade.png")
    add_source(doc, "Fonte: Os autores (2026).")
    add_body(
        doc,
        "A Figura 2 mostra o mesmo painel depois do clique em jogar. O botão passa a indicar "
        "“v DIFICULDADE v” e surgem quatro opções: Fácil, Médio, Difícil e Insano. Cada botão "
        "chama a função aplicar_dificuldade no autoload Global e carrega a cena Jogo.tscn. As "
        "cores separam os níveis: verde no fácil, tom neutro no médio, amarelo no difícil e "
        "magenta no insano, este último marcado com pontos de exclamação. Continua sendo a mesma "
        "cena de menu, no mesmo script menu.gd. Ferramenta e linguagem: Godot Engine 4.6 e GDScript.",
    )

    add_caption(doc, "Figura 3 – Partida na floresta, com clique, partículas e indicador +1")
    add_picture(doc, FIG + r"\captura_3_gameplay_acao.png")
    add_source(doc, "Fonte: Os autores (2026).")
    add_body(
        doc,
        "A Figura 3 é a cena Jogo.tscn, script jogo.gd, sobre o TileMap da floresta. No canto "
        "superior esquerdo ficam as três vidas, em coração cheio ou vazio. No canto superior "
        "direito, o placar “PONTOS”. Na captura, o placar marca 12 e o cursor está sobre um foco "
        "recém-apagado: a chama some, partículas laranja e amarelas sobem e o texto “+1” aparece "
        "em verde. Esse “+1” é um rótulo criado na hora, animado com tween, e some em seguida. "
        "O placar também dá um pulso de escala. São dois retornos visuais para o mesmo acerto, "
        "além do som de ponto. Ferramenta e linguagem: Godot Engine 4.6 e GDScript, com Area2D "
        "para o clique e CPUParticles2D para as partículas.",
    )

    add_caption(doc, "Figura 4 – Partida com vários focos e alerta visual de tempo acabando")
    add_picture(doc, FIG + r"\captura_4_gameplay_intenso.png")
    add_source(doc, "Fonte: Os autores (2026).")
    add_body(
        doc,
        "A Figura 4 mostra a mesma cena sob mais pressão. Há vários focos na floresta, em "
        "estágios diferentes de chama, e um dos três corações já está vazio, com o placar em 34 "
        "pontos. Parte dos fogos aparece mais fraca porque o sprite pisca quando entra na segunda "
        "metade do tempo de vida. O jogador precisa escolher qual foco apagar primeiro. Nos níveis "
        "difícil e insano, o código cria dois focos a cada ciclo do temporizador, e é essa "
        "sobreposição que a captura registra. Ferramenta e linguagem: Godot Engine 4.6 e GDScript, "
        "no script fogo.gd, que controla o piscar pela fração de tempo já decorrida.",
    )

    add_caption(doc, "Figura 5 – Fim de jogo, com pontuação, recorde e frase de conscientização")
    add_picture(doc, FIG + r"\captura_5_gameover.png")
    add_source(doc, "Fonte: Os autores (2026).")
    add_body(
        doc,
        "A Figura 5 é a cena GameOver.tscn, script game_over.gd. O título “GAME OVER” vem em "
        "vermelho. A pontuação da partida e o recorde da sessão aparecem lado a lado. Na captura, "
        "os dois valores coincidem (42), porque o recorde é atualizado antes de a tela ser "
        "preenchida, sempre que a pontuação atual é maior. No centro, uma das cinco frases é "
        "sorteada. A da imagem diz: “Cada árvore que arde levou décadas para crescer. Respeite a "
        "natureza.” O botão “VOLTAR AO MENU” recarrega Menu.tscn. Ferramenta e linguagem: Godot "
        "Engine 4.6 e GDScript.",
    )
    add_body(
        doc,
        "As cinco frases possíveis estão no Quadro 1. O sorteio usa o tamanho da lista, então "
        "cada abertura da tela de fim pode mostrar um texto diferente. A assinatura é a mesma "
        "em todas: “Bombeiro Florestal”.",
    )

    add_caption(doc, "Quadro 1 – Frases sorteadas na tela de fim de jogo")
    quadro = doc.add_table(rows=6, cols=2)
    quadro.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_table_widths(quadro, [1.4, 14.0])
    set_tbl_borders(quadro, "quadro")
    q_headers = ["Nº", "Frase exibida"]
    frases = [
        "“Se as pessoas não jogassem cigarros na mata, ajudaria muito no meu trabalho.” — Bombeiro Florestal",
        "“Um cigarro jogado fora pode destruir milhares de hectares de floresta.” — Bombeiro Florestal",
        "“A maioria dos incêndios florestais não começa por acidente — começa por descuido.” — Bombeiro Florestal",
        "“Cada árvore que arde levou décadas para crescer. Respeite a natureza.” — Bombeiro Florestal",
        "“Prevenir um incêndio é sempre mais fácil do que apagá-lo.” — Bombeiro Florestal",
    ]
    for i, htxt in enumerate(q_headers):
        set_cell_text(quadro.rows[0].cells[i], htxt, size=10, bold=True, align="center")
    for i, frase in enumerate(frases, start=1):
        set_cell_text(quadro.rows[i].cells[0], str(i), size=10, bold=False, align="center")
        set_cell_text(quadro.rows[i].cells[1], frase, size=10, bold=False, align="left")
    prevent_row_break(quadro)
    add_source(doc, "Fonte: Os autores (2026).")

    # 5
    add_heading_custom(doc, "5 CONSIDERAÇÕES FINAIS")
    add_body(
        doc,
        "O Smoke Ahead ficou jogável do menu até a volta ao menu. A regra cabe em um clique, a "
        "dificuldade muda o tempo e a quantidade de focos, e a derrota não devolve o jogador para "
        "uma tela vazia: devolve uma frase. Para uma atividade de extensão, esse é o resultado que "
        "dá para mostrar e para levar a uma ação curta, num computador.",
    )
    add_body(
        doc,
        "O impacto que o grupo pode afirmar é o do produto e o da própria formação. Saímos de um "
        "documento de desenho e chegamos a cenas, sinais, placar e som. O impacto sobre o público "
        "ainda não foi medido. Não houve aplicação com turma, feira ou corpo de bombeiros, nem "
        "questionário antes e depois. Dizer que o jogo conscientiza seria antecipar um resultado "
        "que a partida, sozinha, não comprova. O que ela faz é colocar o tema na mão de quem joga, "
        "por alguns minutos.",
    )
    add_body(
        doc,
        "Há melhorias claras. Gravar o recorde em arquivo, exportar para o navegador e testar o "
        "jogo com quem não participou do código são os três passos mais úteis. As frases, hoje "
        "escritas pelo grupo, ganhariam se passassem por leitura de quem trabalha com incêndio "
        "florestal. Um modo com tempo fixo de partida, em vez de só três vidas, ajudaria numa "
        "oficina, porque todo mundo termina junto. Nada disso muda o que esta versão já é: um "
        "jogo pequeno, feito no Godot, sobre não deixar o foco consumir a floresta por omissão.",
    )

    # REFERÊNCIAS
    add_heading_custom(doc, "REFERÊNCIAS")
    refs = [
        "BRASIL. Conselho Nacional de Educação. Câmara de Educação Superior. Resolução nº 7, de 18 de dezembro de 2018. Estabelece as Diretrizes para a Extensão na Educação Superior Brasileira e regimenta o disposto na Meta 12.7 da Lei nº 13.005, de 25 de junho de 2014. Diário Oficial da União: seção 1, Brasília, DF, p. 49-50, 19 dez. 2018.",
        "CERVELIN, Graziela. Elaboração de trabalhos acadêmicos, segundo as normas da ABNT. 4. ed. Organização de Leandro Henrique Magalhães. Londrina: Ed. UniFil, 2026.",
        "FORPROEX – FÓRUM DE PRÓ-REITORES DE EXTENSÃO DAS INSTITUIÇÕES PÚBLICAS DE EDUCAÇÃO SUPERIOR BRASILEIRAS. Política Nacional de Extensão Universitária. Manaus: FORPROEX, 2012.",
        "GODOT ENGINE. Godot Docs. Versão 4.6. [S. l.], 2026. Disponível em: https://docs.godotengine.org/en/4.6/. Acesso em: 6 dez. 2026.",
        "MAPBIOMAS. Relatório anual do fogo no Brasil: 1985-2024. São Paulo: MapBiomas, 2025. DOI: https://doi.org/10.58053/MapBiomas/JKWSW7. Disponível em: https://brasil.mapbiomas.org/wp-content/uploads/sites/4/2025/06/RAF2024_24.06.2025_v2.pdf. Acesso em: 6 dez. 2026.",
        "MICHAEL, David; CHEN, Sande. Serious games: games that educate, train, and inform. Boston: Thomson Course Technology, 2006.",
        "PRENSKY, Marc. Digital game-based learning. New York: McGraw-Hill, 2001.",
        "SAVI, Rafael; ULBRICHT, Vania Ribas. Jogos digitais educacionais: benefícios e desafios. RENOTE: revista novas tecnologias na educação, Porto Alegre, v. 6, n. 1, 2008. DOI: https://doi.org/10.22456/1679-1916.14405. Disponível em: https://seer.ufrgs.br/renote/article/view/14405. Acesso em: 6 dez. 2026.",
    ]
    for ref in refs:
        p = doc.add_paragraph()
        set_paragraph_format(p, align="left", before=0, after=12, single=True)
        add_text(p, ref, size=12)

    core = doc.core_properties
    core.title = "Smoke Ahead: jogo digital de extensão sobre prevenção de incêndios florestais"
    core.subject = "Relatório de impacto – Práticas de Extensão II – UniFil"
    core.author = "Felipe Bortoto dos Santos; Matheus Gusmão Marques; Luiz Fernando Timoteo de Oliveira; Mateus Curti Rodrigues; Nathan Rodrigues Fraile Veiga; Luiz Felipe Gonsalves Silva; Tânia Camila Kochmanscky Goulart"
    core.category = "Artigo"
    core.language = "pt-BR"
    core.comments = "Elaborado sobre o Modelo Artigo-com-capa da UniFil (2023), com formatação ABNT."

    doc.save(OUT)
    print("RESUMO palavras:", len(RESUMO.split()))
    print("ABSTRACT palavras:", len(ABSTRACT.split()))
    print("salvo", OUT)


if __name__ == "__main__":
    build()
