"""Einfache geschlossene, orientierte Hüllen ohne Innenringe."""
from math import dist, hypot, isfinite
from .plane import Plane, delta, dot
from .edges import cross
from .contour import validate, EPS


def triangulate(vertices, ring):
    """Ohren in der stabilsten Projektion abschneiden. Bei Verwindung diagonal teilen."""
    if len(ring)<3 or len(set(ring))!=len(ring):
        raise ValueError("Eine Seitenfläche ist zusammengefallen.")
    pts = [vertices[j] for j in ring]
    origin = pts[0]
    normals = [cross(delta(a,origin),delta(b,origin)) for a,b in zip(pts,pts[1:])]
    normal = tuple(map(sum,zip(*normals)))
    axis = max(range(3),key=lambda i:abs(normal[i]))
    if abs(normal[axis])<EPS**2:
        raise ValueError("Flächeninhalt ist null oder der Umring ist verdreht.")
    sign = 1 if normal[axis]>0 else -1
    def side(a,b,c):
        return sign*cross(delta(vertices[b],vertices[a]),delta(vertices[c],vertices[a]))[axis]
    work = list(ring)
    tris = []
    while len(work)>3:
        for i,b in enumerate(work):
            a,c = work[i-1],work[(i+1)%len(work)]
            if side(a,b,c)<=EPS**2:
                continue
            if any(min(side(a,b,j),side(b,c,j),side(c,a,j))>=-EPS**2
                   for j in work if j not in (a,b,c)):
                continue
            tris.append([a,b,c])
            work.pop(i)
            break
        else:
            raise ValueError("Seitenfläche lässt sich nicht überschneidungsfrei teilen.")
    if side(*work)<=EPS**2:
        raise ValueError("Zu schmale oder gekreuzte Seitenfläche.")
    return tris+[work]


def collide(v,left,right):
    """Trennachsen für Dreiecke, einschließlich koplanarer Paare."""
    common = set(left)&set(right)
    if len(common)==3:
        return True
    origin = v[left[0]]
    a,b = [[delta(v[i],origin) for i in tri] for tri in (left,right)]
    if not common and any(max(p[k] for p in a)<min(p[k] for p in b)-EPS or
                          max(p[k] for p in b)<min(p[k] for p in a)-EPS for k in range(3)):
        return False
    ea,eb = [[delta(t[i],t[i-1]) for i in range(3)] for t in (a,b)]
    na,nb = cross(ea[0],ea[1]),cross(eb[0],eb[1])
    axes = [na,nb]+[cross(x,y) for x in ea for y in eb]
    axes += [cross(n,e) for n in (na,nb) for e in ea+eb]
    for axis in axes:
        size = hypot(*axis)
        if size<1e-12:
            continue
        pa,pb = [[dot(p,axis)/size for p in t] for t in (a,b)]
        if not common:
            if max(pa)<min(pb)-EPS or max(pb)<min(pa)-EPS:
                return False
        else:
            # Gemeinsame Ecke/Kante darf Kontakt haben. Eine Stützebene,
            # die genau diese Punkte auf einer Seite isoliert, genügt.
            for x,y,ix,iy in ((pa,pb,left,right),(pb,pa,right,left)):
                if max(x)>min(y)+1e-8:
                    continue
                if (all(i in common or u<min(y)-1e-8 for i,u in zip(ix,x)) or
                    all(j in common or u>max(x)+1e-8 for j,u in zip(iy,y))):
                    return False
    return True


def inspect(mesh):
    from .solid import check
    vertices,faces = mesh
    if not vertices or not faces:
        raise ValueError("Leere Körpergeometrie.")
    check(faces)
    if any(not all(isfinite(x) for x in p) for p in vertices):
        raise ValueError("Ungültige Koordinaten.")
    if any(dist(p,q)<EPS for i,p in enumerate(vertices) for q in vertices[:i]):
        raise ValueError("Zwei Körperecken fallen zusammen. Verschiebung verkleinern.")
    tris = []
    for k,face in enumerate(faces):
        pts = [vertices[i] for i in face]
        try:
            validate(Plane(pts),pts)
            tris.extend(triangulate(vertices,face))
        except ValueError as exc:
            raise ValueError(f"Fläche {k+1}: {exc}") from exc
    for i,tri in enumerate(tris):
        for other in tris[:i]:
            if collide(vertices,tri,other):
                raise ValueError("Körperflächen schneiden oder überdecken sich. Abstand oder Neigung reduzieren.")
    rel = [delta(p,vertices[0]) for p in vertices]
    volume = sum(dot(rel[a],cross(rel[b],rel[c])) for a,b,c in tris)/6
    if abs(volume)<EPS**3:
        raise ValueError("Der Körper besitzt kein messbares Volumen.")
    return volume


def prism(points,thickness,vertical,reverse):
    plane = Plane(points)
    validate(plane,points)
    if not isfinite(thickness) or thickness<EPS:
        raise ValueError("Eine positive Dicke eingeben.")
    if vertical and abs(plane.normal[2])<1e-8:
        raise ValueError("Vertikale Fläche: Dicke senkrecht zur Fläche wählen.")
    direction = (0.,0.,-1.) if vertical else plane.normal
    if not vertical and direction[2]>0:
        direction = tuple(-x for x in direction)
    step = tuple(x*thickness*(-1 if reverse else 1) for x in direction)
    n = len(points)
    others = [tuple(x+y for x,y in zip(p,step)) for p in points]
    faces = [list(range(n)),list(reversed(range(n,2*n)))]
    for i in range(n):
        j = (i+1)%n
        faces.append([j,i,i+n,j+n])
    if dot(plane.normal,step)<0:
        faces = [r[::-1] for r in faces]
    return points+others,faces
