"""Kante i verläuft von Punkt i-1 zu Punkt i, auch am Ringschluss."""
from math import dist, hypot
from .plane import delta, dot
from .contour import EPS


def midpoint(a, b):
    return tuple((x+y)/2 for x, y in zip(a, b))


def cross(a, b):
    x, y, z = a
    u, v, w = b
    return y*w-z*v, z*u-x*w, x*v-y*u


def unit(v):
    length = hypot(*v)
    if length < EPS:
        raise ValueError("Kante zu kurz.")
    return tuple(x/length for x in v)


def shift(points, i, target, normal):
    a, b = points[i-1], points[i]
    direction = unit(delta(b, a))
    across = cross(normal, direction)
    offset = dot(across, delta(target, a))
    if abs(offset) < EPS:
        return points.copy()

    def intersect(end, fixed):
        ray = unit(delta(end, fixed))
        denominator = dot(across, ray)
        if abs(denominator) < 1e-8:
            raise ValueError("Nachbarkante ist parallel. Geraden Zwischenpunkt zuerst entfernen.")
        travel = offset / denominator
        if dist(fixed, end) + travel < EPS:
            raise ValueError("Die Nachbarkante würde verschwinden oder sich umkehren.")
        return tuple(x + travel*v for x, v in zip(end, ray))

    result = points.copy()
    result[i-1] = intersect(a, points[i-2])
    result[i] = intersect(b, points[(i+1) % len(points)])
    if dot(direction, delta(result[i], result[i-1])) < EPS:
        raise ValueError("Die verschobene Kante würde sich umkehren.")
    return result
