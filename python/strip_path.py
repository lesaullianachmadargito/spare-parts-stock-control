"""Remove the local folder path that Excel stores in workbook.xml."""
import re, shutil, sys, zipfile
src = sys.argv[1]; tmp = src + ".tmp"
with zipfile.ZipFile(src) as a, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as b:
    for i in a.infolist():
        d = a.read(i.filename)
        if i.filename == "xl/workbook.xml":
            d = re.sub(rb"<mc:AlternateContent.*?</mc:AlternateContent>", b"", d, flags=re.S)
        b.writestr(i, d)
shutil.move(tmp, src)
