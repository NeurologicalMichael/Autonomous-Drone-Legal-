"""Read-only extraction of the RevB KiCad geometry for the study illustration."""
from pathlib import Path
import json
import math
import xml.etree.ElementTree as ET
import pcbnew

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "local/Drone_Completion_RevB_2026-10-08"
board = pcbnew.LoadBoard(str(PACKAGE / "hardware/revision_B_working/Finished Autonomous Drone PCB.kicad_pcb"))
netlist = ET.parse(PACKAGE / "verification/final_netlist.xml").getroot()
connections = {}
for net in netlist.findall("nets/net"):
    for node in net.findall("node"):
        connections.setdefault(node.attrib["ref"], []).append({"pin": node.attrib["pin"], "net": net.attrib["name"].removeprefix("/")})

def mm(value):
    return round(pcbnew.ToMM(value), 4)

parts = []
for footprint in board.GetFootprints():
    ref = footprint.GetReference()
    position = footprint.GetPosition()
    pads = []
    for pad in footprint.Pads():
        p = pad.GetPosition()
        size = pad.GetSize()
        pads.append({"pin": pad.GetNumber(), "x": mm(p.x), "y": mm(p.y), "w": mm(size.x), "h": mm(size.y), "angle": pad.GetOrientationDegrees(), "drill": mm(pad.GetDrillSize().x), "net": pad.GetNetname().removeprefix("/")})
    parts.append({"ref": ref, "value": footprint.GetValue(), "x": mm(position.x), "y": mm(position.y), "angle": footprint.GetOrientationDegrees(), "pads": pads, "connections": connections.get(ref, [])})

tracks = []
vias = []
for item in board.GetTracks():
    if isinstance(item, pcbnew.PCB_VIA):
        p = item.GetPosition()
        vias.append([mm(p.x), mm(p.y), mm(item.GetWidth(pcbnew.F_Cu)), item.GetNetname().removeprefix("/")])
    elif item.GetLayerName() == "F.Cu":
        a, b = item.GetStart(), item.GetEnd()
        tracks.append([mm(a.x), mm(a.y), mm(b.x), mm(b.y), mm(item.GetWidth()), item.GetNetname().removeprefix("/")])

parts.sort(key=lambda p: (p["ref"].rstrip("0123456789"), int("".join(c for c in p["ref"] if c.isdigit()) or 0)))
result = {"source": "Corrected RevB .kicad_pcb and final_netlist.xml", "units": "mm", "outline": [106, 78, 43, 47], "parts": parts, "top_tracks": tracks, "vias": vias}
(ROOT / "learning/board-map-data.json").write_text(json.dumps(result, separators=(",", ":")), encoding="utf-8")
print(json.dumps({"parts_including_mounts": len(parts), "top_tracks": len(tracks), "vias": len(vias)}))
