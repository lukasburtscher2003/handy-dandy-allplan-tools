"""Gerade Einzelkanten im Ansichtsraum, Ebenenschnitt und Querneigung."""
from math import dist, hypot, isfinite
import NemAll_Python_Geometry as Geo
import NemAll_Python_BaseElements as Base
from .plane import Plane, delta, dot
from .edges import unit, cross
from .contour import EPS


def xyz(p):
    return p.X,p.Y,getattr(p,"Z",0.0)


def segments(g):
    if isinstance(g,(Geo.Line2D,Geo.Line3D)):
        yield xyz(g.StartPoint),xyz(g.EndPoint),isinstance(g,Geo.Line2D)
    elif isinstance(g,Geo.Polyhedron3D):
        for line in g.GetEdgesLines()[1]:
            yield xyz(line.StartPoint),xyz(line.EndPoint),False
    elif isinstance(g,(Geo.Polygon2D,Geo.Polygon3D,Geo.Polyline2D,Geo.Polyline3D)):
        pts = [xyz(g[k]) for k in range(g.Count())]
        if isinstance(g,(Geo.Polygon2D,Geo.Polygon3D)) and pts and pts[0]!=pts[-1]:
            pts.append(pts[0])
        for a,b in zip(pts,pts[1:]):
            yield a,b,isinstance(g,(Geo.Polygon2D,Geo.Polyline2D))


def screen_distance(p,a,b):
    v = delta(b,a)
    if dot(v,v)<1e-18:
        return float("inf")
    t = min(1.,max(0.,dot(delta(p,a),v)/dot(v,v)))
    return dist(p,tuple(x+t*y for x,y in zip(a,v)))


def edge(ci,element,cursor):
    view = ci.GetViewWorldProjection()
    def pixel(p):
        q = view.ViewToPixel(p,True)
        return q.X,q.Y
    mouse = pixel(cursor)
    def screen(pt):
        p = view.WorldToView(Geo.Point3D(*pt))
        return pixel(p)
    best = float("inf")
    chosen = None
    for g in (ci.GetSelectedGeometryElement(),element.GetGeometry()):
        for a,b,is2d in segments(g):
            score = screen_distance(mouse,screen(a),screen(b))
            if score < best:
                chosen = a,b,is2d
                best = score
    if chosen is None:
        raise ValueError("Keine gerade Kante erkannt. Ansicht oder Auswahl ändern.")
    if best > 10:
        raise ValueError("Näher an die Bezugskante klicken (max. 10 Pixel).")
    return chosen


def intersection(active,other):
    # Projektion der zweiten Normalen in die erste Ebene.
    n,m = active.normal,other.normal
    v = tuple(y-x*dot(n,m) for x,y in zip(n,m))
    if dot(v,v)<1e-14:
        raise ValueError("Parallele oder identische Ebenen haben keine eindeutige Schnittgerade.")
    t = -other.distance(active.origin)/dot(v,v)
    start = tuple(x+t*y for x,y in zip(active.origin,v))
    direction = cross(n,m)
    return start,tuple(x+1000*y/hypot(*direction) for x,y in zip(start,direction))


def face(ci,element,cursor):
    obj = element.GetGeometry()
    if not isinstance(obj,Geo.Polygon3D):
        ok,obj,_ = Base.FaceSelectService.SelectPolyhedronFace(
            element,cursor,True,ci.GetViewWorldProjection(),ci.GetInputViewDocument(),False)
        if not ok:
            raise ValueError("Ebene 3D-Fläche oder Körperseite wählen.")
    return Plane([xyz(obj[k]) for k in range(obj.Count())])


def tilt(points,i,percent):
    if not isfinite(percent):
        raise ValueError("Ungültige Querneigung.")
    a,b = points[i-1],points[i]
    dx,dy,dz = delta(b,a)
    run = hypot(dx,dy)
    if run<EPS or abs(Plane(points).normal[2])<1e-8:
        raise ValueError("Die Fläche braucht eine Grundrissprojektion.")
    sign = 1 if Plane(points).normal[2]>0 else -1
    result = []
    for j,p in enumerate(points):
        u,v = p[0]-a[0],p[1]-a[1]
        along = (dx*u+dy*v)/(run*run)
        inward = sign*(dx*v-dy*u)/run
        z = a[2]+along*dz+inward*percent/100
        result.append(p if j in (i,(i-1)%len(points)) else (p[0],p[1],z))
    return result
