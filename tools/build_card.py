import os
import json
BG = "#212225"
S = "config.alarm"
SF = "(((attr(config.alarm, 'clock') ?? '') == '' ? 'none' : attr(config.alarm, 'clock')) == 'albert' ? '' : '_' + ((attr(config.alarm, 'clock') ?? '') == '' ? 'none' : attr(config.alarm, 'clock')))"
MENU_ON = "state('input_boolean.ks_alarm_menue' + %s) == 'on'" % SF
MENU_OFF = "state('input_boolean.ks_alarm_menue' + %s) != 'on'" % SF
NEXT = "state('sensor.schlafzimmer_alarm_clock_' + ((attr(config.alarm, 'clock') ?? '') == '' ? 'none' : attr(config.alarm, 'clock')) + '_next_alarm')"
KEY = "(state('input_select.ks_alarm_id' + %s) ?? '') + '|' + (state('input_text.ks_wecker_datum' + %s) ?? '')" % (SF, SF)
MK = "attr(%s, 'marks')[al.id]" % S

def act(name, **data):
    d = {"clock": "=((attr(config.alarm, 'clock') ?? '') == '' ? 'none' : attr(config.alarm, 'clock'))"}; d.update(data)
    return {"action": "perform-action", "perform_action": name, "data": d}

def strike(width_expr, color):
    return {"type": "box", "height": 2, "width": width_expr, "fill": color, "align": "center"}

# ---- list on the left
def open_menu():
    return act("script.ks_alarm_bearbeiten", id="=rw.id", menue=True, datum="=rw.d")
sepline = {"type": "box", "height": 1, "fill": "rgba(255,255,255,0.18)", "visible": "=rw.sep"}
def tstack(size, w):
    return {"type": "stack", "width": w, "height": size + 8, "children": [
        {"type": "text", "text": "=rw.v", "size": size, "color": "=rw.c"},
        {"type": "box", "height": 2, "fill": "=rw.c", "visible": "=rw.s", "position": {"left": 0, "top": (size + 8) // 2}, "width": w}]}
grouped = {"type": "column", "gap": 0, "tap": open_menu(), "children": [
    sepline,
    {"type": "text", "text": "=rw.hdr ? rw.wd : ''", "size": 15, "color": "skin.muted"},
    tstack(22, 62)]}
line = {"type": "row", "gap": 6, "tap": open_menu(), "children": [
    {"type": "text", "text": "=rw.hdr ? rw.wd : ''", "size": 13, "color": "skin.muted", "width": 22},
    tstack(22, 62)]}
ROWS = "=(attr(%s, 'rows') ?? [])" % S
left_list = {"type": "box", "width": 100, "child": {"type": "repeat", "items": ROWS, "as": "rw", "gap": 6, "template": line}}

# ---- header
header = {"type": "row", "align": "start", "children": [
    {"type": "spacer", "size": 8},
    {"type": "row", "width": 84, "gap": 4, "align": "center", "visible": "=(state('sensor.schlafzimmer_alarm_clock_' + ((attr(config.alarm, 'clock') ?? '') == '' ? 'none' : attr(config.alarm, 'clock')) + '_alarm_snoozed_until') ?? 'unknown') != 'unknown' && (state('sensor.schlafzimmer_alarm_clock_' + ((attr(config.alarm, 'clock') ?? '') == '' ? 'none' : attr(config.alarm, 'clock')) + '_alarm_snoozed_until') ?? 'unknown') != 'unavailable'", "children": [
        {"type": "icon", "icon": "mdi:alarm-snooze", "size": 22, "color": "#f2a93b"},
        {"type": "text", "size": 20, "color": "#f2a93b", "text": "=time(state('sensor.schlafzimmer_alarm_clock_' + ((attr(config.alarm, 'clock') ?? '') == '' ? 'none' : attr(config.alarm, 'clock')) + '_alarm_snoozed_until'))"}]},
    {"type": "text", "flex": 1, "align": "center", "size": 21, "color": "skin.text", "text": "=date(now.iso, 'EEEE, dd. MMMM')"},
    {"type": "row", "width": 84, "justify": "end", "gap": 4, "align": "center", "tap": {"action": "perform-action", "perform_action": "input_boolean.turn_on", "data": {"entity_id": "='input_boolean.ks_wetter_popup' + " + SF}}, "children": [
        {"type": "icon", "icon": "=entity.icon ?? 'mdi:weather-cloudy'", "size": 24, "color": "#9db4cc", "visible": "=entity != null"},
        {"type": "text", "size": 22, "text": "=entity.attributes.temperature != null ? round(entity.attributes.temperature) + '°' : ''"}]},
    {"type": "spacer", "size": 8}]}

timebox = {"type": "box", "flex": 1, "align": "center", "tap": act("script.ks_alarm_bearbeiten", id="new"),
           "child": {"type": "text", "size": 96, "weight": "medium", "align": "center",
                     "text": "=pad(now.hour, 2) + ':' + pad(now.minute, 2)"}}

# ---- pills
COL = "=al.on ? (len(al.days) > 0 ? '#4cc38a' : '#5aa9e6') : skin.muted"
RCOL = "=al.on ? (%s.ring != '' ? %s.ring : (len(al.days) > 0 ? '#4cc38a' : '#5aa9e6')) : skin.muted" % (MK, MK)
pill_box = {"type": "box", "width": 150, "height": 76, "radius": 46, "position": {"left": 0, "top": 10},
    "border_width": "=al.on ? 1.5 : 0",
    "border": "=al.on ? (len(al.days) > 0 ? '#4cc38a' : '#5aa9e6') : 'transparent'",
    "fill": "=al.on ? alpha(len(al.days) > 0 ? '#4cc38a' : '#5aa9e6', 0.15) : '#2c2c2c'",
    "tap": act("script.ks_alarm_umschalten", id="=al.id", on="=al.on ? false : true"),
    "hold": act("script.ks_alarm_bearbeiten", id="=al.id"),
    "child": {"type": "column", "justify": "center", "align": "center", "gap": 2, "children": [
        {"type": "row", "justify": "center", "align": "center", "gap": 3, "children": [
            {"type": "icon", "icon": "mdi:repeat", "size": 20, "color": COL, "visible": "=len(al.days) > 0"},
            {"type": "text", "text": "=" + MK + ".time", "size": 28, "color": COL, "align": "center"}]},
        {"type": "text", "text": "=" + MK + ".label", "size": 15, "color": COL, "align": "center", "max_lines": 1}]}}
ring = {"type": "path", "d": "M0.75 38 A37.25 37.25 0 0 1 38 0.75 L112 0.75 A37.25 37.25 0 0 1 149.25 38",
        "view_box": [150, 76], "width": 150, "height": 76, "stroke": "=" + MK + ".ring", "stroke_width": 2.5,
        "visible": "=%s.ring != ''" % MK, "position": {"left": 0, "top": 10}}
xmark = {"type": "box", "width": 22, "height": 22, "radius": 11, "fill": BG, "align": "center",
         "visible": "=%s.skip && %s.n < 2" % (MK, MK), "position": {"top": 0, "left": 64},
         "child": {"type": "icon", "icon": "mdi:close-thick", "size": 18, "color": "=" + MK + ".ring"}}
nmark = {"type": "box", "width": 26, "height": 22, "radius": 11, "fill": BG, "align": "center",
         "visible": "=%s.skip && %s.n >= 2" % (MK, MK), "position": {"top": 0, "left": 62},
         "child": {"type": "text", "text": "=%s.n + '×'" % MK, "size": 15, "weight": "bold", "color": "=" + MK + ".ring"}}
pill = {"type": "stack", "width": 150, "height": 86, "children": [pill_box, ring, xmark, nmark]}
pills = {"type": "row", "justify": "center", "children": [
    {"type": "repeat", "items": "=(attr(%s, 'alarms') ?? [])" % S, "as": "al", "direction": "row", "gap": 14, "template": pill}]}

main = {"type": "stack", "visible": "=" + MENU_OFF + " && state('input_boolean.ks_alarm_editor' + " + SF + ") != 'on'", "children": [
    {"type": "column", "fill": True, "gap": 0, "children": [header,
        {"type": "row", "flex": 1, "children": [
            {"type": "spacer", "size": 6}, left_list, timebox, {"type": "spacer", "size": 90}]},
        pills, {"type": "spacer", "size": 10}]}]}

# ---- menu
BTN_COL = "=rw.k == 'g' ? '#4cc38a' : (rw.k == 'r' ? '#ee7770' : '#f2f2f2')"
button = {"type": "box", "width": "=len(m.buttons) > 2 ? 150 : 228", "height": 84, "radius": 18,
    "fill": "=rw.k == 'g' ? 'rgba(76,195,138,0.14)' : 'rgba(255,255,255,0.09)'",
    "border_width": 2, "border": "=rw.k == 'g' ? '#4cc38a' : 'transparent'",
    "tap": act("script.ks_alarm_menue_aktion", aktion="=rw.a"),
    "child": {"type": "row", "justify": "center", "align": "center", "gap": 6, "children": [
        {"type": "icon", "icon": "=rw.i", "size": 24, "color": BTN_COL},
        {"type": "text", "text": "=rw.t", "size": 20, "color": BTN_COL}]}}
menu_body = {"type": "column", "fill": True, "children": [
    {"type": "column", "gap": 0, "children": [
        {"type": "row", "align": "center", "children": [
            {"type": "text", "text": "=m.name", "size": 26, "color": "#d6d6d6", "flex": 1},
            {"type": "box", "width": 44, "height": 44, "radius": 22, "fill": "rgba(255,255,255,0.09)", "align": "center",
             "tap": act("script.ks_alarm_menue_aktion", aktion="schliessen"),
             "child": {"type": "icon", "icon": "mdi:close", "size": 24, "color": "#aaaaaa"}}]},
        {"type": "row", "align": "center", "children": [
            {"type": "stack", "children": [
                {"type": "text", "text": "=m.zeit", "size": 84, "weight": "light", "color": "=m.farbe"},
                {"type": "box", "height": 4, "fill": "=m.farbe", "visible": "=m.skip", "width": 190, "position": {"left": 0, "top": 52}}]},
            {"type": "text", "text": "=m.datum", "size": 42, "weight": "light", "color": "#d6d6d6", "flex": 1, "align": "end"}]},
        {"type": "text", "text": "=m.status", "size": 17, "color": "=m.sc"}]},
    {"type": "spacer", "flex": 1},
    {"type": "repeat", "items": "=m.buttons", "as": "rw", "direction": "row", "gap": 14, "template": button}]}
menu = {"type": "box", "visible": "=" + MENU_ON, "padding": 14,
        "child": {"type": "repeat", "items": "=(attr(%s, 'menus')[%s] != null ? [attr(%s, 'menus')[%s]] : [])" % (S, KEY, S, KEY),
                  "as": "m", "template": menu_body}}


ED_ON = "state('input_boolean.ks_alarm_editor' + %s) == 'on'" % SF
ED_OFF = "state('input_boolean.ks_alarm_editor' + %s) != 'on'" % SF
Q_ON = "state('input_boolean.ks_alarm_loeschen_frage' + %s) == 'on'" % SF
AID = "state('input_select.ks_alarm_id' + %s)" % SF
EM = "attr(%s, 'marks')[%s]" % (S, AID)
def ent(dom, name): return "'%s.%s' + %s" % (dom, name, SF)
def toggle_tap(name):
    return {"action": "perform-action", "perform_action": "input_boolean.toggle", "data": {"entity_id": "=" + ent("input_boolean", name)}}
def turn(onoff, name):
    return {"action": "perform-action", "perform_action": "input_boolean.turn_" + onoff, "data": {"entity_id": "=" + ent("input_boolean", name)}}
def stepper(feld, delta, icon):
    return {"type": "box", "width": 46, "height": 46, "radius": 23, "fill": "rgba(255,255,255,0.09)", "align": "center",
            "tap": act("script.ks_alarm_schritt", feld=feld, delta=delta),
            "child": {"type": "icon", "icon": icon, "size": 26, "color": "#f2f2f2"}}
def num(entity):
    return {"type": "text", "text": "=state(%s)" % ent("input_select", entity), "size": 62, "weight": "light", "color": "#f2f2f2", "align": "center"}
time_row = {"type": "row", "justify": "center", "align": "center", "gap": 8, "children": [
    stepper("stunde", -1, "mdi:minus"), num("ks_alarm_stunde"), stepper("stunde", 1, "mdi:plus"),
    {"type": "spacer", "size": 18},
    stepper("minute", -1, "mdi:minus"), num("ks_alarm_minute"), stepper("minute", 1, "mdi:plus")]}
def daychip(lbl, n):
    on = "state('input_boolean.ks_alarm_tag_%d' + %s) == 'on'" % (n, SF)
    return {"type": "box", "width": 62, "height": 36, "radius": 12, "align": "center",
            "fill": "=%s ? 'rgba(76,195,138,0.22)' : 'rgba(255,255,255,0.09)'" % on,
            "border_width": 1.5, "border": "=%s ? '#4cc38a' : 'transparent'" % on,
            "tap": toggle_tap("ks_alarm_tag_%d" % n),
            "child": {"type": "text", "text": lbl, "size": 18, "color": "=%s ? '#4cc38a' : '#f2f2f2'" % on, "align": "center"}}
days_row = {"type": "row", "justify": "center", "gap": 6, "children": [daychip(l, n) for l, n in [("Mo",1),("Di",2),("Mi",3),("Do",4),("Fr",5),("Sa",6),("So",0)]]}
ANYDAY = " || ".join("state('input_boolean.ks_alarm_tag_%d' + %s) == 'on'" % (i, SF) for i in range(7))
def pill_btn(icon, text, tap, color="#f2f2f2", fill="rgba(255,255,255,0.09)", border="transparent", width=150, visible=None):
    d = {"type": "box", "width": width, "height": 44, "radius": 14, "fill": fill, "border_width": 1.5, "border": border, "tap": tap,
         "child": {"type": "row", "justify": "center", "align": "center", "gap": 6, "children": [
             {"type": "icon", "icon": icon, "size": 22, "color": color}, {"type": "text", "text": text, "size": 17, "color": color}]}}
    if visible: d["visible"] = "=" + visible
    return d
FH = "state(%s) == 'on'" % ent("input_boolean", "ks_alarm_feiertag")
options_row = {"type": "row", "justify": "center", "gap": 10, "children": [
    pill_btn("mdi:calendar-star", "An Feiertagen aus", toggle_tap("ks_alarm_feiertag"), color="=%s ? '#4cc38a' : '#f2f2f2'" % FH,
             fill="=%s ? 'rgba(76,195,138,0.18)' : 'rgba(255,255,255,0.09)'" % FH, border="=%s ? '#4cc38a' : 'transparent'" % FH, width=190, visible=ANYDAY),
    pill_btn("mdi:calendar-remove", "Einmal", act("script.ks_alarm_aktion"), width=120, visible=EM + ".repeat"),
    pill_btn("mdi:alarm-snooze", "='' + (attr(%s, 'snooze_minutes') ?? '–') + ' min'" % S, act("script.ks_alarm_schlummer_dauer", aktion="oeffnen"), width=130)]}
header_ed = {"type": "row", "align": "center", "gap": 8, "children": [
    {"type": "text", "text": "=state(%s)" % ent("input_text", "ks_wecker_name"), "size": 22, "color": "#d6d6d6", "flex": 1},
    {"type": "box", "width": 40, "height": 40, "radius": 20, "fill": "rgba(255,255,255,0.09)", "align": "center",
     "tap": turn("off", "ks_alarm_editor"), "child": {"type": "icon", "icon": "mdi:close", "size": 24, "color": "#aaaaaa"}}]}
actions_row = {"type": "row", "justify": "center", "gap": 10, "children": [
    pill_btn("mdi:delete-outline", "Löschen", turn("on", "ks_alarm_loeschen_frage"), color="#ee7770", width=130, visible=AID + " != 'new'"),
    pill_btn("=%s ? 'mdi:pause' : 'mdi:alarm-check'" % (EM + ".on"), "=%s ? 'Pausieren' : 'Aktivieren'" % (EM + ".on"),
             act("script.ks_alarm_speichern", **{"on": "=%s ? false : true" % (EM + ".on")}), width=170, visible=AID + " != 'new'"),
    pill_btn("mdi:content-save", "Speichern", act("script.ks_alarm_speichern"), color="#4cc38a", fill="rgba(76,195,138,0.18)", border="#4cc38a", width=170)]}
editor = {"type": "box", "visible": "=" + ED_ON, "padding": 8, "child": {"type": "column", "fill": True, "gap": 4, "children": [
    header_ed, time_row, days_row, options_row, {"type": "spacer", "flex": 1}, actions_row]}}
quest = {"type": "box", "visible": "=" + Q_ON, "fill": "rgba(0,0,0,0.88)", "align": "center", "child": {"type": "column", "justify": "center", "align": "center", "gap": 18, "children": [
    {"type": "text", "text": "Wecker löschen?", "size": 30, "color": "#f2f2f2", "align": "center"},
    {"type": "row", "justify": "center", "gap": 16, "children": [
        pill_btn("mdi:close", "Nein", turn("off", "ks_alarm_loeschen_frage"), width=150),
        pill_btn("mdi:delete", "Ja, löschen", act("script.ks_alarm_loeschen"), color="#ee7770", fill="rgba(229,83,75,0.2)", border="#e5534b", width=190)]}]}}


SN_ON = "state('input_boolean.ks_alarm_schlummer_dauer' + %s) == 'on'" % SF
EI_ON = "state('input_boolean.ks_alarm_einmal' + %s) == 'on'" % SF
BG = "#212225"
SNM = "state(%s)" % ent("input_select", "ks_alarm_schlummer_minuten")
def sn_step(akt, icon):
    return {"type": "box", "width": 76, "height": 76, "radius": 20, "fill": "rgba(255,255,255,0.09)", "align": "center",
            "tap": act("script.ks_alarm_schlummer_dauer", aktion=akt),
            "child": {"type": "icon", "icon": icon, "size": 36, "color": "#f2f2f2"}}
snooze_ov = {"type": "box", "visible": "=" + SN_ON, "fill": BG, "padding": 10, "child": {"type": "column", "fill": True, "gap": 6, "children": [
    {"type": "row", "align": "center", "children": [
        {"type": "text", "text": "Schlummerdauer", "size": 24, "color": "#d6d6d6", "flex": 1},
        {"type": "box", "width": 40, "height": 40, "radius": 20, "fill": "rgba(255,255,255,0.09)", "align": "center",
         "tap": act("script.ks_alarm_schlummer_dauer", aktion="schliessen"), "child": {"type": "icon", "icon": "mdi:close", "size": 24, "color": "#aaaaaa"}}]},
    {"type": "row", "justify": "center", "align": "center", "gap": 26, "children": [
        sn_step("minus", "mdi:minus"),
        {"type": "text", "text": "=" + SNM + " + ' min'", "size": 64, "weight": "light", "color": "#4cc38a", "align": "center"},
        sn_step("plus", "mdi:plus")]},
    {"type": "text", "text": "Gilt für alle Wecker dieser Uhr", "size": 15, "color": "#a9a9a9", "align": "center"},
    {"type": "spacer", "flex": 1},
    {"type": "row", "justify": "center", "children": [
        pill_btn("mdi:content-save", "Speichern", act("script.ks_alarm_schlummer_dauer", aktion="speichern"), color="#4cc38a", fill="rgba(76,195,138,0.18)", border="#4cc38a", width=240)]}]}}
einmal_ov = {"type": "box", "visible": "=" + EI_ON, "fill": BG, "padding": 8, "child": {"type": "column", "fill": True, "gap": 4, "children": [
    {"type": "row", "align": "center", "children": [
        {"type": "column", "flex": 1, "gap": 0, "children": [
            {"type": "text", "text": "Einmalig ändern", "size": 22, "color": "#d6d6d6"},
            {"type": "text", "text": "='sonst ' + (%s).time" % EM, "size": 15, "color": "#a9a9a9"}]},
        {"type": "box", "width": 40, "height": 40, "radius": 20, "fill": "rgba(255,255,255,0.09)", "align": "center",
         "tap": turn("off", "ks_alarm_einmal"), "child": {"type": "icon", "icon": "mdi:close", "size": 24, "color": "#aaaaaa"}}]},
    time_row, {"type": "spacer", "flex": 1},
    {"type": "row", "justify": "center", "children": [
        pill_btn("mdi:content-save", "Speichern", act("script.ks_alarm_einmal_speichern"), color="#4cc38a", fill="rgba(76,195,138,0.18)", border="#4cc38a", width=240)]}]}}

WS = "'sensor.wecker_wetter'"
def wic(c):
    m = {"clear-night":"night","cloudy":"cloudy","fog":"fog","hail":"hail","lightning":"lightning","lightning-rainy":"lightning-rainy","partlycloudy":"partly-cloudy","pouring":"pouring","rainy":"rainy","snowy":"snowy","snowy-rainy":"snowy-rainy","sunny":"sunny","windy":"windy"}
    e = "'mdi:weather-cloudy'"
    for k, v in m.items():
        e = "(%s == '%s' ? 'mdi:weather-%s' : %s)" % (c, k, v, e)
    return "=" + e
wcell = {"type": "box", "width": 118, "height": 150, "radius": 16, "fill": "rgba(255,255,255,0.06)", "padding": 6, "child": {"type": "column", "gap": 4, "align": "center", "children": [
    {"type": "text", "text": "=wc.n", "size": 17, "color": "#a9a9a9", "align": "center"},
    {"type": "icon", "icon": wic("wc.c"), "size": 40, "color": "#9db4cc"},
    {"type": "text", "text": "=wc.lo == wc.hi ? wc.hi + '\u00b0' : wc.lo + '\u00b0 / ' + wc.hi + '\u00b0'", "size": 24, "weight": "light", "align": "center"},
    {"type": "text", "text": "=wc.p ? 'Regen ' + wc.p + ' %' : ''", "size": 15, "color": "#7fb2e5", "align": "center"}]}}
wetter_ov = {"type": "box", "visible": "=state('input_boolean.ks_wetter_popup' + %s) == 'on'" % SF, "fill": BG, "padding": 8,
  "tap": {"action": "perform-action", "perform_action": "input_boolean.turn_off", "data": {"entity_id": "='input_boolean.ks_wetter_popup' + " + SF}},
  "child": {"type": "column", "fill": True, "gap": 10, "children": [
    {"type": "row", "align": "center", "children": [
        {"type": "icon", "icon": "=entity.icon ?? 'mdi:weather-cloudy'", "size": 34, "color": "#9db4cc"},
        {"type": "text", "text": "=' ' + round(attr(%s, 'temperature')) + '\u00b0   ' + round(attr(%s, 'low')) + '\u00b0 / ' + round(attr(%s, 'high')) + '\u00b0'" % (WS, WS, WS), "size": 30, "weight": "light", "flex": 1},
        {"type": "box", "width": 40, "height": 40, "radius": 20, "fill": "rgba(255,255,255,0.09)", "align": "center",
         "child": {"type": "icon", "icon": "mdi:close", "size": 24, "color": "#aaaaaa"}}]},
    {"type": "row", "gap": 6, "children": [
        {"type": "repeat", "direction": "row", "items": "=attr(%s, 'day') ?? []" % WS, "as": "wc", "gap": 4, "template": wcell}]},
    {"type": "spacer", "flex": 1}]}}
root = {"type": "stack", "tap": {"action": "none"}, "children": [main, menu, editor, einmal_ov, snooze_ov, quest, wetter_ov]}

def ring_close(n):
    if isinstance(n, dict):
        ch = n.get("child")
        if n.get("type") == "box" and isinstance(ch, dict) and ch.get("icon") == "mdi:close":
            n["border_width"] = 2; n["border"] = "#9a9a9a"; ch["color"] = "#f2f2f2"; ch["size"] = 26
        for v in n.values(): ring_close(v)
    elif isinstance(n, list):
        for v in n: ring_close(v)
ring_close(root)
inner = root
root = {"type": "row", "tap": {"action": "none"}, "children": [
    {"type": "spacer", "size": 16},
    {"type": "column", "flex": 1, "children": [{"type": "spacer", "size": 6}, dict(inner, flex=1), {"type": "spacer", "size": 6}]},
    {"type": "spacer", "size": 16}]}
json.dump(root, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "cards", "alarm-clock.json"), "w"), separators=(",", ":"), ensure_ascii=False)
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "cards", "alarm-clock.json"), "a").write("\n")
