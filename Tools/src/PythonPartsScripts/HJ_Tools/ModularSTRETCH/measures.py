"""Längen in mm, Verhältnisse als Höhe zu horizontaler Strecke."""
from math import hypot, degrees, atan2, isfinite, dist
from fractions import Fraction
from .edges import midpoint, shift, unit, cross
from .plane import delta, dot
from .contour import EPS


def offset(points, i, distance, normal):
    if not isfinite(distance):
        raise ValueError("Ungültige Eingabe.")
    a,b = points[i-1],points[i]
    outward = cross(unit(delta(b,a)),normal)
    target = tuple(x+distance*v for x,v in zip(midpoint(a,b),outward))
    return shift(points,i,target,normal)


def to_line(points, i, start, end, normal):
    across = cross(normal,unit(delta(end,start)))
    def cut(fixed,old):
        direction = unit(delta(old,fixed))
        den = dot(direction,across)
        if abs(den)<1e-8:
            raise ValueError("Bezug parallel zu einer Nachbarkante.")
        t = dot(delta(start,fixed),across)/den
        if t < EPS:
            raise ValueError("Bezug liegt hinter einem Nachbareckpunkt.")
        return tuple(x+t*v for x,v in zip(fixed,direction))
    a,b = points[i-1],points[i]
    result = points.copy()
    result[i-1] = cut(points[i-2],a)
    result[i] = cut(points[(i+1)%len(points)],b)
    if dot(delta(result[i],result[i-1]),unit(delta(b,a))) < EPS:
        raise ValueError("Kante würde umkehren.")
    return result


def fmt(value, digits=2):
    return f"{value:.{digits}f}".replace(".",",")


def compact(value,digits):
    text = fmt(value,digits)
    return text.rstrip("0").rstrip(",") if digits else text


def slope(normal, flags, digits=2):
    h = hypot(*normal[:2])
    run = abs(normal[2])
    angle = degrees(atan2(h,run))
    if run < 1e-10:
        values = ("∞ %","90,00°","∞ ‰","1:0","1:0")
    else:
        s = h/run
        ratio = Fraction(s).limit_denominator(10000)
        xy = f"{ratio.numerator}:{ratio.denominator}"
        if abs(float(ratio)-s)>1e-10:
            xy = "≈ "+xy if ratio else f"{s:.5g}:1".replace(".",",")
        values = (fmt(s*100,digits)+" %",fmt(angle,digits)+"°",fmt(s*1000,digits)+" ‰",
                  "1:"+(compact(1/s,digits) if 1/s >= 0.5*10**-digits else f"{1/s:.3g}".replace(".",",")) if s>1e-10 else "0:1",xy)
    return "  |  ".join(dict.fromkeys(v for v,f in zip(values,flags) if f))


def interior(points,normal):
    # Breiten am mittleren Querschnitt prüfen, auch für konkave Flächen.
    skip = max(range(3),key=lambda j:abs(normal[j]))
    x,y = [j for j in range(3) if j!=skip]
    low,high = min(p[y] for p in points),max(p[y] for p in points)
    candidates = []
    for fraction in (0.5,0.25,0.75):
        level = low+(high-low)*fraction
        hits = []
        for i,b in enumerate(points):
            a = points[i-1]
            if (a[y]>level)==(b[y]>level):
                continue
            t = (level-a[y])/(b[y]-a[y])
            hits.append(tuple(u+t*(v-u) for u,v in zip(a,b)))
        hits.sort(key=lambda p:p[x])
        for a,b in zip(hits[::2],hits[1::2]):
            if dist(a,b)>EPS:
                candidates.append((dist(a,b),midpoint(a,b)))
        if candidates:
            return max(candidates)[1]
    return None


def measured_slope(start,end):
    dx,dy,dz = delta(end,start)
    run = hypot(dx,dy)
    if run < EPS:
        raise ValueError("Keine horizontale Strecke. Anderen Endpunkt wählen.")
    percent = 100.0 * dz / run
    if not isfinite(percent) or abs(percent)>10000:
        raise ValueError("Neigung außerhalb des Eingabebereichs. Anderen Endpunkt wählen.")
    return percent


def height_edit(points, normal, z, action, i=0, edge=False):
    if not isfinite(z):
        raise ValueError("Ungültige Zielhöhe.")
    if action == "flat":
        if abs(normal[2]) < 1e-8:
            raise ValueError("Senkrechte Fläche hat keine Grundrissfläche.")
        return [(x,y,z) for x,y,_ in points]
    anchor = midpoint(points[i-1],points[i]) if edge else points[i]
    dz = z-anchor[2]
    if action == "move":
        return [(x,y,h+dz) for x,y,h in points]
    nx,ny,nz = normal
    h = hypot(nx,ny)
    if h < 1e-8:
        raise ValueError("Auf einer horizontalen Fläche ist keine andere Zielhöhe erreichbar.")
    # Kürzester Weg in der Fläche zur Höhenlinie.
    x,y,_ = anchor
    a = (x-dz*nz*nx/h**2,y-dz*nz*ny/h**2,z)
    if edge:
        return to_line(points,i,a,(a[0]-ny/h,a[1]+nx/h,z),normal)
    result = points.copy()
    result[i] = a
    return result


def metrics(points):
    origin = points[0]
    vectors = [cross(delta(points[i-1],origin),delta(p,origin)) for i,p in enumerate(points)]
    area = tuple(sum(axis)/2e6 for axis in zip(*vectors))
    perimeter = sum(dist(points[i-1],p) for i,p in enumerate(points))/1000
    z = [p[2] for p in points]
    return hypot(*area),abs(area[2]),perimeter,(max(z)-min(z))/1000
