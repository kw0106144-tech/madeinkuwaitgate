# Master TAX INVOICE in Word: same layout as the original; every customer / transaction value is a click-to-type field (content control).
import os, sys
from docx import Document
from docx.shared import Pt, Cm, RGBColor, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

D = os.path.dirname(os.path.abspath(__file__))
out = sys.argv[1]
FN = "Montserrat"
BLUE, DARK, GREY, TXT, MUT, PH = "0679B0", "3B3D39", "DCDCDC", "1D1D1B", "5A5A58", "8A949B"

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21), Cm(29.7)
sec.left_margin = sec.right_margin = Cm(1.45); sec.top_margin = Cm(1.0); sec.bottom_margin = Cm(1.6)
sec.header_distance = Cm(0.5); sec.footer_distance = Cm(0.45)
CW = sec.page_width - sec.left_margin - sec.right_margin

st = doc.styles["Normal"]; st.font.name = FN; st.font.size = Pt(9.5); st.font.color.rgb = RGBColor.from_string(TXT)
st.element.rPr.rFonts.set(qn("w:eastAsia"), FN); st.element.rPr.rFonts.set(qn("w:cs"), FN)
st.paragraph_format.space_after = Pt(0); st.paragraph_format.space_before = Pt(0); st.paragraph_format.line_spacing = 1.08
doc.core_properties.title = "TAX INVOICE - MADE IN UAE GATE"; doc.core_properties.author = "ETENDER GATE PORTAL"

def rpr(run, size=None, bold=None, color=None, underline=None, italic=None):
    if size: run.font.size = Pt(size)
    if bold is not None: run.font.bold = bold
    if color: run.font.color.rgb = RGBColor.from_string(color)
    if underline: run.font.underline = True
    if italic: run.font.italic = True
    return run

def para(cell_or_doc, text="", size=9.5, bold=False, color=TXT, align=None, after=0, before=0, underline=False, italic=False, first=False):
    p = cell_or_doc.paragraphs[0] if first and cell_or_doc.paragraphs and not cell_or_doc.paragraphs[0].text and not cell_or_doc.paragraphs[0]._p.xpath("./w:sdt|./w:r") else cell_or_doc.add_paragraph()
    if align: p.alignment = align
    p.paragraph_format.space_after = Pt(after); p.paragraph_format.space_before = Pt(before)
    if text: rpr(p.add_run(text), size, bold, color, underline, italic)
    return p

def field(p, placeholder, size=9.5, bold=False, color=TXT, tag=None):
    """an inline plain-text content control showing [placeholder] until the user types"""
    sdt = OxmlElement("w:sdt"); pr = OxmlElement("w:sdtPr")
    r_ = OxmlElement("w:rPr")
    for k, v in (("w:rFonts", None), ("w:b", bold), ("w:color", color), ("w:sz", size)):
        if k == "w:rFonts":
            e = OxmlElement(k); [e.set(qn(a), FN) for a in ("w:ascii", "w:hAnsi", "w:cs")]; r_.append(e)
        elif k == "w:b":
            if v: r_.append(OxmlElement("w:b"))
        elif k == "w:color":
            e = OxmlElement(k); e.set(qn("w:val"), v); r_.append(e)
        else:
            e = OxmlElement(k); e.set(qn("w:val"), str(int(v * 2))); r_.append(e)
    pr.append(r_)
    al = OxmlElement("w:alias"); al.set(qn("w:val"), tag or placeholder); pr.append(al)
    tg = OxmlElement("w:tag"); tg.set(qn("w:val"), tag or placeholder); pr.append(tg)
    pr.append(OxmlElement("w:showingPlcHdr"))
    tx = OxmlElement("w:text"); pr.append(tx)
    sdt.append(pr)
    content = OxmlElement("w:sdtContent"); r = OxmlElement("w:r"); rp = OxmlElement("w:rPr")
    e = OxmlElement("w:rFonts"); [e.set(qn(a), FN) for a in ("w:ascii", "w:hAnsi", "w:cs")]; rp.append(e)
    c = OxmlElement("w:color"); c.set(qn("w:val"), PH); rp.append(c)
    sz = OxmlElement("w:sz"); sz.set(qn("w:val"), str(int(size * 2))); rp.append(sz)
    r.append(rp); t = OxmlElement("w:t"); t.text = "[" + placeholder + "]"; t.set(qn("xml:space"), "preserve"); r.append(t)
    content.append(r); sdt.append(content); p._p.append(sdt)
    return sdt

def shade(cell, color):
    tcPr = cell._tc.get_or_add_tcPr(); s = OxmlElement("w:shd"); s.set(qn("w:val"), "clear"); s.set(qn("w:color"), "auto"); s.set(qn("w:fill"), color); tcPr.append(s)

def borders(cell, top=None, bottom=None):
    tcPr = cell._tc.get_or_add_tcPr(); b = OxmlElement("w:tcBorders")
    for side, spec in (("top", top), ("bottom", bottom)):
        if spec:
            e = OxmlElement("w:" + side); e.set(qn("w:val"), "single"); e.set(qn("w:sz"), str(spec[0])); e.set(qn("w:color"), spec[1]); b.append(e)
    tcPr.append(b)

def margins(cell, left=None, right=None, top=None, bottom=None):
    tcPr = cell._tc.get_or_add_tcPr(); m = OxmlElement("w:tcMar")
    for side, v in (("left", left), ("right", right), ("top", top), ("bottom", bottom)):
        if v is not None:
            e = OxmlElement("w:" + side); e.set(qn("w:w"), str(int(v * 20))); e.set(qn("w:type"), "dxa"); m.append(e)
    tcPr.append(m)

def table(rows, widths, borderless=True):
    t = doc.add_table(rows=rows, cols=len(widths)); t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.autofit = False
    tblPr = t._tbl.tblPr
    lay = OxmlElement("w:tblLayout"); lay.set(qn("w:type"), "fixed"); tblPr.append(lay)
    if borderless:
        b = OxmlElement("w:tblBorders")
        for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
            e = OxmlElement("w:" + side); e.set(qn("w:val"), "nil"); b.append(e)
        tblPr.append(b)
    tot = sum(widths)
    for row in t.rows:
        for i, c in enumerate(row.cells):
            c.width = Emu(int(CW * widths[i] / tot))
    for i, col in enumerate(t.columns):
        col.width = Emu(int(CW * widths[i] / tot))
    return t

def row_h(row, pt):
    trPr = row._tr.get_or_add_trPr(); h = OxmlElement("w:trHeight"); h.set(qn("w:val"), str(int(pt * 20))); h.set(qn("w:hRule"), "atLeast"); trPr.append(h)

def gap(pt):
    p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(0); r = p.add_run(""); p.paragraph_format.line_spacing = Pt(pt)
    return p

# body starts with an empty paragraph python-docx created; reuse it as a tiny spacer
pass

# ---- header: logo | TAX INVOICE ----
t = table(1, [52, 48])
c0, c1 = t.rows[0].cells
p = para(c0, first=True); p.add_run().add_picture(os.path.join(D, "img", "logo_clean.png"), width=Cm(7.3))
c1.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
para(c1, "TAX INVOICE", 23, False, TXT, WD_ALIGN_PARAGRAPH.CENTER, first=True)
p = para(c1, "# ", 13, True, MUT, WD_ALIGN_PARAGRAPH.CENTER, before=2); field(p, "Invoice Number", 13, True)
gap(4)

# ---- issuer | TRN + date ----
t = table(1, [56, 44]); c0, c1 = t.rows[0].cells
para(c0, "MADE IN UAE GATE", 13.5, True, BLUE, first=True)
para(c0, "Issued by: ETENDER GATE PORTAL", 8, True, MUT, after=2)
for s in ["Office No : 09-103 , Floor 1 , Umm Hueir Road ,", "Almakhawi Building , Oud Metha ,", "opposite Nasr Club , Dubai , UAE", "P.O. Box : 340733"]:
    para(c0, s, 10, False, TXT, after=0.5)
p = para(c1, "TRN : ", 10, False, BLUE, first=True, before=2); rpr(p.add_run("104120863600003"), 10, False, TXT)
p = para(c1, "Invoice Date : ", 10, False, BLUE, before=12); field(p, "Invoice Date", 10)
gap(8)

# ---- bill to ----
p = para(doc, "Bill To", 12, True, TXT, underline=True, after=4)
t = table(5, [22, 78])
for i, (lab, ph) in enumerate([("Co. Name", "Customer / Company Name"), ("Address", "Address"), ("Tel No.", "Contact Number"), ("Email", "Email"),
                              ("TRN / VAT No.", "Customer VAT / TRN")]):
    a, b = t.rows[i].cells; row_h(t.rows[i], 15)
    para(a, lab, 10, True, first=True); p = para(b, ": ", 10, True, first=True); field(p, ph, 10)
gap(8)

# ---- items ----
W6 = [5, 47, 9, 13, 12, 14]
t = table(4, W6, borderless=True)
heads = [("#", None), ("Item & Description", None), ("Qty", WD_ALIGN_PARAGRAPH.CENTER), ("Unit Price (AED)", WD_ALIGN_PARAGRAPH.CENTER),
         ("VAT 5% (AED)", WD_ALIGN_PARAGRAPH.CENTER), ("Amount (AED)", WD_ALIGN_PARAGRAPH.CENTER)]
row_h(t.rows[0], 24)
for i, (h, al) in enumerate(heads):
    c = t.rows[0].cells[i]; shade(c, DARK); c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER; margins(c, left=5, right=5)
    para(c, h, 9, False, "FFFFFF", al, first=True)
for r in range(1, 4):
    row = t.rows[r]; row_h(row, 34)
    last = r == 3
    for i, c in enumerate(row.cells):
        c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP; margins(c, left=5, right=5, top=4, bottom=3)
        borders(c, bottom=(8 if last else 4, DARK if last else "C9CDCF"))
    para(row.cells[0], str(r), 9.5, first=True)
    c = row.cells[1]
    p = para(c, first=True); field(p, "Subscription Package", 9.5, True)
    p = para(c); field(p, "Service Description", 8, color=MUT)
    p = para(c); field(p, "Subscription Period", 8, color=MUT)
    for i, ph in ((2, "Qty"), (3, "Unit Price"), (4, "VAT"), (5, "Amount")):
        p = para(row.cells[i], align=WD_ALIGN_PARAGRAPH.CENTER if i == 2 else WD_ALIGN_PARAGRAPH.RIGHT, first=True); field(p, ph, 9, i == 5)

# ---- totals ----
t = table(3, [52, 20, 28])
for i, (lab, ph) in enumerate([("Sub Total", "Subtotal"), ("VAT (5%)", "VAT Amount"), ("Total", "Grand Total")]):
    row = t.rows[i]; row_h(row, 21 if i < 2 else 24)
    a, b, c = row.cells
    for x in (b, c): x.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER; margins(x, left=6, right=6)
    para(b, lab, 10 if i < 2 else 10.5, True, first=True)
    p = para(c, align=WD_ALIGN_PARAGRAPH.RIGHT, first=True); field(p, ph, 10.5 if i < 2 else 11.5, True, BLUE if i == 2 else TXT); rpr(p.add_run("  AED"), 10 if i < 2 else 11, True, BLUE if i == 2 else TXT)
    if i == 1:
        for x in (a, b, c): borders(x, bottom=(8, DARK))
    if i == 2:
        shade(b, GREY); shade(c, GREY)
gap(4)

# ---- tax summary ----
para(doc, "Tax Summary", 12.5, False, TXT, after=4)
t = table(3, [50, 26, 24])
row_h(t.rows[0], 24)
for i, (h, al) in enumerate([("Tax Details", None), ("Taxable Amount (AED)", WD_ALIGN_PARAGRAPH.CENTER), ("Tax Amount (AED)", WD_ALIGN_PARAGRAPH.CENTER)]):
    c = t.rows[0].cells[i]; shade(c, DARK); c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER; margins(c, left=8, right=6)
    para(c, h, 9, False, "FFFFFF", al, first=True)
for r, (lab, bold, ph1, ph2) in enumerate([("Standard Rate ( 5% )", False, "Taxable Amount", "Tax Amount"), ("Total", True, "Taxable Total", "Tax Total")], 1):
    row = t.rows[r]; row_h(row, 21)
    for c in row.cells:
        c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER; margins(c, left=8, right=6)
        borders(c, bottom=(8, DARK) if r == 2 else (4, "C9CDCF"))
    para(row.cells[0], lab, 9.5, bold, first=True)
    p = para(row.cells[1], align=WD_ALIGN_PARAGRAPH.CENTER, first=True); field(p, ph1, 9.5, bold)
    p = para(row.cells[2], align=WD_ALIGN_PARAGRAPH.CENTER, first=True); field(p, ph2, 9.5, bold)
gap(6)

# ---- bank details | stamp ----
t = table(1, [70, 30]); a, b = t.rows[0].cells
para(a, "Our Bank Account Details :", 11, True, BLUE, underline=True, first=True, after=3)
inner = a.add_table(rows=6, cols=2)
for i, (k, v) in enumerate([("Account Name", "ETENDER GATE PORTAL"), ("Account No.", "12861407920001"), ("IBAN", "AE860030012861407920001"), ("Bank Name", "ADCB"),
                            ("Branch Name", "AL RIGGAH ROAD , DUBAI"), ("Swift Code", "ADCBAEAAXXX")]):
    x, y_ = inner.rows[i].cells; x.width = Cm(3.4); y_.width = Cm(8.4)
    margins(x, left=0, right=0); margins(y_, left=0, right=0)
    para(x, k, 9.5, first=True); para(y_, ": " + v, 9.5, first=True)
inner.columns[0].width = Cm(3.4); inner.columns[1].width = Cm(8.4)
para(a, "Please quote the invoice number as the transfer reference.", 7.5, False, MUT, italic=True, before=3)
b.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.BOTTOM
p = para(b, align=WD_ALIGN_PARAGRAPH.CENTER, first=True); p.add_run().add_picture(os.path.join(D, "img", "stamp_clean.png"), width=Cm(3.0))
para(b, "Finance Department", 10, False, TXT, WD_ALIGN_PARAGRAPH.CENTER)

# ---- footer (bottom of every page) ----
ft = sec.footer; fp = ft.paragraphs[0]
pPr = fp._p.get_or_add_pPr(); bd = OxmlElement("w:pBdr"); top = OxmlElement("w:top")
top.set(qn("w:val"), "single"); top.set(qn("w:sz"), "4"); top.set(qn("w:space"), "6"); top.set(qn("w:color"), MUT); bd.append(top); pPr.append(bd)
fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
rpr(fp.add_run("Mob : +971 5 69855558  |  Email : info@madeinuaegate.ae  |  Website : madeinuaegate.ae"), 8.5)
f2 = ft.add_paragraph(); f2.alignment = WD_ALIGN_PARAGRAPH.CENTER
rpr(f2.add_run("Add: Office No: 09-103, Floor 1, Umm Hueir Road, Almakhawi Building, Oud Metha, opposite Nasr Club, Dubai, UAE"), 7.5)
hp = sec.header.paragraphs[0]; hp.paragraph_format.line_spacing = Pt(1)
doc.save(out)
print("docx:", out)
