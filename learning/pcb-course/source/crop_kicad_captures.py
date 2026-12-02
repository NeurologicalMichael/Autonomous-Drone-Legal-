from pathlib import Path
from PIL import Image
import json
root=Path(__file__).resolve().parents[1]
src=root/'kicad-captures'
dest=src/'slide-crops'
dest.mkdir(exist_ok=True)
views={
 'full':('02-pcb-routing',(55,206,1002,1240)),
 'power':('03-power-closeup',(175,485,730,900)),
 'mcu':('04-mcu-closeup',(70,350,1020,1100)),
 'clock':('05-crystal-closeup',(200,410,850,1010)),
 'imu':('06-imu-closeup',(260,500,865,980)),
 'baro':('08-baro-closeup',(285,530,785,855)),
 'usb':('07-usb-and-baro',(80,500,725,1015)),
 'schematic-power':('10-schematic-power',(460,250,1170,750)),
}
manifest={}
for name,(source,bounds) in views.items():
    im=Image.open(src/(source+'.jpg')).crop(bounds)
    im.save(dest/(name+'.png'))
    manifest[name]={'source':source+'.jpg','crop':bounds,'width':im.width,'height':im.height,'file':str(dest/(name+'.png'))}
(dest/'manifest.json').write_text(json.dumps(manifest,indent=2))
print(json.dumps(manifest,indent=2))
