"""Native Allplan-Griffe. Die Reihenfolge entspricht den SelectHandle-Indizes."""
import NemAll_Python_IFW_Input as Input
import NemAll_Python_Geometry as Geo
from TypeCollections.HandleList import HandleList
from Utils.HandleCreator import HandleCreator
from .edges import midpoint


class Grips:
    def __init__(self):
        self.service = Input.HandleService()
        self.key = None
        self.actions = []
        self.handles = None

    def clear(self):
        if self.key is not None:
            self.service.RemoveHandles()
            self.service.DeleteToolTipText()
        self.key = self.handles = None
        self.actions = []

    def show(self, doc, points, mode):
        key = (tuple(points), mode)
        if key != self.key:
            self.clear()
            handles = HandleList()
            actions = []
            for i, point in enumerate(points):
                if mode != 1:
                    tip = {2:"−",8:"Ecke auf Zielhöhe setzen"}.get(mode,"Ecke verschieben")
                    HandleCreator.click(handles, f"Vertex{i}", Geo.Point3D(*point),
                                        Input.ElementHandleType.HANDLE_CIRCLE, tip)
                    actions.append((False, i, tip))
                if mode not in (2,8):
                    center = midpoint(points[i-1], point)
                    tip = "Ecke einfügen" if mode == 1 else "Kante parallel verschieben"
                    HandleCreator.click(handles, f"Edge{i}", Geo.Point3D(*center),
                                        Input.ElementHandleType.HANDLE_SQUARE_BLUE, tip)
                    actions.append((True, i, tip))
            self.service.AddHandles(doc, handles, Geo.Matrix3D(), None)
            self.handles, self.actions, self.key = handles, actions, key
        self.service.DrawHandles()

    def hit(self, cursor, projection, ctrl=False):
        index, _ = self.service.SelectHandle(cursor, projection)
        if not 0 <= index < len(self.actions):
            if self.key and self.key[1] == 2:
                self.service.ShowToolTipText("−")
            else:
                self.service.DeleteToolTipText()
            return None
        edge, i, tip = self.actions[index]
        if ctrl and not edge:
            tip = "−"
        elif edge and self.key[1] == 0:
            tip = "+ Ecke platzieren" if ctrl else "Kante verschieben | Strg+Klick: Ecke platzieren"
        self.service.ShowToolTipText(tip)
        return edge, i
