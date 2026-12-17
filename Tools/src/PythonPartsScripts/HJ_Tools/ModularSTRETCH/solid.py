"""Lesen und Rekonstruieren nativer Allplan-Polyeder."""
from math import dist
from .plane import Plane, dot
from .contour import EPS,validate


def check(faces):
    if not faces or any(len(r)<3 for r in faces):
        raise ValueError("Leere oder entartete Körperseite.")
    edges = set()
    for ring in faces:
        for i,b in enumerate(ring):
            a = ring[i-1]
            if a==b or (a,b) in edges:
                raise ValueError("Doppelte oder entartete Körperkante.")
            edges.add((a,b))
    if any((b,a) not in edges for a,b in edges):
        raise ValueError("Offener Körper oder fehlerhafte Orientierung.")
    connected = {faces[0][0]}
    for _ in range(len(faces)+1):
        previous = len(connected)
        for ring in faces:
            if connected.intersection(ring):
                connected.update(ring)
        if previous==len(connected):
            break
    if len(connected)!=len({a for a,b in edges}):
        raise ValueError("Getrennte Körperteile werden nicht unterstützt.")
    if len({a for a,b in edges})-len(edges)//2+len(faces)!=2:
        raise ValueError("Nur einfache geschlossene Körper werden unterstützt.")


def read(poly):
    def point(p):
        return p.X,p.Y,p.Z
    vertices = [point(poly.GetVertex(i)[1]) for i in range(poly.GetVerticesCount())]
    _,edges = poly.GetEdges()
    faces = []
    for j in range(poly.GetFacesCount()):
        face = poly.GetFace(j)
        pairs = []
        for k in range(face.GetEdgesCount()):
            oriented = face[k]
            edge = edges[oriented.GetEdgeHandle()]
            a,b = edge.StartIndex,edge.EndIndex
            if min(a,b)<0 or max(a,b)>=len(vertices):
                raise ValueError("Ungültiger Eckpunktindex im Körper.")
            pairs.append((a,b) if oriented.HasPositiveOrientation() else (b,a))
        if any(pairs[k-1][1]!=a for k,(a,b) in enumerate(pairs)):
            raise ValueError("Getrennte Umringe werden nicht unterstützt.")
        faces.append([a for a,b in pairs])
    check(faces)
    if len({i for r in faces for i in r})!=len(vertices):
        raise ValueError("Unverbundene Körperpunkte.")
    return vertices,faces


def match(vertices,original):
    ids = []
    for p in original:
        candidates = [i for i,q in enumerate(vertices) if dist(p,q)<EPS]
        if len(candidates)!=1:
            raise ValueError("Aktive Fläche nicht mehr eindeutig.")
        ids.append(candidates[0])
    return ids


def build(geo,mesh):
    vertices,faces = mesh
    result = geo.Polyhedron3D()
    result.SetType(geo.PolyhedronType.tVolume)
    builder = geo.Polyhedron3DBuilder(result)
    for p in vertices:
        builder.AppendVertex(geo.Point3D(*p))
    edges = {}
    for ring in faces:
        for i,b in enumerate(ring):
            a = ring[i-1]
            if (b,a) not in edges:
                edges[a,b]=len(edges)
                result.AppendEdge(geo.GeometryEdge(a,b))
    for ring in faces:
        face = result.CreateFace(len(ring))
        for i,b in enumerate(ring):
            a = ring[i-1]
            direct = (a,b) in edges
            face.AppendEdge(edges[(a,b) if direct else (b,a)],direct)
    builder.Complete()
    if not result.IsValid() or result.GetFacesCount()!=len(faces):
        raise ValueError("Allplan konnte den Körper nicht bestätigen.")
    actual,loops = read(result)
    mapping = match(actual,vertices)
    if {frozenset(mapping[i] for i in r) for r in faces}!={frozenset(r) for r in loops}:
        raise ValueError("Körperprüfung nach Aufbau fehlgeschlagen.")
    from .topology import inspect
    volume = inspect((actual,loops))
    target = inspect(mesh)
    if abs(abs(volume)-abs(target))>max(0.001,abs(target)*1e-7):
        raise ValueError("Volumenprüfung nach dem Aufbau fehlgeschlagen.")
    return result
