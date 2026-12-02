"""Finite task-specific Fusion API worker. Explicit local files, main-thread CAD."""
import adsk.core,adsk.fusion
from pathlib import Path
import json,threading,time,traceback,importlib.util
ROOT=Path('C:/Users/micha/Documents/Codex/Drone_Assembly_Casing_2026-10-14')
EVENT='DroneAssemblyEngineering20261014'
handlers=[];halt=threading.Event();seen=set();app=None

class Worker(adsk.core.CustomEventHandler):
    def notify(self,args):
        request=Path(args.additionalInfo)
        response=ROOT/'verification'/('fusion_response_'+request.stem+'.json')
        try:
            payload=json.loads(request.read_text())
            spec=importlib.util.spec_from_file_location('drone_engineering',ROOT/'tools/fusion_engineering.py')
            module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
            result=module.execute(payload['command'],app,payload.get('arguments',{}))
            response.write_text(json.dumps({'status':'OK','command':payload['command'],'result':result},indent=2)+'\n')
        except Exception:
            response.write_text(json.dumps({'status':'ERROR','traceback':traceback.format_exc()},indent=2)+'\n')

def watcher():
    while not halt.wait(.35):
        for request in sorted((ROOT/'tools/fusion_requests').glob('*.json')):
            if request.name not in seen:
                seen.add(request.name);app.fireCustomEvent(EVENT,str(request))

def run(context):
    global app
    app=adsk.core.Application.get()
    (ROOT/'tools/fusion_requests').mkdir(exist_ok=True)
    event=app.registerCustomEvent(EVENT);handler=Worker();event.add(handler);handlers.append(handler)
    threading.Thread(target=watcher,daemon=True).start()
    (ROOT/'verification/fusion_worker_ready.json').write_text(json.dumps({'version':app.version,'running':True,'cloud_saves':False}))

def stop(context):
    halt.set()
    if app:app.unregisterCustomEvent(EVENT)
    (ROOT/'verification/fusion_worker_stopped.json').write_text('{"running":false}')
