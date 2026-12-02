from pathlib import Path
import requests,json,re,concurrent.futures
ROOT=Path(__file__).absolute().parents[1]
products=[
 ('motors','https://speedyfpv.com/products/4x-happymodel-ex1404-3-4s-brushless-motor-1-5mm-shaft-2750kv-3500-4800kv'),
 ('esc','https://speedyfpv.com/products/jhemcu-em-40a-40a-4-in-1-brushless-esc-2-6s-20x20mm'),
 ('gps','https://flywoo.net/products/goku-gm10-nano-v3-gps-w-compass'),
 ('battery','https://www.racedayquads.com/products/rdq-series-850mah-4s-75c-fpv-drone-battery-xt30-or-xt60'),
 ('camera_bec','https://rushfpv.net/products/5v2a-step-down-module'),
 ('props','https://www.getfpv.com/gemfan-hurricane-4024-durable-2-blade-propeller-1-5mm-shaft-set-of-8.html'),
 ('radio','https://www.getfpv.com/flysky-fs-i6-afhds-6ch-transmitter-and-6ch-fs-ia6b-receiver.html'),
 ('charger','https://www.getfpv.com/toolkitrc-m4ac-30w-2-5a-compact-ac-balance-charger-xt60.html'),
 ('flight_bec','https://www.pololu.com/product/2843'),
 ('camera','https://www.seeedstudio.com/XIAO-ESP32S3-Sense-p-5639.html')]
def fetch(item):
 name,url=item;out={'id':name,'url':url,'checked':'2026-10-14','currency':'USD'}
 try:
  if any(k in url for k in ['speedyfpv','flywoo.net','racedayquads','rushfpv']):
   r=requests.get(url+'.js',timeout=35);r.raise_for_status();j=r.json();out['variants']=[{'title':v['title'],'price_usd':v['price']/100,'available':v.get('available'),'sku':v.get('sku')} for v in j['variants']]
  else:
   r=requests.get(url,timeout=35);r.raise_for_status();html=r.text
   (ROOT/'models'/(name+'_price_page.html')).write_text(html,encoding='utf-8')
   matches=re.findall(r'.{0,90}(?:"price"\s*:\s*["\d]|itemprop=["\x27]price|product:price:amount|\$\d+\.\d\d).{0,140}',html)
   out['price_evidence_snippets']=matches[:18]
 except Exception as e:out['error']=str(e)
 return out
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:out=list(pool.map(fetch,products))
(ROOT/'docs/purchase_price_evidence_2026-10-14.json').write_text(json.dumps(out,indent=2)+'\n')
for x in out:print(json.dumps(x))
