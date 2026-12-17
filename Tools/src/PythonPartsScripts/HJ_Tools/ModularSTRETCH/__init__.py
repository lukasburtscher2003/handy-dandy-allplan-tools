"""ModularSTRETCH – Einstieg für den Allplan-Loader."""
from CreateElementResult import CreateElementResult
from .interaction import ModularStretch

def check_allplan_version(build_ele, version):
    return float(version) >= 2027

def create_preview(build_ele, doc):
    return CreateElementResult([])

def create_interactor(coord_input, pyp_path, global_str_table_service,
                      build_ele_list, build_ele_composite, control_props_list,
                      modify_uuid_list):
    return ModularStretch(coord_input, build_ele_list, build_ele_composite, control_props_list)
