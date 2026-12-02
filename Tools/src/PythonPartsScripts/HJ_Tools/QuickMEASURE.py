import math

from BaseScriptObject import (
    BaseScriptObject,
    BaseScriptObjectData,
    ExecPaletteUpdateState
)

from BuildingElement import BuildingElement
from CreateElementResult import CreateElementResult

from ScriptObjectInteractors.SingleElementSelectInteractor import (
    SingleElementSelectInteractor,
    SingleElementSelectResult
)

from ScriptObjectInteractors.MultiElementSelectInteractor import (
    MultiElementSelectInteractor,
    MultiElementSelectInteractorResult
)

from ScriptObjectInteractors.OnCancelFunctionResult import (
    OnCancelFunctionResult
)

import NemAll_Python_BaseElements as BaseElements
import NemAll_Python_IFW_ElementAdapter as ElementAdapter
import NemAll_Python_IFW_Input as IFWInput

from ScriptObjectInteractors.BaseScriptObjectInteractor import (
    BaseScriptObjectInteractor
)

from ScriptObjectInteractors.StartFunctionResult import (
    StartFunctionResult
)

def check_allplan_version(build_ele, version):
    return True


def create_script_object(
    build_ele: BuildingElement,
    script_object_data: BaseScriptObjectData
) -> BaseScriptObject:

    return QuickMeasure(build_ele, script_object_data)

class QuickMeasureMultiSelectInteractor(BaseScriptObjectInteractor):

    def __init__(
        self,
        interactor_result,
        prompt_msg="Bauteile auswählen"
    ):

        self.interactor_result = interactor_result

        self.coord_input = None
        self.prompt_msg = prompt_msg
        self.selection_is_active = False

        self.post_element_selection = IFWInput.PostElementSelection()
        self.selection_filter = IFWInput.ElementSelectFilterSetting(False)


    def start_input(self, coord_input):

        self.coord_input = coord_input

        IFWInput.InputFunctionStarter.StartElementSelect(
            text=self.prompt_msg,
            selectSetting=self.selection_filter,
            postSel=self.post_element_selection,
            markSelectedElements=False
        )

        self.selection_is_active = True

        return StartFunctionResult.CONTINUE_INPUT


    def process_mouse_msg(self, mouse_msg, pnt, msg_info):

        if self.coord_input is None:
            return False

        self.selection_is_active = False

        document = self.coord_input.GetInputViewDocument()

        selected_elements = (
            self.post_element_selection.GetSelectedElements(document)
        )

        if len(selected_elements) == 0:

            self.start_input(self.coord_input)

            return True

        self.interactor_result.sel_elements = selected_elements

        return False


    def close_selection(self):

        if self.selection_is_active:

            IFWInput.InputFunctionStarter.RemoveFunction()

            self.selection_is_active = False


    def __del__(self):

        self.close_selection()


class QuickMeasure(BaseScriptObject):

    EVENT_SWITCH_MODE = 1000
    EVENT_RESET = 1001

    TEXT_ATTRIBUTES = {
        "ElementName": 507,
        "Material": 508,
        "Trade": 209
    }

    QUANTITY_ATTRIBUTES = {
        "Length": 220,
        "Area": 229,
        "Volume": 226
    }


    def __init__(self, build_ele, script_object_data):

        super().__init__(script_object_data)

        self.build_ele = build_ele

        self.multi_mode = False
        self.selection_result = None

        # UUID des Bauteils : ElementAdapter
        self.elements = {}

        self.build_ele.MultiMode.value = False


    # ========================================================
    # Eingabesteuerung
    # ========================================================

    def start_input(self):

        self.update_results()
        self.prepare_selection()


    def prepare_selection(self):

        if self.multi_mode:

            self.selection_result = MultiElementSelectInteractorResult()

            self.script_object_interactor = QuickMeasureMultiSelectInteractor(
                self.selection_result,
                prompt_msg="Bauteile oder Auswahlbereich auswählen"
            )

        else:

            self.selection_result = SingleElementSelectResult()

            self.script_object_interactor = SingleElementSelectInteractor(
                self.selection_result,
                prompt_msg="Einzelnes Bauteil anklicken"
            )


    def start_next_input(self):

        if isinstance(
            self.selection_result,
            MultiElementSelectInteractorResult
        ):

            self.toggle_elements(
                self.selection_result.sel_elements
            )

        elif isinstance(
            self.selection_result,
            SingleElementSelectResult
        ):

            element = self.selection_result.sel_element

            if not element.IsNull():

                self.elements.clear()

                key = self.get_element_key(element)

                self.elements[key] = element

        self.update_results()
        self.prepare_selection()
        self.update_palette()


    # ========================================================
    # Auswahlverwaltung
    # ========================================================

    def get_element_key(self, element):

        return (
            abs(element.GetDrawingfileNumber()),
            element.GetModelElementUUID()
        )


    def toggle_elements(self, selected_elements):

        processed = set()

        for element in selected_elements:

            if element.IsNull():
                continue

            if self.is_container(element):
                continue

            key = self.get_element_key(element)

            # Doppelte Elemente innerhalb einer Auswahl ignorieren
            if key in processed:
                continue

            processed.add(key)

            if key in self.elements:

                del self.elements[key]

            else:

                self.elements[key] = element


    def stop_selection(self):

        interactor = self.script_object_interactor

        if isinstance(interactor, QuickMeasureMultiSelectInteractor):

            interactor.close_selection()

        self.script_object_interactor = None


    def switch_mode(self):

        self.stop_selection()

        self.multi_mode = not self.multi_mode

        # Beim Wechsel zur Einzelauswahl nur
        # das zuletzt hinzugefügte Element behalten
        if not self.multi_mode and self.elements:

            last_key = next(reversed(self.elements))
            last_element = self.elements[last_key]

            self.elements = {
                last_key: last_element
            }

        self.build_ele.MultiMode.value = self.multi_mode

        self.update_results()

        self.prepare_selection()

        if self.script_object_interactor is not None:

            self.script_object_interactor.start_input(
                self.coord_input
            )

    # ========================================================
    # Button-Ereignisse
    # ========================================================

    def on_control_event(self, event_id):

        if event_id == self.EVENT_SWITCH_MODE:

            self.switch_mode()

            return True

        elif event_id == self.EVENT_RESET:

            self.elements.clear()

            self.update_results()

            return True

        return super().on_control_event(event_id)


    # ========================================================
    # Attributauswertung
    # ========================================================

    def update_results(self):

        attribute_list = []

        for element in self.elements.values():

            attributes = dict(
                BaseElements.ElementsAttributeService.GetAttributes(
                    element
                )
            )

            attribute_list.append(attributes)

        # Anzahl ausgewählter Bauteile
        self.build_ele.ElementCount.value = str(len(self.elements))

        # Textattribute
        for parameter, attr_id in self.TEXT_ATTRIBUTES.items():

            values = {
                str(attributes.get(attr_id) or "-")
                for attributes in attribute_list
            }

            if not values:

                result = "-"

            elif len(values) == 1:

                result = next(iter(values))

            else:

                result = "Unterschiedlich"

            getattr(self.build_ele, parameter).value = result

        # Mengenattribute
        for parameter, attr_id in self.QUANTITY_ATTRIBUTES.items():

            total = 0.0
            valid_count = 0

            for attributes in attribute_list:

                value = attributes.get(attr_id)

                if value is None:
                    continue

                try:

                    number = float(str(value).replace(",", "."))

                    if math.isfinite(number):

                        total += number
                        valid_count += 1

                except (ValueError, TypeError):

                    continue

            if not valid_count:

                result = "-"

            else:

                result = f"{total:.3f}"

                # Auf fehlende Mengenattribute hinweisen
                if valid_count < len(attribute_list):

                    result += (
                        f" ({valid_count}/{len(attribute_list)})"
                    )

            getattr(self.build_ele, parameter).value = result

        self.highlight_elements()


    # ========================================================
    # Darstellung
    # ========================================================

    def highlight_elements(self):

        IFWInput.HighlightService.CancelAllHighlightedElements()

        adapters = ElementAdapter.BaseElementAdapterList()

        for element in self.elements.values():

            adapters.append(element)

        if self.elements:

            IFWInput.HighlightService.HighlightElements(
                adapters,
                6,
                True
            )

    def is_container(self, element):
        return element.GetElementAdapterType().IsTypeGroup(
            ElementAdapter.ElementAdapterTypeGroup.eHYPERELEMENT_GROUP
        )


    def update_palette(self):

        if self.exec_palette_update is not None:

            self.exec_palette_update(
                ExecPaletteUpdateState.UPDATE
            )


    def on_cancel_function(self):

        self.stop_selection()

        IFWInput.HighlightService.CancelAllHighlightedElements()

        return OnCancelFunctionResult.CANCEL_INPUT


    def execute(self):

        return CreateElementResult()