"""Offline educational traffic-conflict replay. No robot or road-control integration."""
from dataclasses import dataclass
import math
import json
from pathlib import Path

@dataclass(frozen=True)
class Track:
    name: str
    x: float       # center, metres
    y: float
    length: float
    velocity: float # signed longitudinal velocity, m/s
    width: float = 1.8
    age: float = 0.0
    uncertainty: float = 0.0  # position uncertainty, m
    observed: bool = True

def occupation(track, crossing):
    """Predicted inclusive interval of vehicle-box overlap with crossing x extent."""
    if (not track.observed or not all(map(math.isfinite, (track.x,track.y,track.velocity,
            track.length,track.width,track.age,track.uncertainty))) or track.age < 0
            or track.age > 0.5 or track.length <= 0 or track.width <= 0 or track.uncertainty < 0):
        return None, "unknown"
    margin = track.length/2 + track.uncertainty + abs(track.velocity)*track.age
    lo, hi = crossing["x_min"]-margin, crossing["x_max"]+margin
    if track.y+track.width/2 < crossing["y_min"] or track.y-track.width/2 > crossing["y_max"]:
        return None, "outside"
    if abs(track.velocity) < 1e-9:
        return ((0.0, math.inf), "occupancy") if lo <= track.x <= hi else (None,"outside")
    a,b = sorted(((lo-track.x)/track.velocity,(hi-track.x)/track.velocity))
    if b < 0: return None, "outside"
    return (max(0.0,a),b), "occupancy"

def evaluate(tracks, crossing, model_window_s, signal="walk", *, complete=True):
    """Label conflict over a model observation window; never authorize crossing."""
    if not math.isfinite(model_window_s) or model_window_s <= 0: raise ValueError("positive window required")
    if signal not in ("walk", "stop", "unknown"): raise ValueError("invalid signal")
    # Full coverage is explicit: an empty list cannot substitute for a missing observation.
    findings=[]
    unknown=not complete or signal == "unknown"
    for tr in tracks:
        iv, kind = occupation(tr, crossing)
        if kind == "unknown":
            unknown=True
        if iv is not None and iv[0] <= model_window_s:
            findings.append((tr.name,iv[0],iv[1]))
    findings.sort(key=lambda f:f[1])
    if findings: label="MODEL CONFLICT"
    elif unknown: label="DATA UNAVAILABLE"
    elif signal == "stop": label="SIGNAL STOP"
    else: label="NO CONFLICT IN MODEL"
    return {"label":label,"signal":signal,"window_s":model_window_s,"uncertain":unknown,
            "conflicts":[{"name":n,"entry_s":round(t,3),"exit_s":None if math.isinf(u) else round(u,3)}
                         for n,t,u in findings]}

def make_scenarios():
    # Positions and speeds here are constructed scenarios, NOT sensor readings.
    return [
      ("Approaching vehicle", [Track("car", -24,-5.25,4.2,8)], "walk", True),
      ("Opposite direction", [Track("bus",27,5.25,11,-7,2.5)], "walk", True),
      ("Stopped across crossing", [Track("stopped car",0,-1.75,4.2,0)],"walk",True),
      ("Traffic clearing", [Track("away", 12,-5.25,4.2,6)],"walk",True),
      ("Stale sensor input", [Track("unknown", -24,-5.25,4.2,8,age=1.0)],"walk",True),
      ("Incomplete coverage", [],"walk",False),
      ("Signal stop", [],"stop",True),
      ("Uncertainty reaches crossing", [Track("uncertain", -10,-1.75,4.2,0,uncertainty=7)],"walk",True),
    ]

def run():
    geo=json.loads(Path(__file__).with_name("scene_geometry.json").read_text())
    return [{"scenario":n,**evaluate(tr,geo["crossing"],6,s,complete=c)} for n,tr,s,c in make_scenarios()]

if __name__=="__main__":
    print(json.dumps(run(),indent=2,allow_nan=False))
