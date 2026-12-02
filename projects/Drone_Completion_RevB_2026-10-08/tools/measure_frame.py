"""Independent STEP cylinder/solid measurement and STL integrity checks."""
import hashlib
import json
import math
from pathlib import Path
import numpy as np
import trimesh
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepGProp import BRepGProp
from OCP.GeomAbs import GeomAbs_Cylinder
from OCP.GProp import GProp_GProps
from OCP.STEPControl import STEPControl_Reader
from OCP.TopAbs import TopAbs_FACE, TopAbs_SOLID
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS

ROOT=Path(__file__).absolute().parents[1]


def bbox(shape):
    box=Bnd_Box();BRepBndLib.AddOptimal_s(shape,box,False,False)
    return list(box.Get())


def main():
    path=ROOT/'mechanical/Drone_Modular_175x_Printable_Joints_MASTER.step'
    reader=STEPControl_Reader(); status=reader.ReadFile(str(path))
    assert int(status)==1,status
    reader.TransferRoots(); shape=reader.OneShape()
    solids=[]; cylinders=[]
    it=TopExp_Explorer(shape,TopAbs_SOLID)
    while it.More():
        solid=TopoDS.Solid_s(it.Current())
        props=GProp_GProps();BRepGProp.VolumeProperties_s(solid,props)
        solids.append({'bbox_mm':bbox(solid),'solid_volume_mm3':props.Mass(),'valid':BRepCheck_Analyzer(solid).IsValid()})
        it.Next()
    it=TopExp_Explorer(shape,TopAbs_FACE)
    while it.More():
        face=TopoDS.Face_s(it.Current());surface=BRepAdaptor_Surface(face)
        if surface.GetType()==GeomAbs_Cylinder:
            cyl=surface.Cylinder();axis=cyl.Axis();p=axis.Location();d=axis.Direction()
            cylinders.append({'radius_mm':cyl.Radius(),'axis_point_mm':[p.X(),p.Y(),p.Z()],'axis_direction':[d.X(),d.Y(),d.Z()],'face_bbox_mm':bbox(face)})
        it.Next()
    vertical_holes={}
    for c in cylinders:
        if abs(c['radius_mm']-1.1)<1e-4 and abs(abs(c['axis_direction'][2])-1)<1e-5:
            point=tuple(round(v,5) for v in c['axis_point_mm'][:2])
            vertical_holes[point]=c
    mount=[list(p) for p in vertical_holes if abs(p[0])<30 and abs(p[1])<30]
    motor_centers=[(sx*164.92417393512855,sy*170.74502713283897) for sx,sy in [(1,1),(-1,1),(-1,-1),(1,-1)]]
    motors=[]
    for center in motor_centers:
        points=[list(p) for p in vertical_holes if math.dist(p,center)<10]
        spans=sorted(math.dist(a,b) for i,a in enumerate(points) for b in points[i+1:])
        motors.append({'center_xy_mm':center,'hole_centers_xy_mm':points,'pairwise_spacing_mm':spans})
    stls=[]
    for stl in sorted((ROOT/'mechanical').glob('*.stl')):
        mesh=trimesh.load_mesh(stl,process=True)
        stls.append({'file':stl.name,'sha256':hashlib.sha256(stl.read_bytes()).hexdigest(),'bounds_mm':mesh.bounds.tolist(),
                     'size_mm':mesh.extents.tolist(),'watertight':bool(mesh.is_watertight),'volume_mm3':float(mesh.volume),
                     'solid_PLA_mass_g_at_1p24':float(mesh.volume*.00124),'printed_mass_g':'UNKNOWN / NEEDS WEIGHING OR NEW SLICE'})
    report={'step_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'assembly_bbox_mm':bbox(shape),'solids':solids,
            'pcb_mount_holes_xy_mm':sorted(mount),'pcb_mount_hole_diameter_mm':2.2,'motor_mounts':motors,
            'stls':stls,'cylindrical_faces':cylinders,'physical_fit_and_strength':'MUST TEST'}
    (ROOT/'verification/frame_measurements.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:report[k] for k in ['assembly_bbox_mm','solids','pcb_mount_holes_xy_mm','motor_mounts','stls']},indent=2))


if __name__=='__main__':main()
