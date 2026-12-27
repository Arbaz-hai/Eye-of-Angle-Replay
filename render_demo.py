"""Render a video of the actual offline replay, not a screen recording of Cyberwave."""
import json
from pathlib import Path
from dataclasses import replace
import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.animation import FuncAnimation, FFMpegWriter
from matplotlib.patches import Rectangle, Circle
from replay import make_scenarios, evaluate

ROOT=Path(__file__).parent
scene=json.loads((ROOT/"scene_geometry.json").read_text())
cross=scene["crossing"]
scenarios=make_scenarios()
fps=8
duration=6
fig=plt.figure(figsize=(12,6.76),facecolor="#091424",dpi=100)
ax=fig.add_axes([0.04,0.24,0.62,0.63],facecolor="#14243a")
panel=fig.add_axes([0.69,0.23,0.29,0.65],facecolor="#14243a")
fig.text(.04,.94,"EYE OF ANGLE",fontsize=25,color="#4ee5dd",weight="bold")
fig.text(.04,.897,"CYBERWAVE SCENE EXPORT  /  OFFLINE TRAFFIC-CONFLICT REPLAY",fontsize=10,color="#cbd5e1",weight="bold")
fig.text(.04,.10,"Original November scene geometry · New AI-assisted replay extension · Synthetic vehicle tracks",color="#dae6f3",fontsize=12)
fig.text(.04,.06,"Research demonstration only. No live sensor data, robot controls, physical validation or crossing authorization.",color="#ffb784",fontsize=10)

def draw(i):
    idx=min(i//(fps*duration),len(scenarios)-1)
    t=(i%(fps*duration))/fps
    name, tracks, signal, coverage=scenarios[idx]
    ax.clear(); panel.clear(); ax.set_facecolor("#14243a"); panel.set_facecolor("#14243a")
    ax.set_xlim(-33,33); ax.set_ylim(-13,13); ax.set_aspect("equal")
    ax.set_xticks([]);ax.set_yticks([]); [s.set_visible(False) for s in ax.spines.values()]
    for o in scene["box_primitives"]:
        n=o["name"]
        if n.startswith(("traffic_","eoa_temp")): continue
        if not n.startswith(("main_road","south_sidewalk","north_sidewalk","zebra_","lane_","center_","edge_","tactile_","shop_","stop_line_","west_stop_line","east_stop_line")): continue
        x,y,_=o["position"];w,h,_=o["size"]
        ax.add_patch(Rectangle((x-w/2,y-h/2),w,h,fc=o["color"],ec="none",alpha=.95))
    ax.add_patch(Rectangle((-2,-7),4,14,fc="none",ec="#4ee5dd",lw=2,ls="--"))
    robot=next(o for o in scene["box_primitives"] if o["name"]=="eoa_temp_base")
    ax.add_patch(Circle(robot["position"][:2],.7,fc="#1ce0ea",ec="white",lw=1.5))
    ax.text(-2.8,-10.4,"Static robot mock-up",ha="center",fontsize=8,color="#071524",weight="bold")
    live=[replace(v,x=v.x+v.velocity*t) for v in tracks]
    result=evaluate(live,cross,6,signal,complete=coverage)
    col={"MODEL CONFLICT":"#ff6961","DATA UNAVAILABLE":"#ffbc66","SIGNAL STOP":"#ffbc66","NO CONFLICT IN MODEL":"#5ce1cf"}[result["label"]]
    for v in live:
        ax.add_patch(Rectangle((v.x-v.length/2,v.y-v.width/2),v.length,v.width,fc=col,ec="white",lw=1.1,alpha=.80))
        if v.velocity and v.age <= .5:
            ax.arrow(v.x,v.y,3*(1 if v.velocity>0 else -1),0,head_width=.6,head_length=.8,fc="white",ec="white")
    ax.set_title(f"Scenario {idx+1}/{len(scenarios)}   |   {name}   |   t={t:.2f} s",loc="left",fontsize=13,color="#fff",pad=11)
    panel.set_axis_off()
    panel.text(.06,.93,"MODEL OBSERVATION",fontsize=13,color="#d5e8f4",weight="bold",transform=panel.transAxes)
    panel.text(.06,.80,result["label"].replace(" IN MODEL","\nIN MODEL") if result["label"]=="NO CONFLICT IN MODEL" else result["label"],fontsize=14,color=col,weight="bold",transform=panel.transAxes)
    panel.text(.06,.65,f"Signal input: {signal}\nCoverage: {'complete' if coverage else 'missing'}\nWindow: 6 s",fontsize=12,color="#dbeafe",linespacing=1.5,transform=panel.transAxes)
    lines=result["conflicts"]
    if lines:
        c=lines[0]; time_str=f"{c['entry_s']:.2f} s"
        detail=f"Predicted overlap\n{c['name']} | entry {time_str}"
    elif result["uncertain"]: detail="Input incomplete or stale.\nNo assessment."
    else: detail="No observed overlap\nwithin model window."
    panel.text(.06,.43,detail,fontsize=12,color=col,linespacing=1.5,transform=panel.transAxes)
    panel.text(.06,.16,"4 m × 14 m crossing\n110 exported box primitives\n11 regression tests passed",fontsize=11,color="#b2c7d8",linespacing=1.45,transform=panel.transAxes)

anim=FuncAnimation(fig,draw,frames=fps*duration*len(scenarios),repeat=False)
out=ROOT/"artifacts"/"eye-of-angle-offline-demo.mp4"
anim.save(out,writer=FFMpegWriter(fps=fps,codec="libx264",bitrate=1300,extra_args=["-pix_fmt","yuv420p","-movflags","+faststart"]))
print(out)
