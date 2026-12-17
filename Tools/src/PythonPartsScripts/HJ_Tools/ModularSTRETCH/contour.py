"""Prüfung einfacher ebener Umringe in der stabilsten Koordinatenprojektion."""
from math import dist
from .plane import Plane, dot, delta

EPS = 0.001

def closest_edge(points, p):
    def distance(i):
        a,b = points[i-1],points[i]
        v = delta(b,a)
        t = max(0,min(1,dot(delta(p,a),v)/dot(v,v)))
        return dist(p,tuple(x+t*y for x,y in zip(a,v)))
    return min(range(len(points)),key=distance)

def validate(plane, points):
    if len(points)<3:
        raise ValueError("Mindestens drei Ecken erforderlich.")
    if any(abs(plane.distance(p))>EPS for p in points):
        raise ValueError("Punkt außerhalb der ursprünglichen Ebene.")
    axis = max(range(3),key=lambda i:abs(plane.normal[i]))
    flat = [p[:axis]+p[axis+1:] for p in points]
    edges = list(zip(flat[-1:]+flat[:-1],flat))
    def side(a,b,c):
        x,y = delta(b,a)
        u,v = delta(c,a)
        return x*v-y*u
    for i,(a,b) in enumerate(edges):
        if dist(a,b)<EPS:
            raise ValueError("Zwei Ecken liegen zu nahe beieinander.")
        c = flat[(i+1)%len(flat)]
        if abs(side(a,b,c))<=EPS*dist(a,b) and dot(delta(a,b),delta(c,b))>0:
            raise ValueError("Überlappende Nachbarkanten.")
        for j in range(i-1):
            if i==len(edges)-1 and j==0:
                continue
            c,d = edges[j]
            if any(max(min(a[k],b[k]),min(c[k],d[k])) >
                   min(max(a[k],b[k]),max(c[k],d[k]))+EPS for k in (0,1)):
                continue
            def separated(x,y,u,v):
                s,t = side(x,y,u),side(x,y,v)
                return s*t>0 and min(abs(s),abs(t))>EPS*dist(x,y)
            if not separated(a,b,c,d) and not separated(c,d,a,b):
                raise ValueError("Die Kontur schneidet oder berührt sich selbst.")
    if dot(Plane(points).normal,plane.normal)<0:
        raise ValueError("Umlaufrichtung würde sich umkehren.")
