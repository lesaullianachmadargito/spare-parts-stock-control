"""Pembantu tampilan buku kerja."""
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.worksheet.table import Table, TableStyleInfo
tipis = Side(style="thin", color="D3D9DE")
class Buku:
    def __init__(s, wb, kepala, tinta="1D2A33", isian="FFF1B8"): s.wb, s.kepala, s.tinta, s.isian = wb, kepala, tinta, isian
    def lembar(s, nama, judul, ket, lebar):
        w = s.wb.create_sheet(nama); w.sheet_view.showGridLines = False
        w["A1"] = judul; w["A1"].font = Font(name="Calibri", size=16, bold=True, color=s.tinta); w["A2"] = ket; w["A2"].font = Font(name="Calibri", size=10, color="55616D")
        for i, x in enumerate(lebar, 1): w.column_dimensions[L(i)].width = x
        w.page_setup.orientation = "landscape"; w.page_setup.fitToWidth = 1; w.page_setup.fitToHeight = 0; w.sheet_properties.pageSetUpPr.fitToPage = True
        return w
    def judul(s, w, r, nama, c0=1):
        for i, n in enumerate(nama, c0):
            c = w.cell(r, i, n); c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor=s.kepala); c.alignment = Alignment(wrap_text=True, vertical="center")
        w.row_dimensions[r].height = 34
    def baris(s, w, r, isi, fmt=None, c0=1):
        for i, v in enumerate(isi, c0):
            c = w.cell(r, i, v); c.border = Border(bottom=tipis)
            if fmt and fmt.get(i): c.number_format = fmt[i]
    def isi(s, w, alamat, v, fmt=None):
        c = w[alamat]; c.value = v; c.fill = PatternFill("solid", fgColor=s.isian); c.border = Border(tipis, tipis, tipis, tipis)
        if fmt: c.number_format = fmt
    def tabel(s, w, nama, ref):
        t = Table(displayName=nama, ref=ref); t.tableStyleInfo = TableStyleInfo(name="TableStyleLight1", showRowStripes=True); w.add_table(t)
