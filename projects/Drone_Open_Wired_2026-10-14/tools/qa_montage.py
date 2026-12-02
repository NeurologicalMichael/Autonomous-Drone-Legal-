from pathlib import Path
import pymupdf
ROOT=Path(__file__).absolute().parents[1]
files=sorted((ROOT/'presentation').glob('0[1-7]_*.png'))
doc=pymupdf.open();page=doc.new_page(width=1600,height=1230)
for i,path in enumerate(files):
 x=(i%3)*533;y=(i//3)*410
 page.insert_image(pymupdf.Rect(x+4,y+30,x+529,y+405),filename=str(path),keep_proportion=True)
 page.insert_text((x+8,y+22),path.stem.replace('_',' '),fontsize=16,color=(.14,.2,.25))
page.get_pixmap().save(ROOT/'verification/all_views_contact_sheet.png')
