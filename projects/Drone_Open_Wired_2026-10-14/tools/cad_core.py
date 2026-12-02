"""Millimeter OpenCascade geometry helpers; rigid transforms only."""
import math
import numpy as np,trimesh
from OCP.gp import gp_Pnt,gp_Vec,gp_Trsf,gp_Ax1,gp_Dir,gp_Ax2
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox,BRepPrimAPI_MakeCylinder,BRepPrimAPI_MakePrism
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform,BRepBuilderAPI_MakePolygon,BRepBuilderAPI_MakeFace
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut,BRepAlgoAPI_Fuse,BRepAlgoAPI_Common
from OCP.BRep import BRep_Builder,BRep_Tool
from OCP.TopoDS import TopoDS_Compound,TopoDS
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_SOLID,TopAbs_FACE,TopAbs_REVERSED
from OCP.TopLoc import TopLoc_Location
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.STEPControl import STEPControl_Writer,STEPControl_AsIs
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
from inspect_baseline import readstep,properties

def move(shape,x=0,y=0,z=0):
 t=gp_Trsf();t.SetTranslation(gp_Vec(x,y,z));return BRepBuilderAPI_Transform(shape,t,True).Shape()
def rotate(shape,angle,axis=(0,0,1),origin=(0,0,0)):
 t=gp_Trsf();t.SetRotation(gp_Ax1(gp_Pnt(*origin),gp_Dir(*axis)),math.radians(angle));return BRepBuilderAPI_Transform(shape,t,True).Shape()
def box(x,y,z,w,d,h):return BRepPrimAPI_MakeBox(gp_Pnt(x,y,z),w,d,h).Shape()
def cylinder(x,y,z,r,h,axis=(0,0,1)):
 return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x,y,z),gp_Dir(*axis)),r,h).Shape()
def prism(points,vector):
 p=BRepBuilderAPI_MakePolygon()
 for xyz in points:p.Add(gp_Pnt(*xyz))
 p.Close();return BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(p.Wire()).Face(),gp_Vec(*vector)).Shape()
def compound(shapes):
 c=TopoDS_Compound();b=BRep_Builder();b.MakeCompound(c)
 for s in shapes:b.Add(c,s)
 return c
def solids(s):
 e=TopExp_Explorer(s,TopAbs_SOLID);out=[]
 while e.More():out.append(e.Current());e.Next()
 return out
def cut(a,b):return BRepAlgoAPI_Cut(a,b).Shape()
def fuse(a,b):return BRepAlgoAPI_Fuse(a,b).Shape()
def overlap(a,b):
 p=GProp_GProps();BRepGProp.VolumeProperties_s(BRepAlgoAPI_Common(a,b).Shape(),p);return abs(p.Mass())
def step(shape,path):
 w=STEPControl_Writer();w.Transfer(shape,STEPControl_AsIs);assert w.Write(str(path)).name=='IFSelect_RetDone'
def mesh(shape,tolerance=.08):
 BRepMesh_IncrementalMesh(shape,tolerance,False,.12,True).Perform()
 e=TopExp_Explorer(shape,TopAbs_FACE);verts=[];faces=[]
 while e.More():
  face=TopoDS.Face_s(e.Current());loc=TopLoc_Location();tri=BRep_Tool.Triangulation_s(face,loc)
  if tri:
   offset=len(verts);transform=loc.Transformation()
   for i in range(1,tri.NbNodes()+1):
    p=tri.Node(i).Transformed(transform);verts.append((p.X(),p.Y(),p.Z()))
   reverse=face.Orientation()==TopAbs_REVERSED
   for i in range(1,tri.NbTriangles()+1):
    a,b,c=tri.Triangle(i).Get();faces.append((offset+a-1,offset+(c if reverse else b)-1,offset+(b if reverse else c)-1))
  e.Next()
 return trimesh.Trimesh(vertices=np.array(verts),faces=np.array(faces),process=True)
