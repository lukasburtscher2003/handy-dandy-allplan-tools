"""Einzelflächen bearbeiten und neue Körper erzeugen, niemals das Original löschen."""
from math import dist
import NemAll_Python_BaseElements as Base
import NemAll_Python_BasisElements as Basis
import NemAll_Python_Geometry as Geo
from . import solid, topology
import NemAll_Python_AllplanSettings as Settings
from .plane import Plane
from .contour import validate, EPS

def coords(p):
    return p.X,p.Y,p.Z

def verify(geometry,expected):
    if isinstance(geometry,Geo.Polygon3D):
        pts = [coords(geometry[i]) for i in range(geometry.Count())]
        if len(pts)>1 and dist(pts[0],pts[-1])<EPS:
            pts.pop()
    elif isinstance(geometry,Geo.Polyhedron3D) and geometry.GetFacesCount()==1:
        pts = [coords(geometry.GetVertex(i)[1]) for i in range(geometry.GetVerticesCount())]
        if geometry.GetEdgesCount()!=len(expected):
            raise ValueError("Nur ein einfacher Umring ohne Öffnungen ist zulässig.")
    else:
        raise ValueError("Nicht unterstützte Geometrie. Eine ebene 3D-Fläche wählen.")
    if len(pts)!=len(expected) or any(not any(dist(p,q)<EPS for q in pts) for p in expected):
        raise ValueError("Geometrie stimmt nicht mit der Kontur überein. Bitte neu auswählen.")

def _element(adapter):
    model = Base.GetElement(adapter)
    if not isinstance(model,Basis.ModelElement3D):
        raise ValueError("Kein natives ModelElement3D.")
    return model


def is_surface(geometry):
    return isinstance(geometry,Geo.Polygon3D) or (
        isinstance(geometry,Geo.Polyhedron3D) and geometry.GetFacesCount()==1
        and geometry.GetType()!=Geo.PolyhedronType.tVolume)


def save_surface(doc, adapter, plane, points):
    validate(Plane(points),points)
    model = _element(adapter)
    old = model.GeometryObject
    if not is_surface(old):
        raise ValueError("Nur eigenständige 3D-Flächen können geändert werden.")
    verify(old,plane.vertices)
    if isinstance(old,Geo.Polygon3D):
        result = Geo.Polygon3D()
        for p in points+[points[0]]:
            result += Geo.Point3D(*p)
    else:
        result = Geo.Polyhedron3D()
        result.SetType(old.GetType())
        builder = Geo.Polyhedron3DBuilder(result)
        for p in points:
            builder.AppendVertex(Geo.Point3D(*p))
        n = len(points)
        for i in range(n):
            result.AppendEdge(Geo.GeometryEdge(i,(i+1)%n))
        face = result.CreateFace(n)
        for i in range(n):
            face.AppendEdge(i,True)
        builder.Complete()
        if not result.IsValid():
            raise ValueError("Allplan meldet eine ungültige Fläche.")
    verify(result,points)
    model.GeometryObject = result
    Base.ModifyElements(doc,[model])


def body_element(mesh):
    topology.inspect(mesh)
    geometry = solid.build(Geo,mesh)
    if geometry.GetType()!=Geo.PolyhedronType.tVolume:
        raise ValueError("Allplan hat keinen Volumenkörper erzeugt.")
    model = Basis.ModelElement3D(Settings.AllplanGlobalSettings.GetCurrentCommonProperties(),geometry)
    return model


def create_outputs(doc,elements):
    made = Base.CreateElements(doc,Geo.Matrix3D(),elements,[],None)
    if made is None or len(made)==0:
        raise ValueError("Keine Elementbestätigung. Teilbild und Schreibrechte prüfen.")
    return made


def remove_output(doc,adapters):
    Base.DeleteElements(doc,adapters)
