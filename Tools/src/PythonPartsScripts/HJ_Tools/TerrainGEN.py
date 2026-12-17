import NemAll_Python_Geometry as AllplanGeo
import NemAll_Python_BaseElements as BaseElements
import NemAll_Python_IFW_ElementAdapter as ElementAdapter
import numpy as np
import pythoncdt as cdt
from BaseScriptObject import BaseScriptObject, BaseScriptObjectData
from BuildingElement import BuildingElement
from CreateElementResult import CreateElementResult
from ScriptObjectInteractors.MultiElementSelectInteractor import (
    MultiElementSelectInteractor,
    MultiElementSelectInteractorResult,
)
from TypeCollections.ModelEleList import ModelEleList


def check_allplan_version(build_ele: BuildingElement,
                          version:   float) -> bool:
    """Called when the PythonPart is started to check, if the current
    Allplan version is supported.

    Args:
        build_ele: building element with the parameter properties
        version:   current Allplan version

    Returns:
        True if current Allplan version is supported and PythonPart script can be run, False otherwise
    """

    return True

def create_script_object(build_ele         : BuildingElement,
                         script_object_data: BaseScriptObjectData) -> BaseScriptObject:
    """ Creation of the script object

    Args:
        build_ele:          building element with the parameter properties
        script_object_data: script object data

    Returns:
        created script object
    """

    return ScriptObject(build_ele, script_object_data)


class ScriptObject(BaseScriptObject):
    """ Implementation of the script object class """

    # #############
    #
    # implement the methods of your script object here, as shown in the BaseScriptObject class
    #
    # #############
    def __init__(self, build_ele, script_object_data: BaseScriptObjectData):
        super().__init__(script_object_data)

        self.terrain = None
        self.selection_points = MultiElementSelectInteractorResult()
        self.selection_breakline = MultiElementSelectInteractorResult()
        self.selection_boundary = MultiElementSelectInteractorResult()
        self.selection_mode = None
        self.breakline_segments = []
        self.boundary_points = ()

        self.build_ele = build_ele

    def start_next_input(self):
        mode = self.selection_mode
        self.selection_mode = None
        self.script_object_interactor = None

        if mode not in ("points", "breaklines", "boundary"):
            return

        breakline_segments = self.breakline_segments
        boundary_points = self.boundary_points  # Außerhalb der if/elif-Zweige

        try:
            if mode == "breaklines":
                breakline_segments = self.read_selected_breaklines()
            elif mode == "boundary":
                boundary_points = self.read_selected_boundary()

            points = self.read_selected_points()
            vertices, edges, boundary_indices = self.prepare_triangulation_input(
                points, breakline_segments, boundary_points
            )

            if len(vertices) < 3:
                print("TerrainGEN | Mindestens drei unterschiedliche XY-Punkte nötig.")
                return

            faces = self.triangulate_points(vertices, breakline_edges=edges, boundary_indices=boundary_indices)

            if len(faces) == 0:
                print("TerrainGEN | Aus der Auswahl konnten keine Dreiecke erzeugt werden.")
                return

            terrain = self.create_terrain(vertices, faces)

        except (ValueError, RuntimeError) as error:
            print(f"TerrainGEN | {error}")
            return

        self.terrain = terrain
        self.breakline_segments = breakline_segments
        self.build_ele.PointCount.value = str(len(points))

        print(
            f"TerrainGEN | {len(points)} Geländepunkte, "
            f"{len(vertices)} Netzpunkte, {len(edges)} Bruchkanten, "
            f"{len(faces)} Dreiecke"
        )

    def create_terrain(self, points, faces):

        terrain = AllplanGeo.Polyhedron3D()
        terrain.SetType(AllplanGeo.PolyhedronType.tFaces)

        builder = AllplanGeo.Polyhedron3DBuilder(terrain)

        # Punkte hinzufügen
        for x, y, z in points:
            builder.AppendVertex(
                AllplanGeo.Point3D(float(x), float(y), float(z))
            )

        # Gemeinsame Kanten speichern
        edges = {}

        for triangle in faces:

            a, b, c = map(int, triangle)

            face = terrain.CreateFace(3)

            for start, end in [(a, b), (b, c), (c, a)]:

                key = tuple(sorted((start, end)))

                if key not in edges:

                    edges[key] = len(edges)

                    terrain.AppendEdge(
                        AllplanGeo.GeometryEdge(*key)
                    )

                face.AppendEdge(
                    edges[key],
                    start == key[0]
                )

        result = builder.Complete()
        print("TerrainGEN | Polyeder:", result)
        return terrain

    def read_selected_points(self) -> np.ndarray:
        coordinates = [
            element.GetModelGeometry().GetCoords()
            for element in self.selection_points.sel_elements
        ]

        return np.asarray(coordinates, dtype=np.float64).reshape(-1, 3)

    def triangulate_points(self, points: np.ndarray, breakline_edges: tuple[tuple[int, int], ...] = (), boundary_indices: tuple[int, ...] = ()) -> np.ndarray:

        points_xy = np.ascontiguousarray(points[:, :2], dtype=np.float64)

        triangulation = cdt.Triangulation(
            cdt.VertexInsertionOrder.AUTO,
            cdt.IntersectingConstraintEdges.NOT_ALLOWED,
            0.0,
        )
        triangulation.insert_vertices(points_xy)

        boundary_edges = tuple(
            zip(boundary_indices, boundary_indices[1:] + boundary_indices[:1])
        )
        edges = breakline_edges + boundary_edges

        if edges:
            triangulation.insert_edges(np.asarray(edges, dtype=np.uintc))

        if boundary_indices:
            triangulation.erase_outer_triangles()
        else:
            triangulation.erase_super_triangle()

        return triangulation.triangles_array()["vertices"]

    def minimum_triangle_angles(
        self, points: np.ndarray, faces: np.ndarray
    ) -> np.ndarray:
        triangles = points[faces, :2]

        # Zwei Vektoren pro Ecke, jeweils zu den anderen beiden Ecken.
        first = np.roll(triangles, -1, axis=1) - triangles
        second = np.roll(triangles, -2, axis=1) - triangles

        cross = first[..., 0] * second[..., 1] - first[..., 1] * second[..., 0]
        dot = np.sum(first * second, axis=2)

        angles = np.degrees(np.arctan2(np.abs(cross), dot))
        return angles.min(axis=1)

    def read_selected_breaklines(self):
        segments = []
        spline_lines_per_segment = 8

        for element in self.selection_breakline.sel_elements:
            geometry = element.GetModelGeometry()

            if isinstance(geometry, AllplanGeo.Spline3D):
                geometry = AllplanGeo.Polygonize(geometry, spline_lines_per_segment)

            if isinstance(geometry, AllplanGeo.Line3D):
                lines = (geometry,)
            elif isinstance(geometry, AllplanGeo.Polyline3D):
                lines = geometry.GetLines()
            else:
                raise ValueError(
                    f"Geometrietyp {type(geometry).__name__} kann nicht "
                    "als 3D-Bruchkante verwendet werden."
                )

            for line in lines:
                start = tuple(line.StartPoint.GetCoords())
                end = tuple(line.EndPoint.GetCoords())

                if start != end:
                    segments.append((start, end))

        return segments

    def prepare_triangulation_input(self, points, breakline_segments, boundary_points = ()):
        vertices = []
        index_by_xy = {}

        def add_vertex(point):
            x, y, z = map(float, point)
            xy = (x, y)

            if xy in index_by_xy:
                index = index_by_xy[xy]
                existing_z = vertices[index][2]

                if existing_z != z:
                    raise ValueError(
                        f"Unterschiedliche Höhen bei XY {xy}: {existing_z} und {z}."
                    )

                return index

            index = len(vertices)
            vertices.append((x, y, z))
            index_by_xy[xy] = index
            return index

        for point in points:
            add_vertex(point)

        edges = set()

        for start, end in breakline_segments:
            start_index = add_vertex(start)
            end_index = add_vertex(end)

            if start_index == end_index:
                raise ValueError("Eine Bruchkante hat in XY keine Länge.")

            edges.add((min(start_index, end_index), max(start_index, end_index)))

        boundary_indices = tuple(add_vertex(point) for point in boundary_points)

        vertices_xyz = np.asarray(vertices, dtype=np.float64).reshape(-1, 3)
        return vertices_xyz, tuple(sorted(edges)), boundary_indices


    def read_selected_boundary(self):
        selected = list(self.selection_boundary.sel_elements)

        if len(selected) != 1:
            raise ValueError("Bitte genau eine 3D-Polylinie als Umgrenzung auswählen.")

        geometry = selected[0].GetModelGeometry()

        if not isinstance(geometry, AllplanGeo.Polyline3D):
            raise ValueError("Die Umgrenzung muss eine 3D-Polylinie sein.")

        points = tuple(
            tuple(geometry.GetPoint(index).GetCoords())
            for index in range(geometry.Count())
        )

        if len(points) < 4 or points[0] != points[-1]:
            raise ValueError("Die 3D-Polylinie muss in XYZ geschlossen sein.")

        # Die Triangulation ergänzt die Kante zurück zum ersten Punkt.
        ring = points[:-1]
        xy_points = {point[:2] for point in ring}

        if len(xy_points) < 3 or len(xy_points) != len(ring):
            raise ValueError("Die Umgrenzung braucht eindeutige XY-Eckpunkte.")

        return ring

    def on_control_event(self, _event_id: int) -> bool:
        if _event_id == 1000:
            self.script_object_interactor = MultiElementSelectInteractor(
                self.selection_points,
                [ElementAdapter.PointSymbol3D_TypeUUID],
                "Geländepunkte auswählen"
            )

            self.selection_mode = "points"

            self.script_object_interactor.start_input(self.coord_input)
            return True

        if _event_id == 1001:
            self.script_object_interactor = MultiElementSelectInteractor(
                self.selection_breakline,
                None,
                "Bruchkanten auswählen"
            )

            self.selection_mode = "breaklines"

            self.script_object_interactor.start_input(self.coord_input)
            return True

        if _event_id == 1002:
            self.selection_mode = "boundary"
            self.script_object_interactor = MultiElementSelectInteractor(
                self.selection_boundary,
                None,
                "Eine geschlossene 3D-Polylinie auswählen",
            )
            self.script_object_interactor.start_input(self.coord_input)
            return True

        return False

    def execute(self) -> CreateElementResult:
        elements = ModelEleList()

        if self.terrain is None:
            return CreateElementResult(elements=elements)

        elements.append_geometry_3d(self.terrain)

        return CreateElementResult(
            elements=elements,
            placement_point=AllplanGeo.Point3D(0.0, 0.0, 0.0),
        )