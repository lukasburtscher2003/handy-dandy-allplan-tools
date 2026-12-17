"""Grundrissbeschriftung in Papiermillimetern, ohne Text3DUtil."""
from math import hypot, degrees, atan2, dist
import NemAll_Python_BaseElements as Base
import NemAll_Python_BasisElements as Basis
import NemAll_Python_Geometry as Geo
from .measures import slope, interior, fmt
from .edges import midpoint


def readable(x,y):
    angle = degrees(atan2(y,x))
    if angle > 90:
        return angle-180
    if angle <= -90:
        return angle+180
    return angle


def text_element(build, common, label, xy, angle, height):
    props = Basis.TextProperties()
    props.Height = height
    props.Width = height * build.FontWidth.value / 100
    props.Font = build.LabelFont.value
    props.FontStyles = build.LabelStyle.value
    props.Alignment = Basis.TextAlignment.eMiddleMiddle
    props.TextAngle = Geo.Angle.FromDeg(angle)
    return Basis.TextElement(common,props,label,Geo.Point2D(*xy))


def precision(build,key,default=3):
    return int(getattr(build,key).value) if hasattr(build,key) else default


def slope_elements(build,points,normal,scale,arrow=None):
    flags = [getattr(build,k).value for k in
             ("ShowPercent","ShowDegrees","ShowPermille","ShowOne","ShowRatio")]
    if not any(flags) or abs(normal[2]) < 1e-10:
        return []
    anchor = arrow or interior(points,(0,0,1))
    if anchor is None:
        return []
    labels = slope(normal,flags,precision(build,"SlopeDigits",2)).replace(" %","%").replace(" ‰","‰").split("  |  ")
    nx,ny,nz = normal
    length = hypot(nx,ny)
    # z = const - (nx*x + ny*y)/nz. Der Pfeil folgt dem negativen Gradienten.
    sign = 1 if nz>0 else -1
    dx,dy = (sign*nx/length,sign*ny/length) if length>1e-10 else (1.,0.)
    angle = readable(dx,dy)
    side = -1 if dx<0 or (dx==0 and dy<0) else 1

    def point(u,v):
        return (anchor[0]+scale*(u*dx-v*dy*side),
                anchor[1]+scale*(u*dy+v*dx*side))

    result = []
    if length>1e-10:
        half = build.ArrowLength.value / 2
        line = Geo.Line2D(Geo.Point2D(*point(-half,0)),Geo.Point2D(*point(half,0)))
        symbols = Basis.EndSymbolsProperties()
        symbols.EndID = int(build.EndSymbolID.value)
        symbols.EndSize = float(build.EndSymbolSize.value)
        result.append(Basis.ModelElement2D(build.ArrowFormat.value,Basis.PatternCurveProperties(),symbols,line))
    size = build.LabelHeight.value
    step = size + build.RowGap.value
    for i,label in enumerate(labels):
        offset = build.ArrowGap.value + size/2 + step*(len(labels)-1-i)
        if length <= 1e-10:
            offset = step*((len(labels)-1)/2-i)
        xy = point(0,offset)
        result.append(text_element(build,build.LabelFormat.value,label,xy,angle,size))
    return result


def preview(ci,build,points,normal,arrow=None,show_slope=True,show_levels=True):
    if not ci.GetViewWorldProjection().IsGroundplanView():
        return []
    scale = ci.GetInputViewDocument().GetScalingFactor()
    result = slope_elements(build,points,normal,scale,arrow) if show_slope else []
    if build.ShowLengths.value:
        for i,b in enumerate(points):
            a = points[i-1]
            x,y = b[0]-a[0],b[1]-a[1]
            run = hypot(x,y)
            if run < 0.001:
                continue
            mid = midpoint(a,b)
            side = 1 if normal[2]>=0 else -1
            xy = (mid[0]+side*build.EdgeGap.value*scale*y/run,mid[1]-side*build.EdgeGap.value*scale*x/run)
            result.append(text_element(build,build.LabelFormat.value,fmt(dist(a,b)/1000,precision(build,"MeasureDigits"))+" m",xy,readable(x,y),build.EdgeHeight.value))
    if show_levels and build.ShowElevations.value:
        result.extend(elevations(build,points,scale))
    return result


def elevations(build,points,scale):
    digits = precision(build,"MeasureDigits")
    result = []
    props = Base.CommonProperties(build.LabelFormat.value)
    props.Layer = build.ElevationLayer.value
    for x,y,z in points:
        value = f"{z/1000:+.{digits}f}".replace(".",",")+" m"
        result.append(text_element(build,props,value,
                      (x,y+scale*build.EdgeGap.value),0.,build.EdgeHeight.value))
    return result


