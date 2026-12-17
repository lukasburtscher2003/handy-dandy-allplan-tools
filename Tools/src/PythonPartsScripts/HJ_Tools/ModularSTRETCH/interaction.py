"""Interaktive Kontur mit expliziter Übernahme."""
from math import dist, hypot, isfinite
import NemAll_Python_AllplanSettings as Settings
import NemAll_Python_BaseElements as Base
import NemAll_Python_BasisElements as Basis
import NemAll_Python_Geometry as Geo
import NemAll_Python_IFW_Input as Input
from BaseInteractor import BaseInteractor
from BuildingElementPaletteService import BuildingElementPaletteService
from .plane import Plane
from .editing import Editing, FIELDS
from .contour import validate, closest_edge
from . import model_io, decision
from .edges import shift
from . import measures, slope_labels, references, solid, topology
from .grips import Grips
import NemAll_Python_Utility as Util

def xyz(p):
    return p.X,p.Y,p.Z

def init_layers(build,doc):
    try:
        layer = Base.LayerService.GetIDByShortName("TX_BAU_EIN",doc)
        if not layer or layer < 0:
            raise ValueError("Layer nicht gefunden")
        for field in (build.LabelFormat,build.ArrowFormat):
            props = Base.CommonProperties(field.value)
            props.Layer = layer
            field.value = props
        build.ElevationLayer.value = layer
    except (ValueError,TypeError,RuntimeError,AttributeError) as exc:
        print("ModularSTRETCH: TX_BAU_EIN nicht verfügbar.",exc)


class ModularStretch(Editing,BaseInteractor):
    def __init__(self, ci, elements, composite, controls):
        self.ci = ci
        self.grips = Grips()
        self.build = elements[0]
        self.palette = BuildingElementPaletteService(elements,composite,
            self.build.script_name,controls,self.build.pyp_file_name)
        init_layers(self.build,ci.GetInputViewDocument())
        self.palette.show_palette(self.build.pyp_file_name)
        self.select()

    def select(self):
        self.grips.clear()
        self.plane = self.index = self.adapter = None
        self.undo, self.redo = [], []
        self.reset_outputs()
        self.placed = {False:0,True:0}
        self.report()
        self.asking = False
        self.measuring = False
        self.measure_start = None
        self.body_preview = None
        self.ci.InitFirstElementInput(Input.InputStringConvert("Ebene 3D-Fläche wählen"))

    def read_face(self,msg,p,info):
        ci = self.ci
        ci.SelectElement(msg,p,info,True,True,True)
        element = ci.GetSelectedElement()
        if element.IsNull():
            return
        geometry = element.GetGeometry()
        if not model_io.is_surface(geometry):
            if not ci.IsMouseMove(msg):
                Util.ShowMessageBox("Bitte eine eigenständige ebene 3D-Fläche wählen.",Util.MB_OK)
            return
        if isinstance(geometry,Geo.Polygon3D):
            poly = geometry
        else:
            ok,poly,_ = Base.FaceSelectService.SelectPolyhedronFace(
                element,p,True,ci.GetViewWorldProjection(),ci.GetInputViewDocument(),False)
            if not ok:
                if not ci.IsMouseMove(msg):
                    print("ModularSTRETCH: Keine Polygonfläche erkannt",type(geometry))
                return
        if ci.IsMouseMove(msg):
            return
        try:
            self.plane = Plane([xyz(poly[i]) for i in range(poly.Count())])
        except ValueError as error:
            print("ModularSTRETCH:",error)
            return
        self.undo.clear()
        self.redo.clear()
        self.original = self.plane

        self.adapter = element
        self.doc = ci.GetInputViewDocument()
        self.points = self.plane.vertices.copy()
        print("ModularSTRETCH",type(geometry),len(self.points),"Ecken, Normale",self.plane.normal)
        self.pick_corner()

    def pick_corner(self,mode=0):
        self.grips.service.DeleteToolTipText()
        self.body_preview = None
        self.reference = False
        self.guide = self.tilt_trial = None
        self.hover = None
        self.report()
        self.mode = mode
        self.edge_move = False
        self.index = None
        self.ci.InitFirstPointInput(Input.InputStringConvert(["Strg+Klick: Kreis entfernt Ecke | Quadrat fügt Ecke ein", "Kante wählen, dann neue Ecke platzieren", "Zu entfernende Ecke wählen","Ausgangskante wählen","Ausgangskante für Flächenschnitt wählen","Feste Kante wählen",
            "", "", "Eckpunkt für Zielhöhe wählen | ESC: Abbrechen", "", "Neigung absetzen – Pfeilmitte anklicken"][mode]))
        self.draw(self.points)
        if mode == 2:
            self.grips.service.ShowToolTipText("−")

    def start_insert(self, index, target):
        self.grips.service.DeleteToolTipText()
        self.index = index
        self.mode = 1
        self.edge_move = False
        self.ci.InitNextPointInput(Input.InputStringConvert("Neue Ecke absetzen | ESC: Abbrechen"))
        self.draw(self.points[:index] + [target] + self.points[index:])

    def start_measurement(self):
        if self.plane is not None and (self.mode or self.index is not None):
            Util.ShowMessageBox("Laufende Eingabe zuerst abschließen oder mit ESC abbrechen.", Util.MB_OK)
            return
        self.grips.clear()
        self.measuring = True
        self.measure_start = None
        self.guide = None
        self.ci.InitFirstPointInput(Input.InputStringConvert("Neigung übernehmen: 3D-Startpunkt wählen"))

    def finish_measurement(self):
        self.measuring = False
        self.measure_start = self.guide = None
        self.grips.service.DeleteToolTipText()
        if self.plane is not None:
            self.pick_corner()
        else:
            Base.DrawElementPreview(self.ci.GetInputViewDocument(),Geo.Matrix3D(),[],True,None)
            self.ci.InitFirstElementInput(Input.InputStringConvert("Ebene 3D-Fläche wählen"))

    def measure_point(self,msg,pnt,info):
        # Die beiden Messpunkte müssen ihre tatsächlichen Z-Koordinaten behalten.
        end = xyz(self.ci.GetInputPoint(msg,pnt,info).GetPoint())
        click = not self.ci.IsMouseMove(msg)
        if self.measure_start is None:
            if click:
                self.measure_start = end
                self.ci.InitNextPointInput(Input.InputStringConvert("3D-Endpunkt wählen | ESC: Abbrechen"))
            return True
        self.guide = self.measure_start,end
        self.on_preview_draw()
        try:
            x0, y0, z0 = self.measure_start
            run = hypot(end[0] - x0, end[1] - y0)
            if run < 0.001:
                raise ValueError("Keine horizontale Strecke. Anderen Endpunkt wählen.")
            value = 100.0 * (end[2] - z0) / run
            if not isfinite(value) or abs(value) > 10000:
                raise ValueError("Neigung außerhalb des Eingabebereichs. Anderen Endpunkt wählen.")
        except ValueError as exc:
            self.grips.service.DeleteToolTipText()
            if click:
                Util.ShowMessageBox(str(exc),Util.MB_OK)
            return True
        if not click:
            self.grips.service.ShowToolTipText(f"{value:+.3f} %".replace(".",","))
            return True
        self.remember()
        self.build.CrossSlope.value = value
        self.palette.update_palette(-1,True)
        self.finish_measurement()
        return True

    def process_mouse_msg(self,mouse_msg,pnt,msg_info):
        if getattr(self,"measuring",False):
            return self.measure_point(mouse_msg,pnt,msg_info)
        if self.plane is None:
            self.read_face(mouse_msg,pnt,msg_info)
            return True
        if self.body_preview is not None:
            self.draw(self.points)
            if not self.ci.IsMouseMove(mouse_msg):
                try:
                    model_io.body_element(self.body_preview)
                    self.remember()
                    self.bodies += (self.body_preview,)
                except Exception as exc:
                    self.body_error(exc)
                self.pick_corner()
            return True
        if self.reference:
            return self.read_reference(mouse_msg,pnt,msg_info)
        if self.tilt_trial is not None:
            self.draw(self.tilt_trial,edge=self.index)
            if not self.ci.IsMouseMove(mouse_msg):
                self.accept(self.tilt_trial,True)
            return True
        raw = self.ci.GetInputPoint(mouse_msg,pnt,msg_info).GetPoint()
        if self.mode == 10:
            if not self.ci.GetViewWorldProjection().IsGroundplanView():
                self.hover = None
                return True
            self.hover = (raw.X,raw.Y)
            self.draw(self.points)
            if not self.ci.IsMouseMove(mouse_msg):
                try:
                    self.place_label()
                except Exception as exc:
                    Util.ShowMessageBox(str(exc),Util.MB_OK)
                    self.pick_corner()
            return True
        target = self.plane.project(xyz(raw),self.build.VerticalProjection.value)
        click = not self.ci.IsMouseMove(mouse_msg)
        if self.index is None:
            if self.mode == 1:
                hit = self.grips.hit(pnt,self.ci.GetViewWorldProjection())
                i = hit[1] if hit else closest_edge(self.points,target)
                self.draw(self.points,edge=i)
                if click:
                    self.start_insert(i, target)
                return True
            self.draw(self.points)
            ctrl = self.mode == 0 and Util.KeyboardState.IsCtrlKeyPressed()
            hit = self.grips.hit(pnt, self.ci.GetViewWorldProjection(), ctrl)
            if click and hit is not None:
                is_edge, i = hit
                self.grips.service.DeleteToolTipText()
                if self.mode == 8:
                    if not is_edge:
                        self.height_action(i)
                elif self.mode in (3,4,5):
                    if is_edge:
                        self.index = i
                        self.edge_move = True
                        self.start_operation(self.mode)
                elif ctrl and is_edge:
                    self.start_insert(i, target)
                elif self.mode == 2 or (ctrl and not is_edge):
                    self.accept(self.points[:i]+self.points[i+1:])
                else:
                    self.index = i
                    self.edge_move = is_edge
                    if is_edge:
                        control = Input.ValueInputControlData(
                            Input.eValueInputControlType.eCOORDINATE_EDIT, True, False)
                        self.ci.InitNextPointValueInput(Input.InputStringConvert(
                            "Versatz (+ außen / − innen) oder Zielpunkt"),control)
                    else:
                        self.ci.InitNextPointInput(Input.InputStringConvert("Zielpunkt wählen"))
        else:
            trial = self.points.copy()
            if self.edge_move:
                try:
                    trial = shift(self.points,self.index,target,self.plane.normal)
                except ValueError as exc:
                    self.draw(self.points)
                    if click:
                        Util.ShowMessageBox(str(exc),Util.MB_OK)
                    return True
                self.draw(trial)
            else:
                if self.mode == 1:
                    trial.insert(self.index,target)
                else:
                    trial[self.index] = target
                self.draw(trial)
            if click:
                self.accept(trial)
        return True

    def height_action(self,i):
        try:
            trial = measures.height_edit(self.points,self.plane.normal,
                                         self.build.TargetZ.value,"extend",i)
            self.accept(trial)
        except ValueError as exc:
            Util.ShowMessageBox(str(exc),Util.MB_OK)
            self.pick_corner()

    def body_error(self,exc):
        import traceback
        traceback.print_exc()
        Util.ShowMessageBox("Körper konnte nicht erstellt werden. "+str(exc)+
                            "\nVorschau prüfen oder Änderung zurücknehmen.",Util.MB_OK)

    def accept(self,trial,replane=False):
        try:
            proposed = Plane(trial) if replane else self.plane
            validate(proposed,trial)
            if trial != self.points:
                self.remember()
                self.points = trial

                self.plane = proposed
        except ValueError as exc:
            Util.ShowMessageBox(str(exc),Util.MB_OK)
        self.pick_corner()

    def prepare_body(self):
        try:
            if self.index is not None:
                raise ValueError("Zuerst die Eingabe abschließen.")
            mesh = topology.prism(self.points,self.build.Thickness.value,
                                  self.build.VerticalBody.value,self.build.FlipBody.value)
            topology.inspect(mesh)
            self.grips.clear()
            self.mode = 6
            self.body_preview = mesh
            self.ci.InitFirstPointInput(Input.InputStringConvert(
                "Neuen Körper als Kopie erstellen: Klick bestätigt, ESC bricht ab"))
            self.draw(self.points)
        except Exception as exc:
            self.body_error(exc)
            self.pick_corner()

    def draw(self,points,edge=None):
        def style(color):
            props = Settings.AllplanGlobalSettings.GetCurrentCommonProperties()
            props.ColorByLayer = False
            props.Color = color
            return props

        original = style(self.build.OriginalColor.value)
        preview = style(self.build.TrialColor.value)
        lines = []

        def line(a,b,props):
            if dist(a,b)>1e-6:
                shape = Geo.Line3D(Geo.Point3D(*a),Geo.Point3D(*b))
                lines.append(Basis.ModelElement3D(props,shape))

        for i,q in enumerate(self.original.vertices):
            line(self.original.vertices[i-1],q,original)
        for verts,rings in self.bodies + ((self.body_preview,) if self.body_preview is not None else ()):
            for ring in rings:
                for k,b in enumerate(ring):
                    if ring[k-1]<b:
                        line(verts[ring[k-1]],verts[b],preview)

        for i,q in enumerate(points):
            a = points[i-1]
            line(a,q,preview)
            if i == edge and dist(a,q) > 0.001:
                line(a,q,style(6))
        if self.guide:
            line(*self.guide,style(6))
        try:
            normal = Plane(points).normal if self.tilt_trial is not None else self.plane.normal
            lines.extend(slope_labels.preview(self.ci,self.build,points,normal,self.hover,show_slope=self.mode==10 or not self.placed[False],
                                              show_levels=not self.placed[True]))
        except Exception as exc:
            if not getattr(self,"annotation_warning",False):
                import traceback
                traceback.print_exc()
                print("ModularSTRETCH: 2D-Vorschau nicht verfügbar",exc)
                self.annotation_warning = True
        Base.DrawElementPreview(self.ci.GetInputViewDocument(),Geo.Matrix3D(),lines,True,None)
        if self.mode == 10:
            self.grips.clear()
        elif not self.measuring and not self.reference and self.tilt_trial is None and self.body_preview is None:
            grip_mode = 1 if self.mode in (3,4,5) else self.mode
            self.grips.show(self.doc, points, 0 if self.index is not None else grip_mode)

    def dirty(self):
        return bool(self.bodies or self.geometry_changed())

    def geometry_changed(self):
        original = self.original.vertices
        return len(original) != len(self.points) or any(
            dist(a,b) > 1e-6 for a,b in zip(original,self.points))

    def leave(self, save):
        if save:
            surface_saved = False
            try:
                elements = self.outputs()
                if self.geometry_changed():
                    model_io.save_surface(self.doc,self.adapter,self.original,self.points)
                    surface_saved = True
                    self.original = Plane(self.points)
                    self.undo.clear()
                    self.redo.clear()
                if elements:
                    model_io.create_outputs(self.doc,elements)

            except Exception as exc:
                import traceback
                traceback.print_exc()
                note = "Fläche bereits gespeichert. Ausgabe prüfen. " if surface_saved else ""
                Util.ShowMessageBox(note+str(exc),Util.MB_OK)
                self.pick_corner()
                return
        Base.DrawElementPreview(self.doc,Geo.Matrix3D(),[],True,None)
        self.select()

    def on_cancel_function(self):
        if getattr(self,"measuring",False):
            self.finish_measurement()
            return False
        if self.asking:
            return False
        if self.index is not None or (self.plane is not None and self.mode):
            self.pick_corner()
            return False
        if self.plane is not None:
            if not self.dirty():
                self.leave(False)
                return False
            self.asking = True
            try:
                self.grips.service.DeleteToolTipText()
                choice = decision.ask()
                if choice in ("apply", "discard"):
                    self.leave(choice == "apply")
                else:
                    self.pick_corner()
            finally:
                self.asking = False
            return False
        self.grips.clear()
        self.palette.close_palette()
        return True

    def modify_element_property(self,page,name,value):
        previous = self.snapshot() if name in FIELDS else None
        self.palette.modify_element_property(page,name,value)
        if previous and (name in ("ArrowFormat","LabelFormat") or
                         previous[-1][name] != getattr(self.build,name).value):
            self.remember(previous)
        if name == "MeasureDigits":
            self.report()
        self.palette.update_palette(-1,False)
        if self.plane is not None and self.body_preview is not None:
            self.prepare_body()
            return

        if name == "TargetZ" and self.plane is not None and not self.measuring:
            self.pick_corner(8)
            return
        if name == "CrossSlope" and self.plane is not None and self.tilt_trial is not None:
            self.start_operation(5)
        self.on_preview_draw()

    def on_preview_draw(self):
        if self.measuring and self.plane is None:
            lines = []
            if self.guide and dist(*self.guide)>1e-6:
                props = Settings.AllplanGlobalSettings.GetCurrentCommonProperties()
                line = Geo.Line3D(*(Geo.Point3D(*pt) for pt in self.guide))
                lines.append(Basis.ModelElement3D(props,line))
            Base.DrawElementPreview(self.ci.GetInputViewDocument(),Geo.Matrix3D(),lines,True,None)
            return
        if self.plane is not None:
            self.draw(self.tilt_trial or self.points,edge=self.index if self.tilt_trial else None)

    def on_mouse_leave(self):
        self.grips.service.DeleteToolTipText()
        self.on_preview_draw()

    def on_control_event(self,event_id):
        if 1021 <= event_id <= 1026:
            event_id = (1005,1006,1004)[(event_id-1021)%3]
        if getattr(self,"measuring",False):
            self.finish_measurement()
            if event_id == 1013:
                return
        if event_id in (1005,1006):
            if self.plane is not None and (self.mode or self.index is not None):
                self.pick_corner()
            try:
                self.travel(event_id==1005)
            except Exception as exc:
                Util.ShowMessageBox("Verlauf fehlgeschlagen. "+str(exc),Util.MB_OK)
            return
        if event_id == 1013:
            self.start_measurement()
            return
        if self.plane is None:
            Util.ShowMessageBox("Zuerst eine Fläche wählen.",Util.MB_OK)
        elif self.body_preview is not None and event_id!=1012:
            Util.ShowMessageBox("Körpervorschau mit Klick bestätigen oder mit ESC verlassen.",Util.MB_OK)
        elif event_id == 1011:
            self.prepare_body()
        elif event_id == 1012:
            try:
                candidate = self.body_preview
                if candidate is None:
                    candidate = topology.prism(self.points,self.build.Thickness.value,
                                               self.build.VerticalBody.value,self.build.FlipBody.value)
                volume = abs(topology.inspect(candidate))/1e9
                solid.build(Geo,candidate)
                Util.ShowMessageBox(f"Körper geprüft: {volume:.4f} m³, {len(candidate[1])} Flächen. Kein Schreibvorgang.",Util.MB_OK)
            except Exception as exc:
                self.body_error(exc)
        elif event_id in (1007,1009,1010):
            mode = {1007:3,1009:4,1010:5}[event_id]
            if self.edge_move and self.index is not None:
                self.start_operation(mode)
            else:
                self.pick_corner(mode)
        elif event_id == 1014:
            self.pick_corner(8)
        elif event_id in (1008,1020):
            if not self.ci.GetViewWorldProjection().IsGroundplanView():
                Util.ShowMessageBox("Zum Beschriften in den Grundriss wechseln.",Util.MB_OK)
                return
            if abs(self.plane.normal[2]) < 1e-10:
                Util.ShowMessageBox("Keine Grundrissfläche vorhanden.",Util.MB_OK)
                return
            if event_id == 1020:
                try:
                    self.place_label(True)
                except Exception as exc:
                    Util.ShowMessageBox(str(exc),Util.MB_OK)
            else:
                self.pick_corner(10)
        elif event_id in (1001,1002):
            self.pick_corner(event_id-1000)
        elif event_id == 1003:
            if self.dirty():
                self.remember()
                self.reset_outputs()
                self.plane = self.original
                self.points = self.original.vertices.copy()
            self.pick_corner()
        elif event_id == 1004:
            if self.mode or self.index is not None or not self.dirty():
                Util.ShowMessageBox("Zuerst eine Änderung vollständig platzieren.",Util.MB_OK)
                return
            self.leave(True)

    def start_operation(self,mode):
        self.mode = mode
        self.reference = mode in (3,4)
        self.guide = self.tilt_trial = None
        self.grips.clear()
        if self.reference:
            prompt = "Gerade Bezugskante wählen" if mode == 3 else "Ebene Bezugsfläche wählen"
            self.ci.InitFirstElementInput(Input.InputStringConvert(prompt))
            self.draw(self.points,edge=self.index)
            return
        try:
            trial = references.tilt(self.points,self.index,self.build.CrossSlope.value)
            validate(Plane(trial),trial)

        except ValueError as exc:
            Util.ShowMessageBox(str(exc),Util.MB_OK)
            self.pick_corner()
            return
        self.tilt_trial = trial
        self.ci.InitFirstPointInput(Input.InputStringConvert(
            "Markierte Kante bleibt fest. Klick bestätigt Querneigung, ESC verwirft"))
        self.draw(trial,edge=self.index)

    def read_reference(self,msg,cursor,info):
        ci = self.ci
        ci.SelectElement(msg,cursor,info,True,True,True)
        element = ci.GetSelectedElement()
        click = not ci.IsMouseMove(msg)
        self.guide = None
        if element.IsNull():
            self.draw(self.points,edge=self.index)
            return True
        try:
            if self.mode == 4:
                other = references.face(ci,element,cursor)
                a,b = references.intersection(self.plane,other)
            else:
                u,v,is2d = references.edge(ci,element,cursor)
                if is2d and abs(self.plane.normal[2])<=1e-6:
                    raise ValueError("Für senkrechte Flächen eine räumliche Kante wählen.")
                vertical = is2d or self.build.VerticalProjection.value
                a,b = [self.plane.project(q,vertical) for q in (u,v)]
                self.guide = (a,b) if is2d else (u,v)
            trial = measures.to_line(self.points,self.index,a,b,self.plane.normal)
            validate(self.plane,trial)
            if self.mode==4:
                self.guide = (trial[self.index-1],trial[self.index])
            if click:
                self.accept(trial)
            else:
                self.draw(trial,edge=self.index)
        except ValueError as exc:
            self.draw(self.points,edge=self.index)
            if click:
                Util.ShowMessageBox(str(exc),Util.MB_OK)
        return True

    def on_value_input_control_enter(self):
        if self.plane is not None and self.edge_move and self.mode == 0 and not self.reference and self.index is not None:
            try:
                distance = self.ci.GetInputControlValue()
                trial = measures.offset(self.points,self.index,distance,self.plane.normal)
                self.accept(trial)
            except ValueError as exc:
                Util.ShowMessageBox(str(exc),Util.MB_OK)
        return True
