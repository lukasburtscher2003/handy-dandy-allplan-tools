"""Verlauf und vorgemerkte Ausgaben einer Flächenauswahl."""
from copy import copy
import NemAll_Python_BaseElements as Base
from . import measures, model_io, slope_labels
from .plane import Plane

FIELDS = """VerticalProjection CrossSlope TargetZ OriginalColor TrialColor SlopeDigits
ShowPercent ShowDegrees ShowPermille ShowOne ShowRatio ArrowLength EndSymbolID
EndSymbolSize ArrowFormat LabelFont LabelStyle LabelHeight FontWidth ArrowGap
RowGap LabelFormat ElevationLayer MeasureDigits ShowElevations ShowLengths EdgeHeight EdgeGap
Thickness VerticalBody FlipBody""".split()


def clone(value):
    # Boost.Python unterstützt für CommonProperties nur den nativen Kopierkonstruktor.
    if isinstance(value, Base.CommonProperties):
        return Base.CommonProperties(value)
    try:
        return copy(value)
    except (TypeError, RuntimeError):
        try:
            return type(value)(value)
        except (TypeError, RuntimeError):
            return value


class Placement:
    def __init__(self,elements,levels):
        self.levels = levels
        self.elements = elements
        self.adapters = None


class Editing:
    def reset_outputs(self):
        self.hover = None
        self.bodies = ()

    def snapshot(self):
        fields = {k:clone(getattr(self.build,k).value) for k in FIELDS if hasattr(self.build,k)}
        pts = tuple(self.points) if self.plane is not None else None
        return pts,self.bodies,fields

    def remember(self,previous=None):
        self.undo.append(previous or self.snapshot())
        self.redo.clear()

    def travel(self,back):
        src,dst = (self.undo,self.redo) if back else (self.redo,self.undo)
        if not src:
            return
        item = src[-1]
        if isinstance(item,Placement):
            if back:
                model_io.remove_output(self.doc,item.adapters)
                item.adapters = None
                self.placed[item.levels] -= 1
            else:
                item.adapters = model_io.create_outputs(self.doc,item.elements)
                self.placed[item.levels] += 1
            dst.append(src.pop())
            self.pick_corner()
            return
        dst.append(self.snapshot())
        pts,self.bodies,fields = src.pop()
        for key,value in fields.items():
            setattr(getattr(self.build,key),'value',value)
        if pts is not None:
            self.points = list(pts)
            self.plane = Plane(self.points)
            self.pick_corner()
        else:
            self.palette.update_palette(-1,True)

    def report(self):
        if not hasattr(self.build,"SurfaceArea"):
            return
        info = measures.metrics(self.points) if self.plane is not None else None
        for i,key in enumerate(("SurfaceArea","PlanArea","Perimeter","DeltaZ")):
            value = measures.fmt(info[i],int(self.build.MeasureDigits.value)) if info else "–"
            getattr(self.build,key).value = value
        self.palette.update_palette(-1,True)

    def place_label(self,levels=False):
        scale = self.doc.GetScalingFactor()
        if levels:
            elements = slope_labels.elevations(self.build,self.points,scale)
        else:
            elements = slope_labels.slope_elements(self.build,self.points,self.plane.normal,
                                                   scale,self.hover)
        if not elements:
            raise ValueError("Bitte mindestens eine Neigungseinheit aktivieren.")
        item = Placement(elements,levels)
        item.adapters = model_io.create_outputs(self.doc,elements)
        self.remember(item)
        self.placed[item.levels] += 1
        self.pick_corner()

    def outputs(self):
        return [model_io.body_element(mesh) for mesh in self.bodies]
