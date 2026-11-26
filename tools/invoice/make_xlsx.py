# Master TAX INVOICE in Excel: same layout as the original, VAT / subtotal / total calculated automatically.
import os, sys
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side, Protection
from openpyxl.drawing.image import Image as XImg
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.workbook.defined_name import DefinedName
from openpyxl.comments import Comment

D = os.path.dirname(os.path.abspath(__file__))
out = sys.argv[1]
FN = "Montserrat"
BLUE, DARK, GREY, TXT, MUT = "0679B0", "3B3D39", "DCDCDC", "1D1D1B", "5A5A58"
INPUT = PatternFill("solid", fgColor="F3F7FA")
wb = Workbook(); ws = wb.active; ws.title = "Invoice"
ws.sheet_view.showGridLines = False
ws.sheet_view.zoomScale = 100

for col, w in zip("ABCDEFGHIJK", (2, 4.5, 16, 21, 7, 13, 12.5, 18, 2, 3, 22)):
    ws.column_dimensions[col].width = w

def f(size=10, bold=False, color=TXT, weight=None, underline=None, italic=False):
    return Font(name=FN, size=size, bold=bold, color=color, underline=underline, italic=italic)
def put(ref, val=None, font=None, align=None, merge=None, fill=None, num=None, inp=False):
    c = ws[ref]
    if val is not None: c.value = val
    if font: c.font = font
    c.alignment = align or Alignment(vertical="center")
    if fill: c.fill = fill
    if num: c.number_format = num
    if merge: ws.merge_cells(merge)
    if inp:
        c.protection = Protection(locked=False)
        if merge:
            for row in ws[merge]:
                for x in row: x.protection = Protection(locked=False); x.fill = INPUT
        else:
            c.fill = INPUT
    return c
L_, R_, C_ = Alignment(horizontal="left", vertical="center"), Alignment(horizontal="right", vertical="center"), Alignment(horizontal="center", vertical="center")
WRAP = Alignment(horizontal="left", vertical="center", wrap_text=True)
thin = Side(style="thin", color="C9CDCF"); strong = Side(style="medium", color=DARK); dots = Side(style="hair", color="B8C2C8")
def hline(row, side, c1="B", c2="H"):
    for col in "BCDEFGH"[("BCDEFGH".index(c1)):("BCDEFGH".index(c2) + 1)]:
        cell = ws["%s%d" % (col, row)]; cell.border = Border(bottom=side, top=cell.border.top)
def fillrow(row, color, c1="B", c2="H"):
    for col in "BCDEFGH"[("BCDEFGH".index(c1)):("BCDEFGH".index(c2) + 1)]:
        ws["%s%d" % (col, row)].fill = PatternFill("solid", fgColor=color)

# ---- header ----
for r in range(1, 8): ws.row_dimensions[r].height = 17
logo = XImg(os.path.join(D, "img", "logo_clean.png")); logo.width, logo.height = 262, 127
ws.add_image(logo, "B2")
put("F3", "TAX INVOICE", f(22), C_, "F3:H4")
put("F5", "#", f(13, True, MUT), R_)
put("G5", None, f(13, True), L_, "G5:H5", inp=True)
ws["G5"].comment = Comment("Invoice Number", "ETENDER GATE PORTAL")

put("B10", "MADE IN UAE GATE", f(14, True, BLUE), L_, "B10:E10"); ws.row_dimensions[10].height = 22
put("B11", "Issued by: ETENDER GATE PORTAL", f(8.5, True, MUT), L_, "B11:E11")
addr = ["Office No : 09-103 , Floor 1 , Umm Hueir Road ,", "Almakhawi Building , Oud Metha ,", "opposite Nasr Club , Dubai , UAE", "P.O. Box : 340733"]
for i, s in enumerate(addr):
    put("B%d" % (12 + i), s, f(10, color=TXT), L_, "B%d:E%d" % (12 + i, 12 + i))
put("F10", "TRN :", f(10, color=BLUE), R_); put("G10", "104120863600003", f(10), L_, "G10:H10")
put("F12", "Invoice Date :", f(10, color=BLUE), R_); put("G12", None, f(10), L_, "G12:H12", inp=True, num="dd mmm, yyyy")
ws["G12"].comment = Comment("Invoice Date (type a date, e.g. 26/11/2026)", "ETENDER GATE PORTAL")

# ---- bill to ----
put("B18", "Bill To", f(12, True, underline="single"), L_, "B18:C18"); ws.row_dimensions[18].height = 22
bill = [("Co. Name", "Customer / Company Name"), ("Address", "Address"), ("Tel No.", "Contact Number"), ("Email", "Email"), ("TRN / VAT No.", "Customer VAT / TRN")]
for i, (lab, tip) in enumerate(bill):
    r = 19 + i; ws.row_dimensions[r].height = 18
    put("B%d" % r, lab + " :", f(10, True), L_, "B%d:C%d" % (r, r))
    put("D%d" % r, None, f(10), L_, "D%d:H%d" % (r, r), inp=True)
    ws["D%d" % r].comment = Comment(tip, "ETENDER GATE PORTAL")

# ---- items ----
H0 = 26
ws.row_dimensions[H0].height = 30
fillrow(H0, DARK)
for ref, val, al in (("B", "#", C_), ("C", "Item & Description", L_), ("E", "Qty", C_), ("F", "Unit Price\n(AED)", C_), ("G", "VAT\n(AED)", C_), ("H", "Amount\n(AED)", C_)):
    put("%s%d" % (ref, H0), val, f(9.5, color="FFFFFF"), Alignment(horizontal=al.horizontal, vertical="center", wrap_text=True))
ws.merge_cells("C%d:D%d" % (H0, H0))
N = 4
first = H0 + 1
pkg_dv = DataValidation(type="list", formula1="=Packages!$B$2:$B$6", allow_blank=True, showErrorMessage=False,
                        promptTitle="Subscription Package", prompt="Pick a package or type any item", showInputMessage=True)
ws.add_data_validation(pkg_dv)
item_rows = []
for k in range(N):
    r = first + k * 3; item_rows.append(r)
    for j, h in enumerate((19, 14, 14)): ws.row_dimensions[r + j].height = h
    put("B%d" % r, k + 1, f(9.5), C_)
    put("C%d" % r, None, f(9.5, True), L_, "C%d:D%d" % (r, r), inp=True); pkg_dv.add("C%d" % r)
    ws["C%d" % r].comment = Comment("Subscription Package (pick from the list or type)", "ETENDER GATE PORTAL")
    put("C%d" % (r + 1), None, f(8, color=MUT), L_, "C%d:D%d" % (r + 1, r + 1), inp=True)
    ws["C%d" % (r + 1)].comment = Comment("Service Description", "ETENDER GATE PORTAL")
    put("C%d" % (r + 2), None, f(8, color=MUT), L_, "C%d:D%d" % (r + 2, r + 2), inp=True)
    ws["C%d" % (r + 2)].comment = Comment("Subscription Period, e.g. 26 Nov 2026 - 25 Nov 2027", "ETENDER GATE PORTAL")
    put("E%d" % r, None, f(9.5), C_, inp=True, num="#,##0.##")
    # unit price: typed, or the package's price when left empty
    # unit price: the package's price from the Packages sheet, or the custom price typed in K (outside the printed page)
    put("K%d" % r, None, f(9.5), R_, inp=True, num="#,##0.00")
    put("F%d" % r, '=IF(K{r}<>"",K{r},IF(C{r}="","",IFERROR(VLOOKUP(C{r},Packages!$B$2:$C$6,2,FALSE),"")))'.format(r=r), f(9.5), R_, num="#,##0.00")
    # hidden helper columns L (taxable), M (VAT)
    ws["L%d" % r] = '=IF(N(F{r})=0,0,ROUND(N(E{r})*F{r},2))'.format(r=r)
    ws["M%d" % r] = '=ROUND(L{r}*VAT_RATE,2)'.format(r=r)
    put("G%d" % r, '=IF(L{r}=0,"",M{r})'.format(r=r), f(9.5), R_, num="#,##0.00")
    put("H%d" % r, '=IF(L{r}=0,"",L{r}+M{r})'.format(r=r), f(9.5, True), R_, num="#,##0.00")
    put("G%d" % (r + 1), '=IF(L{r}=0,"",VAT_RATE)'.format(r=r), f(7.5, color=MUT), R_, num="0.00%")
    hline(r + 2, thin if k < N - 1 else strong)
last = first + N * 3 - 1
for col in "LM": ws.column_dimensions[col].hidden = True
put("K%d" % H0, "Custom unit price (AED)\noptional - not printed", f(8, True, MUT), Alignment(horizontal="center", vertical="center", wrap_text=True))
ws["K%d" % H0].comment = Comment("Leave empty to use the package price from the Packages sheet; type a price here for any other item or a special price.", "ETENDER GATE PORTAL")

# ---- totals ----
t = last + 2
ws.row_dimensions[t].height = 19; ws.row_dimensions[t + 1].height = 19; ws.row_dimensions[t + 2].height = 19
put("E%d" % t, "VAT Rate", f(8, color=MUT), R_)
put("F%d" % t, 0.05, f(9.5, True), C_, inp=True, num="0.00%")
ws["F%d" % t].comment = Comment("VAT Rate (UAE standard rate 5%)", "ETENDER GATE PORTAL")
wb.defined_names["VAT_RATE"] = DefinedName("VAT_RATE", attr_text="Invoice!$F$%d" % t)
rng = lambda col: "%s%d:%s%d" % (col, first, col, last)
put("G%d" % t, "Sub Total", f(9.5, True), R_)
put("H%d" % t, "=SUM(%s)" % rng("L"), f(10.5, True), R_, num='#,##0.00 "AED"')
put("G%d" % (t + 1), '="VAT ("&TEXT(VAT_RATE,"0%")&")"', f(9.5, True), R_)
put("H%d" % (t + 1), "=SUM(%s)" % rng("M"), f(10.5, True), R_, num='#,##0.00 "AED"')
hline(t + 1, strong)
ws.row_dimensions[t + 2].height = 26
fillrow(t + 2, GREY, "F", "H")
put("G%d" % (t + 2), "Total", f(10.5, True), R_)
put("H%d" % (t + 2), "=H%d+H%d" % (t, t + 1), f(12, True, BLUE), R_, num='#,##0.00 "AED"')
put("B%d" % (t + 2), "All amounts in UAE Dirhams (AED)", f(7, color=MUT, italic=True), L_, "B%d:D%d" % (t + 2, t + 2))

# ---- tax summary ----
s = t + 4
put("B%d" % s, "Tax Summary", f(12.5), L_, "B%d:D%d" % (s, s)); ws.row_dimensions[s].height = 24
h = s + 1; ws.row_dimensions[h].height = 27; fillrow(h, DARK)
put("B%d" % h, "Tax Details", f(9.5, color="FFFFFF"), L_, "B%d:E%d" % (h, h))
put("F%d" % h, "Taxable Amount (AED)", f(9.5, color="FFFFFF"), C_, "F%d:G%d" % (h, h))
put("H%d" % h, "Tax Amount (AED)", f(9.5, color="FFFFFF"), Alignment(horizontal="center", vertical="center", wrap_text=True))
r1 = h + 1; ws.row_dimensions[r1].height = 22
put("B%d" % r1, '="Standard Rate ( "&TEXT(VAT_RATE,"0%")&" )"', f(9.5), L_, "B%d:E%d" % (r1, r1))
put("F%d" % r1, "=H%d" % t, f(9.5), C_, "F%d:G%d" % (r1, r1), num="#,##0.00")
put("H%d" % r1, "=H%d" % (t + 1), f(9.5), C_, num="#,##0.00")
hline(r1, thin)
r2 = r1 + 1; ws.row_dimensions[r2].height = 22
put("B%d" % r2, "Total", f(9.5, True), L_, "B%d:E%d" % (r2, r2))
put("F%d" % r2, "=F%d" % r1, f(9.5, True), C_, "F%d:G%d" % (r2, r2), num='#,##0.00 "AED"')
put("H%d" % r2, "=H%d" % r1, f(9.5, True), C_, num='#,##0.00 "AED"')
hline(r2, strong)

# ---- bank details + stamp ----
b = r2 + 2
put("B%d" % b, "Our Bank Account Details :", f(11, True, BLUE, underline="single"), L_, "B%d:E%d" % (b, b)); ws.row_dimensions[b].height = 22
bank = [("Account Name", "ETENDER GATE PORTAL"), ("Account No.", "12861407920001"), ("IBAN", "AE860030012861407920001"), ("Bank Name", "ADCB"),
        ("Branch Name", "AL RIGGAH ROAD , DUBAI"), ("Swift Code", "ADCBAEAAXXX")]
for i, (k_, v) in enumerate(bank):
    r = b + 1 + i; ws.row_dimensions[r].height = 16
    put("B%d" % r, k_, f(9.5), L_, "B%d:C%d" % (r, r)); put("D%d" % r, ": " + v, f(9.5), L_, "D%d:E%d" % (r, r))
note = b + 7
put("B%d" % note, "Please quote the invoice number as the transfer reference.", f(7.5, color=MUT, italic=True), L_, "B%d:E%d" % (note, note))
stamp = XImg(os.path.join(D, "img", "stamp_clean.png")); stamp.width, stamp.height = 118, 133
ws.add_image(stamp, "G%d" % (b - 1))
put("G%d" % (b + 6), "Finance Department", f(10), C_, "G%d:H%d" % (b + 6, b + 6))

# ---- footer ----
fo = note + 2
hline(fo - 1, Side(style="thin", color=MUT))
put("B%d" % fo, "Mob : +971 5 69855558  |  Email : info@madeinuaegate.ae  |  Website : madeinuaegate.ae", f(8.5), C_, "B%d:H%d" % (fo, fo))
put("B%d" % (fo + 1), "Add: Office No: 09-103, Floor 1, Umm Hueir Road, Almakhawi Building, Oud Metha, opposite Nasr Club, Dubai, UAE", f(7.5), C_, "B%d:H%d" % (fo + 1, fo + 1))

# ---- print setup: one A4 page ----
ws.print_area = "A1:I%d" % (fo + 1)
ws.page_setup.paperSize = ws.PAPERSIZE_A4; ws.page_setup.orientation = "portrait"
ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 1; ws.sheet_properties.pageSetUpPr.fitToPage = True
ws.print_options.horizontalCentered = True
ws.page_margins.left = ws.page_margins.right = 0.35; ws.page_margins.top = 0.35; ws.page_margins.bottom = 0.3
ws.page_margins.header = ws.page_margins.footer = 0
# formulas and fixed company data are protected (no password: Review -> Unprotect Sheet); the shaded cells are the ones to fill
ws.protection.sheet = True; ws.protection.formatCells = False; ws.protection.formatColumns = False; ws.protection.formatRows = False
ws.protection.insertRows = True

# ---- packages (official yearly prices, AED, before VAT) ----
pk = wb.create_sheet("Packages")
pk.sheet_view.showGridLines = False
pk["B1"], pk["C1"] = "Subscription Package", "Yearly price (AED, before VAT)"
for c in (pk["B1"], pk["C1"]): c.font = Font(name=FN, bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor=DARK); c.alignment = C_
plans = [("Company profile only", 4000), ("Basic package", 10000), ("Premium package", 25000), ("Core Partner package", 50000), ("Strategic Partner package", 100000)]
for i, (n, p) in enumerate(plans):
    pk["B%d" % (i + 2)] = n; pk["C%d" % (i + 2)] = p
    pk["B%d" % (i + 2)].font = Font(name=FN); pk["C%d" % (i + 2)].font = Font(name=FN); pk["C%d" % (i + 2)].number_format = "#,##0.00"
pk["B8"] = "Edit names or prices here; the invoice's package list and default unit price follow this table."
pk["B8"].font = Font(name=FN, size=8, italic=True, color=MUT)
pk.column_dimensions["A"].width = 2; pk.column_dimensions["B"].width = 30; pk.column_dimensions["C"].width = 30
wb.active = 0
wb.properties.title = "TAX INVOICE - MADE IN UAE GATE"; wb.properties.creator = "ETENDER GATE PORTAL"
wb.save(out)
print("xlsx:", out, "items", item_rows, "totals row", t, "vat cell F%d" % t)
