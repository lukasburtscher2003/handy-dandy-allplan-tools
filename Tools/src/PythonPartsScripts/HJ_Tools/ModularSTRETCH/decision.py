"""Windows-Dialog mit eigenen Schaltflächen. Abbruch lässt die Vorschau offen."""
import ctypes as c

I, U, P, S = c.c_int32, c.c_uint32, c.c_void_p, c.c_wchar_p

class Button(c.Structure):
    _pack_ = 1
    _fields_ = [('id', I), ('label', S)]

class Config(c.Structure):
    _pack_ = 1
    _fields_ = [
        ('size', U), ('parent', P), ('instance', P), ('flags', U), ('common', U),
        ('title', S), ('icon', P), ('question', S), ('body', S),
        ('count', U), ('buttons', c.POINTER(Button)), ('default', I),
        ('radio_count', U), ('radios', P), ('default_radio', I),
        ('verification', S), ('expanded', S), ('more', S), ('less', S),
        ('footer_icon', P), ('footer', S), ('callback', P), ('data', P), ('width', U)
    ]

def ask():
    user = c.WinDLL("user32")
    user.GetActiveWindow.restype = P
    parent = user.GetActiveWindow()
    text = "Die Änderungen sind noch nicht übernommen."
    try:
        dialog = c.WinDLL("comctl32").TaskDialogIndirect
        dialog.argtypes = [c.POINTER(Config), c.POINTER(I), P, P]
        dialog.restype = I
        buttons = (Button*2)(Button(101, "Übernehmen"), Button(102, "Ignorieren"))
        cfg = Config(size=c.sizeof(Config), parent=parent, flags=0x1008,
                     title="ModularSTRETCH", icon=0xffff, question=text,
                     body="Mit „Ignorieren“ gehen die Änderungen an dieser Fläche verloren.",
                     count=2, buttons=buttons, default=101)
        result = I()
        if dialog(c.byref(cfg), c.byref(result), None, None) == 0:
            return {101:"apply", 102:"discard"}.get(result.value, "stay")
    except (AttributeError, OSError):
        pass
    user.MessageBoxW.argtypes = [P,S,S,U]
    choice = user.MessageBoxW(parent, text+"\n\nJa = Übernehmen\nNein = Ignorieren",
                              "ModularSTRETCH", 0x34)
    return {6:"apply",7:"discard"}.get(choice,"stay")
