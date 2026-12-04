#!/usr/bin/env python3
"""Generates the simplified procedural cockpit panel layouts (panels/*.json).

Layouts are drawn from general public knowledge of light-aircraft panels, for reference only:
no textures, photos or third-party models are copied. Labels are generic (no manufacturer names).

Coordinates (metres): x right, y up, panel face plane z = 0, the pilot looks along -z (so things that
stick out towards the pilot, like the yoke or the pedestal, have positive z). x = 0 is the cabin centreline;
the left seat pilot sits at about x = -0.32.

Usage: python3 tools/gen_panels.py [out_dir ...]   (default: ./panels)
"""
import json, os, sys

REFERENCE = "Layout from public panel photos for reference only; no textures copied. Not affiliated with or endorsed by any aircraft manufacturer."

def c(id, kind, label, x, y, z=0.0, w=0.05, h=0.05, d=0.02, **extra):
    o = {"id": id, "kind": kind, "label": label, "x": round(x, 3), "y": round(y, 3), "z": round(z, 3),
         "w": round(w, 3), "h": round(h, 3), "d": round(d, 3)}
    o.update(extra)
    return o

G = 0.082  # round gauge size

# ---------------------------------------------------------------- shared pieces

def six_pack(cx=-0.32, top=0.07, step=0.10, with_tc=True):
    s = [
        c("asi", "gauge", "Airspeed", cx - step, top, w=G, h=G),
        c("ai", "gauge", "Attitude", cx, top, w=G, h=G),
        c("alt", "gauge", "Altimeter", cx + step, top, w=G, h=G),
        c("hsi", "gauge", "Heading indicator", cx, top - step, w=G, h=G),
        c("vsi", "gauge", "Vertical speed", cx + step, top - step, w=G, h=G),
    ]
    if with_tc:
        s.append(c("tc", "gauge", "Turn coordinator", cx - step, top - step, w=G, h=G))
    return s

def cabin(seat_x=-0.32, side_x=-0.78):
    """Things around the pilot that checklists mention (doors, seats, belts, pedals, extinguisher)."""
    return [
        c("doors", "handle", "Door latch", side_x, 0.02, 0.45, w=0.03, h=0.12, d=0.04),
        c("windows", "handle", "Window latch", side_x, 0.24, 0.45, w=0.03, h=0.08, d=0.03),
        c("belts", "handle", "Seat belt and harness", seat_x - 0.20, -0.25, 0.85, w=0.06, h=0.20, d=0.03),
        c("seats", "placard", "Seat and seat lock", seat_x, -0.55, 0.85, w=0.40, h=0.08, d=0.40),
        c("rudderPedals", "pedal", "Rudder pedals", seat_x, -0.62, 0.30, w=0.30, h=0.06, d=0.10),
        c("brakes", "pedal", "Toe brakes", seat_x, -0.52, 0.27, w=0.30, h=0.05, d=0.04),
        c("fireExtinguisher", "handle", "Fire extinguisher", seat_x - 0.30, -0.55, 0.70, w=0.07, h=0.18, d=0.07, color="red"),
    ]

def yoke(x=-0.32, y=-0.04, z=0.26):
    return [c("yoke", "yoke", "Control wheel", x, y, z, w=0.30, h=0.14, d=0.04)]

def radio_stack(x=0.02, top=0.17, ids=("audioPanel", "com", "nav", "gps", "transponder", "autopilot"), w=0.16, h=0.034, gap=0.044):
    labels = {"audioPanel": "Audio panel", "com": "Com radio", "nav": "Nav radio", "gps": "GPS navigator",
              "transponder": "Transponder", "autopilot": "Autopilot"}
    return [c(i, "screen" if i in ("gps",) else "button", labels[i], x, top - n * gap, w=w, h=h, d=0.015)
            for n, i in enumerate(ids)]

def switch_row(ids, x0, y, step=0.035):
    labels = {"master": "Battery master", "alternator": "Alternator", "avionics": "Avionics master",
              "fuelPump": "Fuel pump", "beacon": "Beacon", "landingLight": "Landing light", "taxiLight": "Taxi light",
              "navLights": "Nav lights", "strobe": "Strobes", "pitotHeat": "Pitot heat", "panelLights": "Panel lights"}
    out = []
    for n, i in enumerate(ids):
        out.append(c(i, "knob" if i == "panelLights" else "switch", labels[i], x0 + n * step, y, w=0.022, h=0.04, d=0.015,
                     color="red" if i in ("master", "alternator") else "white"))
    return out

# region on a screen (PFD/MFD); "parent" marks a deliberate overlap with that screen
def region(id, label, parent, x, y, w, h):
    return c(id, "screen", label, x, y, 0.004, w=w, h=h, d=0.002, parent=parent)

def board(id, x, y, w, h, z=0.0, tilt=0, color="#2B2B2B"):
    return {"id": id, "x": x, "y": y, "w": w, "h": h, "z": z, "tilt": tilt, "color": color}

# ---------------------------------------------------------------- per-type panels

def trainer_steam(small=False, injected=True):
    """High-wing trainer, analogue six-pack. small = two-seat trainer (narrower)."""
    k = 0.85 if small else 1.0
    seat = -0.30 * k
    ctl = six_pack(cx=seat, top=0.07)
    # left column: engine cluster + vacuum/clock
    ex = seat - 0.24
    ctl += [
        c("clock", "gauge", "Clock", ex, 0.14, w=0.05, h=0.05),
        c("suction", "gauge", "Suction", ex, 0.08, w=0.05, h=0.05),
        c("fuelQty", "gauge", "Fuel quantity", ex, 0.02, w=0.06, h=0.04),
        c("oilTemp", "gauge", "Oil temperature", ex, -0.03, w=0.06, h=0.035),
        c("oilPress", "gauge", "Oil pressure", ex, -0.07, w=0.06, h=0.035),
        c("ammeter", "gauge", "Ammeter and volts", ex, -0.11, w=0.06, h=0.035),
        c("tach", "gauge", "Tachometer", seat + 0.05, -0.135, w=0.07, h=0.07),
        c("egt", "gauge", "Exhaust gas temperature", seat - 0.05, -0.135, w=0.05, h=0.05),
        c("annunciator", "light", "Annunciator panel", seat, 0.155, w=0.20, h=0.025, d=0.01),
    ]
    if not small:
        ctl += [c("cht", "gauge", "Cylinder head temperature", seat + 0.15, -0.135, w=0.05, h=0.05)]
    if injected:
        ctl += [c("fuelFlow", "gauge", "Fuel flow", seat + 0.15 if small else seat + 0.21, -0.135, w=0.05, h=0.05)]
    # key + switches, bottom left
    ctl += [
        c("mags", "knob", "Ignition switch", ex - 0.01, -0.165, w=0.045, h=0.045, d=0.03),
        c("starter", "knob", "Starter (key to START)", ex + 0.035, -0.165, w=0.02, h=0.02, d=0.01),
    ]
    sw = ["master", "alternator", "avionics"] + (["fuelPump"] if injected else []) + ["beacon", "landingLight", "taxiLight", "navLights", "strobe", "pitotHeat"]
    ctl += switch_row(sw, ex + 0.07, -0.20, step=0.032)
    ctl += [c("panelLights", "knob", "Panel lights dimmer", ex + 0.07 + len(sw) * 0.032 + 0.01, -0.20, w=0.025, h=0.025)]
    # centre: radios, power controls
    rx = 0.06 * k
    ctl += radio_stack(x=rx, top=0.16)
    ctl += [
        c("throttle", "lever", "Throttle", rx - 0.05, -0.15, 0.06, w=0.035, h=0.035, d=0.10, color="black"),
        c("mixture", "lever", "Mixture", rx + 0.04, -0.15, 0.06, w=0.035, h=0.035, d=0.10, color="red"),
    ]
    if not injected:
        ctl += [
            c("carbHeat", "knob", "Carburettor heat", rx - 0.11, -0.15, 0.04, w=0.03, h=0.03, d=0.06),
            c("primer", "knob", "Primer", ex + 0.06, -0.105, 0.03, w=0.022, h=0.022, d=0.05),
        ]
    # right of centre: flaps, heat, breakers
    fx = rx + 0.16
    ctl += [
        c("flaps", "lever", "Flap lever", fx, -0.10, 0.02, w=0.03, h=0.06, d=0.03, color="white"),
        c("flapIndicator", "light", "Flap position", fx, -0.03, w=0.03, h=0.06, d=0.005),
        c("cabinHeat", "knob", "Cabin heat", fx + 0.07, -0.17, 0.02, w=0.025, h=0.025, d=0.04),
        c("cabinAir", "knob", "Cabin air", fx + 0.11, -0.17, 0.02, w=0.025, h=0.025, d=0.04),
        c("defrost", "knob", "Defrost", fx + 0.15, -0.17, 0.02, w=0.025, h=0.025, d=0.04),
        c("circuitBreakers", "placard", "Circuit breakers", fx + 0.12, -0.21, w=0.26, h=0.03, d=0.01),
        c("hourMeter", "light", "Hour meter", fx + 0.18, 0.13, w=0.04, h=0.02, d=0.005),
        c("elt", "switch", "ELT remote switch", fx + 0.18, 0.08, w=0.03, h=0.03, d=0.01),
    ]
    # control lock hole by the pilot's yoke shaft, compass on the glareshield
    ctl += [
        c("controlLock", "placard", "Control lock", seat, -0.083, 0.01, w=0.04, h=0.015, d=0.01, color="red"),
        c("compass", "gauge", "Magnetic compass", 0.0, 0.31, 0.06, w=0.06, h=0.05, d=0.05),
    ]
    # pedestal: trim wheel, fuel selector, shutoff
    ctl += [
        c("trim", "wheel", "Elevator trim wheel", 0.0, -0.33, 0.14, w=0.03, h=0.12, d=0.12),
        c("fuelSelector", "handle", "Fuel selector", 0.0, -0.47, 0.22, w=0.10, h=0.03, d=0.06),
        c("fuelShutoff", "knob", "Fuel shutoff valve", 0.0, -0.55, 0.20, w=0.035, h=0.035, d=0.04, color="red"),
        c("parkingBrake", "handle", "Parking brake", seat - 0.12, -0.24, 0.04, w=0.05, h=0.02, d=0.05),
    ]
    ctl += yoke(seat, -0.02, 0.27)
    ctl += cabin(seat_x=seat, side_x=-0.70 * k)
    boards = [board("main", -0.04 * k, -0.02, 1.16 * k, 0.48),
              board("glareshield", -0.04 * k, 0.24, 1.16 * k, 0.04, z=0.06, tilt=-70, color="#1A1A1A"),
              board("pedestal", 0.0, -0.42, 0.18, 0.26, z=0.12, tilt=35)]
    return boards, ctl

def remove(ctl, *ids):
    return [x for x in ctl if x["id"] not in ids]

def c172s():
    b, ctl = trainer_steam(small=False, injected=True)
    ctl += [c("alternateAir", "knob", "Alternate air", 0.06 - 0.11, -0.15, 0.04, w=0.03, h=0.03, d=0.06),
            c("mfd", "screen", "Engine monitor display", 0.23, 0.14, w=0.10, h=0.07, d=0.01)]
    return dict(id="c172s", title="Four-seat high-wing trainer panel, analogue (simplified)", style="steam", boards=b, controls=ctl)

def c152():
    b, ctl = trainer_steam(small=True, injected=False)
    # two-seat trainer: no fuel selector, just an on/off valve; no avionics GPS stack beyond basics
    ctl = remove(ctl, "fuelSelector", "autopilot", "fuelFlow")
    return dict(id="c152", title="Two-seat high-wing trainer panel, analogue (simplified)", style="steam", boards=b, controls=ctl)

def c182t():
    seat = -0.32
    ctl = []
    # glass: PFD in front of the pilot, MFD centre
    ctl += [c("pfd", "screen", "Primary flight display", seat, 0.04, w=0.26, h=0.19, d=0.03),
            c("mfd", "screen", "Multi-function display", 0.04, 0.04, w=0.26, h=0.19, d=0.03)]
    # PFD regions
    ctl += [region("asi", "Airspeed tape", "pfd", seat - 0.09, 0.06, 0.03, 0.10),
            region("ai", "Attitude", "pfd", seat, 0.07, 0.12, 0.08),
            region("alt", "Altitude tape", "pfd", seat + 0.08, 0.06, 0.03, 0.10),
            region("vsi", "Vertical speed tape", "pfd", seat + 0.11, 0.06, 0.012, 0.08),
            region("hsi", "HSI", "pfd", seat, -0.02, 0.10, 0.05),
            region("tc", "Turn rate and slip", "pfd", seat, 0.12, 0.08, 0.012),
            region("annunciator", "Alerts window", "pfd", seat + 0.10, -0.035, 0.05, 0.03),
            region("com", "Com frequencies", "pfd", seat + 0.07, 0.125, 0.08, 0.015),
            region("nav", "Nav frequencies", "pfd", seat - 0.07, 0.125, 0.08, 0.015),
            region("transponder", "Transponder softkeys", "pfd", seat + 0.06, -0.07, 0.10, 0.012)]
    # MFD engine strip
    ex = 0.04 - 0.105
    eng = [("tach", "RPM"), ("manifoldPressure", "Manifold pressure"), ("fuelFlow", "Fuel flow"), ("oilPress", "Oil pressure"),
           ("oilTemp", "Oil temperature"), ("cht", "Cylinder head temperature"), ("egt", "Exhaust gas temperature"),
           ("fuelQty", "Fuel quantity"), ("ammeter", "Volts and amps")]
    for n, (i, l) in enumerate(eng):
        ctl.append(region(i, l, "mfd", ex, 0.115 - n * 0.019, 0.045, 0.016))
    ctl += [region("gps", "Map and flight plan", "mfd", 0.07, 0.04, 0.17, 0.14)]
    # standby instruments + audio + autopilot between screens
    ctl += [c("audioPanel", "button", "Audio panel", -0.145, 0.07, w=0.04, h=0.16, d=0.015),
            c("autopilot", "button", "Autopilot", 0.04, -0.085, w=0.20, h=0.03, d=0.015),
            c("asiStandby", "gauge", "Standby airspeed", 0.25, 0.10, w=0.06, h=0.06),
            c("aiStandby", "gauge", "Standby attitude", 0.25, 0.03, w=0.06, h=0.06),
            c("altStandby", "gauge", "Standby altimeter", 0.25, -0.04, w=0.06, h=0.06),
            c("annunciatorStby", "light", "Standby battery", 0.25, -0.09, w=0.05, h=0.02, d=0.005)]
    ctl = [x for x in ctl if x["id"] not in ("asiStandby", "aiStandby", "altStandby", "annunciatorStby")] + [
        c("clock", "light", "Clock and timer", 0.25, 0.15, w=0.05, h=0.02, d=0.005)]
    # switches bottom left
    ctl += [c("mags", "knob", "Ignition switch", -0.56, -0.16, w=0.045, h=0.045, d=0.03),
            c("starter", "knob", "Starter (key to START)", -0.525, -0.16, w=0.02, h=0.02, d=0.01)]
    sw = ["master", "alternator", "avionics", "fuelPump", "beacon", "landingLight", "taxiLight", "navLights", "strobe", "pitotHeat"]
    ctl += switch_row(sw, -0.49, -0.20, step=0.032)
    ctl += [c("panelLights", "knob", "Panel lights dimmer", -0.49 + len(sw) * 0.032 + 0.01, -0.20, w=0.025, h=0.025)]
    # power quadrant centre bottom
    qx = 0.04
    ctl += [c("throttle", "lever", "Throttle", qx - 0.07, -0.16, 0.06, w=0.035, h=0.035, d=0.10, color="black"),
            c("prop", "lever", "Propeller", qx, -0.16, 0.06, w=0.035, h=0.035, d=0.10, color="blue"),
            c("mixture", "lever", "Mixture", qx + 0.07, -0.16, 0.06, w=0.035, h=0.035, d=0.10, color="red"),
            c("alternateAir", "knob", "Alternate air", qx - 0.13, -0.16, 0.03, w=0.025, h=0.025, d=0.04),
            c("flaps", "lever", "Flap lever", qx + 0.17, -0.12, 0.02, w=0.03, h=0.06, d=0.03, color="white"),
            c("flapIndicator", "light", "Flap position", qx + 0.17, -0.055, w=0.03, h=0.04, d=0.005),
            c("cowlFlaps", "lever", "Cowl flaps", qx + 0.24, -0.20, 0.03, w=0.04, h=0.02, d=0.05),
            c("cabinHeat", "knob", "Cabin heat", qx + 0.30, -0.17, 0.02, w=0.025, h=0.025, d=0.04),
            c("cabinAir", "knob", "Cabin air", qx + 0.34, -0.17, 0.02, w=0.025, h=0.025, d=0.04),
            c("defrost", "knob", "Defrost", qx + 0.38, -0.17, 0.02, w=0.025, h=0.025, d=0.04),
            c("circuitBreakers", "placard", "Circuit breakers", -0.40, -0.25, w=0.30, h=0.03, d=0.01),
            c("hourMeter", "light", "Hour meter", 0.44, 0.13, w=0.04, h=0.02, d=0.005),
            c("elt", "switch", "ELT remote switch", 0.44, 0.08, w=0.03, h=0.03, d=0.01),
            c("controlLock", "placard", "Control lock", seat, -0.10, 0.01, w=0.04, h=0.015, d=0.01, color="red"),
            c("compass", "gauge", "Magnetic compass", 0.0, 0.31, 0.06, w=0.06, h=0.05, d=0.05),
            c("trim", "wheel", "Elevator trim wheel", 0.0, -0.33, 0.14, w=0.03, h=0.12, d=0.12),
            c("rudderTrim", "wheel", "Rudder trim wheel", 0.0, -0.42, 0.18, w=0.08, h=0.025, d=0.03),
            c("fuelSelector", "handle", "Fuel selector", 0.0, -0.48, 0.22, w=0.10, h=0.03, d=0.06),
            c("fuelShutoff", "knob", "Fuel shutoff valve", 0.0, -0.56, 0.20, w=0.035, h=0.035, d=0.04, color="red"),
            c("parkingBrake", "handle", "Parking brake", seat - 0.12, -0.25, 0.04, w=0.05, h=0.02, d=0.05)]
    ctl += yoke(seat, -0.02, 0.27)
    ctl += cabin(seat_x=seat, side_x=-0.72)
    boards = [board("main", -0.04, -0.03, 1.18, 0.50),
              board("glareshield", -0.04, 0.24, 1.18, 0.04, z=0.06, tilt=-70, color="#1A1A1A"),
              board("pedestal", 0.0, -0.43, 0.18, 0.28, z=0.12, tilt=35)]
    return dict(id="c182t", title="Four-seat high-wing glass panel, two screens (simplified)", style="g1000", boards=boards, controls=ctl)

def low_wing_steam(retract=False):
    """Low-wing four-seater: six-pack, quadrant in the centre, selector on the left side wall, flap handle between seats."""
    seat = -0.31
    ctl = six_pack(cx=seat, top=0.08)
    ex = seat - 0.25
    ctl += [
        c("clock", "gauge", "Clock", ex, 0.15, w=0.05, h=0.05),
        c("suction", "gauge", "Suction", ex, 0.09, w=0.05, h=0.05),
        c("tach", "gauge", "Tachometer", seat - 0.05, -0.125, w=0.07, h=0.07),
        c("annunciator", "light", "Annunciator panel", seat, 0.165, w=0.20, h=0.025, d=0.01),
        c("compass", "gauge", "Magnetic compass", 0.0, 0.31, 0.06, w=0.06, h=0.05, d=0.05),
    ]
    if retract:
        ctl += [c("manifoldPressure", "gauge", "Manifold pressure", seat + 0.05, -0.125, w=0.07, h=0.07),
                c("fuelFlow", "gauge", "Fuel flow", seat + 0.14, -0.125, w=0.05, h=0.05)]
    # right-side engine cluster (low-wing trainers carry it right of the radios)
    gx = 0.30
    eng = [("fuelQty", "Fuel quantity"), ("oilTemp", "Oil temperature"), ("oilPress", "Oil pressure"),
           ("egt", "Exhaust gas temperature"), ("cht", "Cylinder head temperature"), ("ammeter", "Ammeter and volts")]
    for n, (i, l) in enumerate(eng):
        ctl.append(c(i, "gauge", l, gx + (n % 2) * 0.07, 0.12 - (n // 2) * 0.055, w=0.06, h=0.045))
    # switches across the bottom left; key separate
    ctl += [c("mags", "knob", "Ignition switch", ex - 0.01, -0.06, w=0.045, h=0.045, d=0.03),
            c("starter", "knob", "Starter (key to START)", ex + 0.035, -0.06, w=0.02, h=0.02, d=0.01)]
    sw = ["master", "alternator", "avionics", "fuelPump", "beacon", "landingLight", "taxiLight", "navLights", "strobe", "pitotHeat"]
    ctl += switch_row(sw, ex - 0.02, -0.20, step=0.032)
    ctl += [c("panelLights", "knob", "Panel lights dimmer", ex - 0.02 + len(sw) * 0.032 + 0.01, -0.20, w=0.025, h=0.025)]
    ctl += [c("primer", "knob", "Primer", ex - 0.01, -0.12, 0.03, w=0.022, h=0.022, d=0.05)] if not retract else []
    rx = 0.08
    ctl += radio_stack(x=rx, top=0.17)
    # quadrant below the radios
    q = [("throttle", "Throttle", "black")] + ([("prop", "Propeller", "blue")] if retract else []) + [("mixture", "Mixture", "red")]
    for n, (i, l, col) in enumerate(q):
        ctl.append(c(i, "lever", l, rx - 0.06 + n * 0.06, -0.17, 0.06, w=0.03, h=0.03, d=0.12, color=col))
    if retract:
        ctl += [c("alternateAir", "lever", "Alternate air", rx + 0.14, -0.17, 0.05, w=0.025, h=0.025, d=0.06),
                c("gear", "lever", "Landing gear selector", 0.04 - 0.30, -0.02, 0.02, w=0.035, h=0.07, d=0.04),
                c("gearLights", "light", "Gear position lights", -0.26 + 0.05, -0.02, w=0.03, h=0.07, d=0.005),
                c("emergencyGear", "handle", "Emergency gear extension", -0.04, -0.27, 0.10, w=0.08, h=0.02, d=0.05, color="red")]
    else:
        ctl += [c("carbHeat", "lever", "Carburettor heat", rx + 0.14, -0.17, 0.05, w=0.025, h=0.025, d=0.06)]
    # move gear lever away from six pack column if it collides: put it left of the radio stack instead
    for x in ctl:
        if x["id"] == "gear":
            x["x"], x["y"] = -0.07, -0.06
        if x["id"] == "gearLights":
            x["x"], x["y"] = -0.07, 0.03
    ctl += [c("cabinHeat", "knob", "Cabin heat", 0.30, -0.12, 0.02, w=0.025, h=0.025, d=0.04),
            c("defrost", "knob", "Defrost", 0.34, -0.12, 0.02, w=0.025, h=0.025, d=0.04),
            c("cabinAir", "knob", "Cabin air", 0.38, -0.12, 0.02, w=0.025, h=0.025, d=0.04),
            c("circuitBreakers", "placard", "Circuit breakers", 0.38, -0.20, w=0.22, h=0.04, d=0.01),
            c("hourMeter", "light", "Hour meter", 0.44, -0.05, w=0.04, h=0.02, d=0.005),
            c("elt", "switch", "ELT remote switch", 0.44, 0.17, w=0.03, h=0.03, d=0.01),
            c("parkingBrake", "handle", "Parking brake", -0.18, -0.24, 0.05, w=0.06, h=0.02, d=0.05),
            # fuel selector on the left side wall by the pilot's knee
            c("fuelSelector", "handle", "Fuel selector (left side wall)", -0.66, -0.38, 0.35, w=0.03, h=0.10, d=0.10),
            # flap handle and trim wheel between the front seats
            c("flaps", "lever", "Flap handle (between seats)", 0.0, -0.45, 0.70, w=0.05, h=0.05, d=0.30, color="black"),
            c("flapIndicator", "light", "Flap position", 0.0, -0.40, 0.88, w=0.05, h=0.02, d=0.03),
            c("trim", "wheel", "Elevator trim wheel (between seats)", 0.0, -0.45, 0.45, w=0.03, h=0.12, d=0.12),
            c("controlLock", "placard", "Control lock (if fitted)", seat, -0.075, 0.01, w=0.04, h=0.015, d=0.01, color="red")]
    ctl += yoke(seat, -0.02, 0.26)
    ctl += cabin(seat_x=seat, side_x=-0.70)
    boards = [board("main", 0.0, -0.02, 1.16, 0.48),
              board("glareshield", 0.0, 0.25, 1.16, 0.04, z=0.06, tilt=-70, color="#1A1A1A"),
              board("console", 0.0, -0.45, 0.20, 0.08, z=0.65, tilt=90, color="#222222")]
    return boards, ctl

def pa28():
    b, ctl = low_wing_steam(retract=False)
    return dict(id="pa28", title="Four-seat low-wing trainer panel, analogue (simplified)", style="steam", boards=b, controls=ctl)

def pa28r():
    b, ctl = low_wing_steam(retract=True)
    return dict(id="pa28r", title="Four-seat low-wing retractable panel, analogue (simplified)", style="steam", boards=b, controls=ctl)

def pa44():
    seat = -0.31
    ctl = six_pack(cx=seat, top=0.08)
    ex = seat - 0.25
    ctl += [c("clock", "gauge", "Clock", ex, 0.15, w=0.05, h=0.05),
            c("suction", "gauge", "Suction", ex, 0.09, w=0.05, h=0.05),
            c("annunciator", "light", "Annunciator panel", seat, 0.165, w=0.20, h=0.025, d=0.01),
            c("compass", "gauge", "Magnetic compass", 0.0, 0.31, 0.06, w=0.06, h=0.05, d=0.05)]
    # paired engine gauges right of the radios (drawn as one dual gauge each, group L/R)
    gx = 0.27
    eng = [("tach", "RPM (left and right)"), ("manifoldPressure", "Manifold pressure (left and right)"),
           ("fuelFlow", "Fuel flow (left and right)"), ("oilPress", "Oil pressure (left and right)"),
           ("oilTemp", "Oil temperature (left and right)"), ("cht", "Cylinder head temperature (left and right)"),
           ("egt", "Exhaust gas temperature (left and right)"), ("fuelQty", "Fuel quantity (left and right)"),
           ("ammeter", "Ammeters (left and right)")]
    for n, (i, l) in enumerate(eng):
        ctl.append(c(i, "gauge", l, gx + (n % 3) * 0.075, 0.15 - (n // 3) * 0.075, w=0.065, h=0.065, group=["L", "R"], dx=0.0))
    # left: magnetos (four toggles), starters, master, alternators, fuel pumps
    ctl += [c("mags", "switch", "Magneto switches (left and right engines)", ex + 0.01, -0.12, w=0.022, h=0.04, d=0.015, group=["L", "R"], dx=0.05),
            c("starter", "switch", "Starter switch (left and right)", ex + 0.13, -0.12, w=0.022, h=0.04, d=0.015, group=["L", "R"], dx=0.04),
            c("primer", "button", "Primer buttons (left and right)", ex + 0.23, -0.12, w=0.02, h=0.02, d=0.01, group=["L", "R"], dx=0.035)]
    ctl += [c("master", "switch", "Battery master", ex - 0.02, -0.20, w=0.022, h=0.04, d=0.015, color="red"),
            c("alternator", "switch", "Alternators (left and right)", ex + 0.02, -0.20, w=0.022, h=0.04, d=0.015, color="red", group=["L", "R"], dx=0.032),
            c("fuelPump", "switch", "Fuel pumps (left and right)", ex + 0.10, -0.20, w=0.022, h=0.04, d=0.015, group=["L", "R"], dx=0.032)]
    sw = ["avionics", "beacon", "landingLight", "taxiLight", "navLights", "strobe", "pitotHeat"]
    ctl += switch_row(sw, ex + 0.18, -0.20, step=0.032)
    ctl += [c("panelLights", "knob", "Panel lights dimmer", ex + 0.18 + len(sw) * 0.032 + 0.01, -0.20, w=0.025, h=0.025)]
    rx = 0.08
    ctl += radio_stack(x=rx, top=0.17)
    # quadrant: throttles, props, mixtures (pairs)
    for n, (i, l, col) in enumerate([("throttle", "Throttles", "black"), ("prop", "Propellers", "blue"), ("mixture", "Mixtures", "red")]):
        ctl.append(c(i, "lever", l, rx - 0.10 + n * 0.09, -0.17, 0.06, w=0.025, h=0.03, d=0.12, color=col, group=["L", "R"], dx=0.03))
    ctl += [c("carbHeat", "lever", "Carburettor heat (left and right)", rx + 0.20, -0.17, 0.05, w=0.022, h=0.022, d=0.06, group=["L", "R"], dx=0.03),
            c("gear", "lever", "Landing gear selector", -0.07, -0.07, 0.02, w=0.035, h=0.07, d=0.04),
            c("gearLights", "light", "Gear position lights", -0.07, 0.03, w=0.03, h=0.07, d=0.005),
            c("emergencyGear", "knob", "Emergency gear extension", -0.07, -0.22, 0.02, w=0.03, h=0.03, d=0.04, color="red"),
            # pedestal below quadrant: cowl flaps, fuel selectors with crossfeed, rudder trim, cabin heater
            c("cowlFlaps", "lever", "Cowl flaps (left and right)", 0.0, -0.33, 0.14, w=0.02, h=0.05, d=0.04, group=["L", "R"], dx=0.05),
            c("fuelSelector", "handle", "Fuel selectors (ON, OFF, X-FEED)", 0.0, -0.47, 0.22, w=0.04, h=0.03, d=0.05, group=["L", "R"], dx=0.07),
            c("rudderTrim", "knob", "Rudder trim", 0.0, -0.40, 0.18, w=0.04, h=0.025, d=0.03),
            c("cabinHeat", "switch", "Cabin heater", 0.36, -0.12, w=0.022, h=0.04, d=0.015),
            c("defrost", "knob", "Defrost", 0.40, -0.12, 0.02, w=0.025, h=0.025, d=0.04),
            c("cabinAir", "knob", "Cabin air", 0.44, -0.12, 0.02, w=0.025, h=0.025, d=0.04),
            c("circuitBreakers", "placard", "Circuit breakers", 0.38, -0.20, w=0.22, h=0.04, d=0.01),
            c("hourMeter", "light", "Hour meter", 0.47, -0.05, w=0.04, h=0.02, d=0.005),
            c("elt", "switch", "ELT remote switch", 0.47, 0.22, w=0.03, h=0.03, d=0.01),
            c("parkingBrake", "handle", "Parking brake", -0.18, -0.25, 0.05, w=0.06, h=0.02, d=0.05),
            c("flaps", "lever", "Flap handle (between seats)", 0.0, -0.45, 0.70, w=0.05, h=0.05, d=0.30, color="black"),
            c("flapIndicator", "light", "Flap position", 0.0, -0.40, 0.88, w=0.05, h=0.02, d=0.03),
            c("trim", "wheel", "Elevator trim wheel (between seats)", 0.0, -0.45, 0.45, w=0.03, h=0.12, d=0.12),
            c("controlLock", "placard", "Control lock (if fitted)", seat, -0.075, 0.01, w=0.04, h=0.015, d=0.01, color="red")]
    ctl += yoke(seat, -0.02, 0.26)
    ctl += cabin(seat_x=seat, side_x=-0.70)
    boards = [board("main", 0.04, -0.02, 1.24, 0.50),
              board("glareshield", 0.04, 0.26, 1.24, 0.04, z=0.06, tilt=-70, color="#1A1A1A"),
              board("pedestal", 0.0, -0.42, 0.24, 0.26, z=0.12, tilt=35),
              board("console", 0.0, -0.45, 0.20, 0.08, z=0.65, tilt=90, color="#222222")]
    return dict(id="pa44", title="Light twin low-wing panel, analogue (simplified)", style="steam", boards=boards, controls=ctl)

def sr2x():
    seat = -0.30
    ctl = [c("pfd", "screen", "Primary flight display", seat, 0.04, w=0.30, h=0.22, d=0.03),
           c("mfd", "screen", "Multi-function display", 0.08, 0.04, w=0.30, h=0.22, d=0.03)]
    ctl += [region("asi", "Airspeed tape", "pfd", seat - 0.10, 0.06, 0.035, 0.12),
            region("ai", "Attitude", "pfd", seat, 0.07, 0.14, 0.09),
            region("alt", "Altitude tape", "pfd", seat + 0.095, 0.06, 0.035, 0.12),
            region("vsi", "Vertical speed tape", "pfd", seat + 0.13, 0.06, 0.012, 0.09),
            region("hsi", "HSI", "pfd", seat, -0.03, 0.11, 0.06),
            region("tc", "Turn rate and slip", "pfd", seat, 0.135, 0.08, 0.012),
            region("annunciator", "Crew alerts", "pfd", seat + 0.11, -0.05, 0.06, 0.03),
            region("com", "Com frequencies", "pfd", seat + 0.08, 0.142, 0.10, 0.015),
            region("nav", "Nav frequencies", "pfd", seat - 0.09, 0.142, 0.08, 0.015),
            region("transponder", "Transponder", "pfd", seat + 0.08, -0.08, 0.10, 0.012)]
    ex = 0.08 - 0.115
    eng = [("tach", "RPM"), ("manifoldPressure", "Manifold pressure"), ("fuelFlow", "Fuel flow"), ("oilPress", "Oil pressure"),
           ("oilTemp", "Oil temperature"), ("cht", "Cylinder head temperature"), ("egt", "Exhaust gas temperature"),
           ("fuelQty", "Fuel quantity"), ("ammeter", "Volts and amps")]
    for n, (i, l) in enumerate(eng):
        ctl.append(region(i, l, "mfd", ex, 0.13 - n * 0.022, 0.05, 0.018))
    ctl += [region("gps", "Map and flight plan", "mfd", 0.11, 0.04, 0.20, 0.16)]
    # centre stack between screens and below: audio, autopilot keys, standby
    ctl += [c("audioPanel", "button", "Audio panel", -0.11, 0.04, w=0.035, h=0.20, d=0.015),
            c("autopilot", "button", "Autopilot mode keys", 0.08, -0.11, w=0.26, h=0.03, d=0.015),
            c("clock", "light", "Clock and timer", 0.30, 0.12, w=0.05, h=0.02, d=0.005),
            c("compass", "gauge", "Magnetic compass", -0.02, 0.32, 0.06, w=0.06, h=0.05, d=0.05),
            c("hourMeter", "light", "Hour meter", 0.30, 0.08, w=0.04, h=0.02, d=0.005),
            c("elt", "switch", "ELT remote switch", 0.30, 0.03, w=0.03, h=0.03, d=0.01)]
    # bolster switch panel under the screens: master, alternators, avionics, lights, pitot heat, fuel boost
    sw = ["master", "alternator", "avionics", "fuelPump", "beacon", "landingLight", "navLights", "strobe", "pitotHeat", "taxiLight"]
    ctl += switch_row(sw, -0.40, -0.135, step=0.032)
    ctl += [c("panelLights", "knob", "Panel lights dimmer", -0.40 + len(sw) * 0.032 + 0.01, -0.135, w=0.025, h=0.025),
            c("mags", "knob", "Ignition switch", -0.52, -0.08, w=0.045, h=0.045, d=0.03),
            c("starter", "knob", "Starter (key to START)", -0.485, -0.08, w=0.02, h=0.02, d=0.01),
            c("circuitBreakers", "placard", "Circuit breakers (left side panel)", -0.68, -0.20, 0.30, w=0.02, h=0.18, d=0.20)]
    # centre console: single power lever, mixture, flap switch, fuel selector, parking brake, alternate air
    ctl += [c("throttle", "lever", "Power lever", 0.04, -0.30, 0.25, w=0.05, h=0.04, d=0.10, color="black"),
            c("mixture", "lever", "Mixture", 0.11, -0.30, 0.25, w=0.035, h=0.035, d=0.10, color="red"),
            c("flaps", "switch", "Flap selector", 0.18, -0.26, 0.20, w=0.05, h=0.05, d=0.02),
            c("flapIndicator", "light", "Flap position lights", 0.18, -0.20, 0.17, w=0.03, h=0.04, d=0.005),
            c("fuelSelector", "handle", "Fuel selector (LEFT, RIGHT, OFF)", 0.06, -0.38, 0.45, w=0.10, h=0.03, d=0.06),
            c("parkingBrake", "handle", "Parking brake", 0.15, -0.38, 0.45, w=0.04, h=0.02, d=0.05),
            c("alternateAir", "knob", "Alternate induction air", -0.03, -0.30, 0.25, w=0.025, h=0.025, d=0.04),
            c("cabinHeat", "knob", "Cabin heat", 0.30, -0.15, 0.02, w=0.025, h=0.025, d=0.04),
            c("cabinAir", "knob", "Cabin air", 0.34, -0.15, 0.02, w=0.025, h=0.025, d=0.04),
            c("defrost", "knob", "Defrost", 0.38, -0.15, 0.02, w=0.025, h=0.025, d=0.04),
            # parachute handle cover in the cabin ceiling above the pilot's right shoulder
            c("caps", "handle", "Parachute activation handle (ceiling)", -0.05, 0.42, 0.70, w=0.10, h=0.03, d=0.08, color="red"),
            # side stick on the left side panel; trim is the hat switch on top
            c("yoke", "stick", "Side stick", -0.62, -0.12, 0.35, w=0.06, h=0.14, d=0.12),
            c("trim", "button", "Trim hat switch", -0.62, -0.035, 0.35, w=0.025, h=0.02, d=0.025)]
    ctl += cabin(seat_x=seat, side_x=-0.74)
    ctl = [x for x in ctl if x["id"] != "doors"] + [c("doors", "handle", "Door latch", -0.74, 0.02, 0.60, w=0.03, h=0.12, d=0.04)]
    boards = [board("main", 0.0, -0.01, 1.20, 0.42),
              board("glareshield", 0.0, 0.24, 1.20, 0.04, z=0.06, tilt=-70, color="#1A1A1A"),
              board("console", 0.08, -0.33, 0.24, 0.10, z=0.30, tilt=60, color="#222222"),
              board("sidepanel", -0.66, -0.15, 0.04, 0.24, z=0.32, tilt=0, color="#222222")]
    return dict(id="sr2x", title="Four-seat low-wing composite glass panel with side sticks (simplified)", style="perspective", boards=boards, controls=ctl)

PANELS = [c172s, c182t, c152, pa28, pa28r, pa44, sr2x]

def main():
    outs = sys.argv[1:] or ["panels"]
    for f in PANELS:
        p = f()
        doc = {"id": p["id"], "title": p["title"], "version": 1, "style": p["style"], "units": "m",
               "origin": "pilot eye looks along -z; x right, y up; panel face plane z = 0",
               "boards": p["boards"], "controls": p["controls"], "reference": REFERENCE}
        for o in outs:
            os.makedirs(o, exist_ok=True)
            with open(os.path.join(o, p["id"] + ".json"), "w") as fh:
                json.dump(doc, fh, indent=1)
                fh.write("\n")
        print(p["id"], len(p["controls"]), "controls")

if __name__ == "__main__":
    main()
