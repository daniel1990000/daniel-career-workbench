"""Losslessly repackage a bounded set of historical PDFs to fit the 256 MiB hosting cap.
All filenames, extracted text, page geometry and rendered pixels must remain identical.
"""
from pathlib import Path
import fitz,json,hashlib
root=Path(__file__).resolve().parents[2];dest=root/'authoring/search_october17/pdf-compression-proof.json'
records=[];saved=0
for p in sorted((root/'dist/batch_2026-09-13').rglob('*cover_letter.pdf')):
 if saved>=2_500_000:break
 original=p.read_bytes();doc=fitz.open(stream=original,filetype='pdf');before_text=[pg.get_text() for pg in doc];before_pixels=[hashlib.sha256(pg.get_pixmap(matrix=fitz.Matrix(1.5,1.5),alpha=False).samples).hexdigest() for pg in doc];rects=[list(pg.rect) for pg in doc]
 doc.subset_fonts();optimized=doc.tobytes(garbage=4,deflate=True);doc.close()
 if len(optimized)>=len(original):continue
 doc=fitz.open(stream=optimized,filetype='pdf');assert [pg.get_text() for pg in doc]==before_text
 assert [list(pg.rect) for pg in doc]==rects
 assert [hashlib.sha256(pg.get_pixmap(matrix=fitz.Matrix(1.5,1.5),alpha=False).samples).hexdigest() for pg in doc]==before_pixels
 doc.close();p.write_bytes(optimized);saved+=len(original)-len(optimized)
 records.append({'path':str(p.relative_to(root/'dist')),'before_sha256':hashlib.sha256(original).hexdigest(),'after_sha256':hashlib.sha256(optimized).hexdigest(),'saved_bytes':len(original)-len(optimized),'render_108dpi_sha256':before_pixels,'text_equal':True,'page_geometry_equal':True})
dest.write_text(json.dumps({'saved_bytes':saved,'files':records},indent=2));print('Losslessly compressed',len(records),'historical PDFs; saved',saved,'bytes; every page text and rendered pixel unchanged.')
