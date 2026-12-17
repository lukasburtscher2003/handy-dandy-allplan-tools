"""Ebenengeometrie in Modellkoordinaten (mm), ohne Allplan-Abhängigkeit."""
from math import dist, hypot

def delta(a, b):
    return tuple(x-y for x, y in zip(a, b))

def dot(a, b):
    return sum(x*y for x, y in zip(a, b))

class Plane:
    def __init__(self, points):
        self.vertices = list(points)
        if len(points)>1 and dist(points[0], points[-1]) < 1e-5:
            self.vertices.pop()
        if len(self.vertices)<3:
            raise ValueError("Zu wenige Punkte")
        self.origin = self.vertices[0]
        # Flächenvektor aus dem gesamten Umring, auch bei kollinearen Startpunkten.
        u = v = w = 0.
        for a,b in zip(self.vertices, self.vertices[1:]+self.vertices[:1]):
            x,y,z = delta(a,self.origin)
            X,Y,Z = delta(b,self.origin)
            u += y*Z-z*Y
            v += z*X-x*Z
            w += x*Y-y*X
        length = hypot(u,v,w)
        if length < 1e-6:
            raise ValueError("Keine eindeutige Ebene")
        self.normal = (u/length,v/length,w/length)
        if any(abs(self.distance(p)) > 0.001 for p in self.vertices):
            raise ValueError("Fläche ist nicht eben")

    def distance(self,p):
        return dot(delta(p,self.origin),self.normal)

    def project(self,p,vertical=True):
        d = self.distance(p)
        if vertical and abs(self.normal[2]) > 1e-6:
            return (p[0],p[1],p[2]-d/self.normal[2])
        return tuple(x-d*n for x,n in zip(p,self.normal))
