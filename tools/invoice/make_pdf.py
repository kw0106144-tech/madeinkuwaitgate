# Blank, fillable A4 TAX INVOICE (ETENDER GATE PORTAL / MADE IN UAE GATE), same layout as the original invoice.
import os, sys
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, white
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.pagesizes import A4

D = os.path.dirname(os.path.abspath(__file__))
F = os.path.join(D, "fonts")
for w in ("Light", "Regular", "Medium", "SemiBold", "Bold"):
    pdfmetrics.registerFont(TTFont("M-" + w, os.path.join(F, "Montserrat-%s.ttf" % w)))

BLUE, DARK, GREY, TXT, MUT, LINE = HexColor("#0679B0"), HexColor("#3B3D39"), HexColor("#DCDCDC"), HexColor("#1D1D1B"), HexColor("#4A4A48"), HexColor("#3B3D39")
FILL = HexColor("#F3F7FA")
W, H = A4
out = sys.argv[1]
# BG mode (tools/invoice/build_assets.py): no form fields and no dotted lines, ONE item row; the field boxes are written to LAYOUT
BG = os.environ.get("INVOICE_BG") == "1"
LAYOUT = []
c = canvas.Canvas(out, pagesize=A4)
c.setTitle("TAX INVOICE - MADE IN UAE GATE (blank template)")
c.setAuthor("ETENDER GATE PORTAL")
c.setSubject("Master tax invoice template")
form = c.acroForm
L, R = 41, W - 41  # margins as the original

def y(top):  # distance from the top of the page -> reportlab y
    return H - top

def txt(x, top, s, font="M-Regular", size=10, color=TXT, align="l"):
    c.setFont(font, size); c.setFillColor(color)
    if align == "r": c.drawRightString(x, y(top), s)
    elif align == "c": c.drawCentredString(x, y(top), s)
    else: c.drawString(x, y(top), s)

def field(name, x, top, w, h=13, size=9.5, align=0, tip=None, color=None):
    LAYOUT.append({"name": name, "x": round(x, 2), "top": round(top, 2), "w": round(w, 2), "size": size, "color": "blue" if color is BLUE else "text"})
    if BG: return
    c.setStrokeColor(HexColor("#B8C2C8")); c.setLineWidth(.5); c.setDash(1, 1.5); c.line(x, y(top) - 3.5, x + w, y(top) - 3.5); c.setDash()
    form.textfield(name=name, tooltip=tip or name, x=x, y=y(top) - 3, width=w, height=h, fontName="Helvetica", fontSize=size,
                   borderWidth=0, borderColor=None, fillColor=None, textColor=color or TXT, forceBorder=False, fieldFlags="", annotationFlags="print")
    if align:
        form._doc  # noqa (alignment is set below through /Q)

def uline(x, top, w):
    c.setStrokeColor(HexColor("#9AA3A9")); c.setLineWidth(.5); c.line(x, y(top) - 3.5, x + w, y(top) - 3.5)

# ---- header: logo + TAX INVOICE ----
c.drawImage(os.path.join(D, "img", "logo_clean.png"), L - 4, y(32) - 104, width=207, height=104, mask="auto", preserveAspectRatio=True)
txt(454, 92, "TAX INVOICE", "M-Regular", 23.5, TXT, "c")
txt(398, 112, "#", "M-Medium", 13, MUT)
field("Invoice Number", 410, 112, 92, 15, 12, tip="Invoice Number")

# ---- issuer ----
txt(L, 170, "MADE IN UAE GATE", "M-Bold", 13.5, BLUE)
txt(L, 183, "Issued by: ETENDER GATE PORTAL", "M-Medium", 8.5, MUT)
for i, s in enumerate(["Office No : 09-103 , Floor 1 , Umm Hueir Road ,", "Almakhawi Building , Oud Metha ,", "opposite Nasr Club , Dubai , UAE",
                       "P.O. Box : 340733"]):
    txt(L, 199 + i * 15.5, s, "M-Light", 10, TXT)
txt(378, 168, "TRN :", "M-Regular", 10, BLUE); txt(412, 168, "104120863600003", "M-Regular", 10, TXT)
txt(378, 193, "Invoice Date :", "M-Regular", 10, BLUE); field("Invoice Date", 452, 193, 108, tip="Invoice Date (e.g. 26 Nov, 2026)")

# ---- bill to ----
txt(L, 276, "Bill To", "M-SemiBold", 12, TXT); c.setStrokeColor(TXT); c.setLineWidth(.8); c.line(L, y(279), L + 55, y(279))
rows = [("Co. Name", "Customer / Company Name"), ("Address", "Address"), ("Tel No.", "Contact Number"), ("Email", "Email"), ("TRN / VAT No.", "Customer VAT / TRN")]
for i, (lab, name) in enumerate(rows):
    t = 297 + i * 17.5
    txt(L, t, lab, "M-SemiBold", 10, TXT); txt(L + 82, t, ":", "M-SemiBold", 10, TXT)
    field(name, L + 90, t, 300, tip=name)

# ---- items table ----
cols = [L, L + 24, 316, 364, 430, 488, R]  # #, item & description, qty, unit price, vat, amount
top = 386
c.setFillColor(DARK); c.rect(L, y(top + 27), R - L, 27, stroke=0, fill=1)
heads = [("#", "l"), ("Item & Description", "l"), ("Qty", "c"), ("Unit Price", "c"), ("VAT", "c"), ("Amount", "c")]
for i, (h_, a) in enumerate(heads):
    x = cols[i] + 9 if a == "l" else (cols[i] + cols[i + 1]) / 2
    txt(x, top + 17.5, h_, "M-Regular", 9.5, white, a)
txt((cols[3] + cols[4]) / 2, top + 25, "(AED)", "M-Light", 6.5, white, "c"); txt((cols[5] + cols[6]) / 2, top + 25, "(AED)", "M-Light", 6.5, white, "c")
txt((cols[4] + cols[5]) / 2, top + 25, "5%", "M-Light", 6.5, white, "c")
NROWS, RH = (1, 48) if BG else (2, 40)
for r in range(NROWS):
    t = top + 27 + r * RH
    txt(L + 9, t + 16, str(r + 1), "M-Regular", 9.5, TXT)
    field("Package %d" % (r + 1), cols[1] + 7, t + 15, cols[2] - cols[1] - 12, 12, 9, tip="Subscription Package (e.g. Premium package)")
    field("Service Description %d" % (r + 1), cols[1] + 7, t + 28, cols[2] - cols[1] - 12, 11, 7.5, tip="Service Description")
    field("Subscription Period %d" % (r + 1), cols[1] + 7, t + 40, cols[2] - cols[1] - 12, 11, 7.5, tip="Subscription Period (e.g. 26 Nov 2026 - 25 Nov 2027)")
    field("Qty %d" % (r + 1), cols[2] + 5, t + 17, cols[3] - cols[2] - 10, tip="Quantity")
    field("Unit Price %d" % (r + 1), cols[3] + 5, t + 17, cols[4] - cols[3] - 10, tip="Unit Price (AED)")
    field("VAT Amount %d" % (r + 1), cols[4] + 5, t + 17, cols[5] - cols[4] - 10, tip="VAT Amount 5% (AED)")
    field("Amount %d" % (r + 1), cols[5] + 5, t + 17, cols[6] - cols[5] - 10, tip="Line amount incl. VAT (AED)")
    c.setStrokeColor(HexColor("#C9CDCF") if r < NROWS - 1 else LINE); c.setLineWidth(.4 if r < NROWS - 1 else .8)
    c.line(L, y(t + RH), R, y(t + RH))
tb = top + 27 + NROWS * RH
# totals
txt(392, tb + 18, "Sub Total", "M-SemiBold", 9.5, TXT); field("Subtotal", 448, tb + 18, R - 452, tip="Subtotal before VAT (AED)")
txt(392, tb + 35, "VAT (5%)", "M-SemiBold", 9.5, TXT); field("VAT Total", 448, tb + 35, R - 452, tip="VAT Amount 5% (AED)")
c.setStrokeColor(LINE); c.setLineWidth(.8); c.line(L, y(tb + 43), R, y(tb + 43))
c.setFillColor(GREY); c.rect(366, y(tb + 68), R - 366, 25, stroke=0, fill=1)
txt(392, tb + 60, "Total", "M-SemiBold", 10.5, TXT); field("Grand Total", 448, tb + 60, R - 452, 14, 11, tip="Grand Total incl. VAT (AED)", color=BLUE)
txt(R - 4, tb + 77, "All amounts in AED", "M-Light", 6.5, MUT, "r")

# ---- tax summary ----
ts = tb + 82
txt(L + 2, ts, "Tax Summary", "M-Regular", 12.5, TXT)
c.setFillColor(DARK); c.rect(L, y(ts + 33), R - L, 25, stroke=0, fill=1)
txt(L + 10, ts + 24.5, "Tax Details", "M-Regular", 9.5, white)
txt(376, ts + 24.5, "Taxable Amount (AED)", "M-Regular", 9.5, white, "c"); txt(509, ts + 24.5, "Tax Amount (AED)", "M-Regular", 9.5, white, "c")
txt(L + 10, ts + 50, "Standard Rate ( 5% )", "M-Light", 9.5, TXT)
field("Taxable Amount", 330, ts + 50, 92, tip="Taxable Amount (AED)"); field("Tax Amount", 463, ts + 50, 92, tip="Tax Amount (AED)")
c.setStrokeColor(HexColor("#C9CDCF")); c.setLineWidth(.4); c.line(L, y(ts + 59), R, y(ts + 59))
txt(L + 10, ts + 76, "Total", "M-SemiBold", 9.5, TXT)
field("Taxable Total", 330, ts + 76, 92, tip="Taxable Total (AED)"); field("Tax Total", 463, ts + 76, 92, tip="Tax Total (AED)")
c.setStrokeColor(LINE); c.setLineWidth(.8); c.line(L, y(ts + 85), R, y(ts + 85))

# ---- bank details + stamp ----
bk = ts + 108
txt(L, bk, "Our Bank Account Details :", "M-Bold", 11, BLUE); c.setStrokeColor(BLUE); c.setLineWidth(.8); c.line(L, y(bk + 2.5), L + 170, y(bk + 2.5))
bank = [("Account Name", "ETENDER GATE PORTAL"), ("Account No.", "12861407920001"), ("IBAN", "AE860030012861407920001"), ("Bank Name", "ADCB"),
        ("Branch Name", "AL RIGGAH ROAD , DUBAI"), ("Swift Code", "ADCBAEAAXXX")]
for i, (a, b) in enumerate(bank):
    t = bk + 17 + i * 13
    txt(L, t, a, "M-Regular", 9.5, TXT); txt(L + 104, t, ": " + b, "M-Regular", 9.5, TXT)
txt(L, bk + 17 + 6 * 13 + 1, "Please quote the invoice number as the transfer reference.", "M-Light", 7.5, MUT)
c.drawImage(os.path.join(D, "img", "stamp_clean.png"), 455, y(bk - 20) - 112, width=100, height=112, mask="auto")
txt(508, bk + 76, "Finance Department", "M-Regular", 10, TXT, "c")

# ---- footer ----
c.setStrokeColor(MUT); c.setLineWidth(.5); c.line(L, y(H - 49), R, y(H - 49))
txt(W / 2, H - 30, "Mob : +971 5 69855558  |  Email : info@madeinuaegate.ae  |  Website : madeinuaegate.ae", "M-Regular", 8.5, TXT, "c")
txt(W / 2, H - 17, "Add: Office No: 09-103, Floor 1, Umm Hueir Road, Almakhawi Building, Oud Metha, opposite Nasr Club, Dubai, UAE", "M-Regular", 8, TXT, "c")
c.showPage(); c.save()
if BG:
    import json
    json.dump({"page": [W, H], "fields": LAYOUT}, open(out + ".layout.json", "w"), indent=1)
    sys.exit(0)
# right-align the money and quantity fields (/Q 2), centre the quantities (/Q 1)
from pypdf import PdfReader, PdfWriter
from pypdf.generic import NameObject, NumberObject
rd = PdfReader(out); wr = PdfWriter(); wr.append(rd)
for a in wr.pages[0].get("/Annots", []):
    o = a.get_object(); n = str(o.get("/T", ""))
    if n.startswith("Qty"): o[NameObject("/Q")] = NumberObject(1)
    elif any(n.startswith(k) for k in ("Unit Price", "VAT", "Amount", "Subtotal", "Grand", "Taxable", "Tax ")): o[NameObject("/Q")] = NumberObject(2)
wr._root_object["/AcroForm"][NameObject("/NeedAppearances")] = __import__("pypdf").generic.BooleanObject(True)
wr.add_metadata({"/Title": "TAX INVOICE - MADE IN UAE GATE (blank template)", "/Author": "ETENDER GATE PORTAL"})
with open(out, "wb") as f: wr.write(f)
print("pdf:", out, "bottom of bank block at", bk + 17 + 6 * 13 + 1, "footer line at", H - 62)
