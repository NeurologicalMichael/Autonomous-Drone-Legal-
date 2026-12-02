from pathlib import Path
import base64,json,subprocess,sys
from PIL import Image,ImageDraw
root=Path(__file__).resolve().parents[1]
raw=json.loads((root/'build'/('kicad-native-pdf-repaired.json' if '--repaired' in sys.argv else 'kicad-native-pdf-response.json')).read_text())
data=raw['structuredContent']['b64_string']
out=root/('kicad-google-renders-final' if '--repaired' in sys.argv else 'kicad-google-renders')
out.mkdir(exist_ok=True)
pdf=out/'presentation.pdf'
pdf.write_bytes(base64.b64decode(data))
pop=Path('C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1201-1055-0_26.1201.1055.0_x64__3k8sg7r9htsxt/dependencies/native/poppler/Library/bin/pdftoppm.exe')
subprocess.run([str(pop),'-png','-scale-to-x','1280','-scale-to-y','720',str(pdf),str(out/'slide')],check=True)
slides=sorted(out.glob('slide-*.png'))
assert len(slides)==35,len(slides)
for batch in range(5):
    sheet=Image.new('RGB',(1280,4*390),'#e5e9eb')
    d=ImageDraw.Draw(sheet)
    for j,f in enumerate(slides[batch*7:(batch+1)*7]):
        im=Image.open(f)
        im.thumbnail((640,360))
        x=(j%2)*640;y=(j//2)*390
        d.text((x+12,y+5),str(batch*7+j+1),fill='#142f38')
        sheet.paste(im,(x,y+25))
    sheet.save(out/f'contact-{batch+1}.png')
(out/'render-manifest.json').write_text(json.dumps({'slideCount':len(slides),'pdfBytes':pdf.stat().st_size,'slides':[str(f) for f in slides]},indent=2))
print(json.dumps({'slideCount':len(slides),'pdfBytes':pdf.stat().st_size,'output':str(out)}))
