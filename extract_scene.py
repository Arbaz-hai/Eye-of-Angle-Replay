"""Extract only public-safe numeric primitive geometry from a Cyberwave Universal Schema export."""
import argparse
from collections import Counter
import json
import re
from pathlib import Path

def extract(data):
    counts = Counter(link["name"] for link in data["links"])
    links = {link["name"]: link for link in data["links"]}
    duplicates = sorted(name for name,count in counts.items() if count > 1 and name.startswith("procedural__"))
    out = []
    seen = {}
    for joint in data["joints"]:
        name = joint["child_link"]
        m = re.fullmatch(r"procedural__(.+)__\d+", name)
        if joint["parent_link"] != "world" or not m or name in duplicates:
            continue
        l = links[name]
        if not l["visuals"]:
            continue
        v = l["visuals"][0]
        g = v["geometry"]
        # Exclude mesh URLs, textures, user IDs, twin IDs, and other metadata.
        if g["type"] != "box" or not g["size"]:
            continue
        n = m.group(1)
        seen[n] = seen.get(n, 0) + 1
        out.append({"name": n if seen[n] == 1 else f"{n}_{seen[n]}",
                    "position": [round(joint["pose"]["position"][k], 5) for k in "xyz"],
                    "size": [round(g["size"][k], 5) for k in "xyz"],
                    "color": [round(c, 4) for c in v["material"]["color"][:3]],
                    "joint_type": joint["type"]})
    road = next(o for o in out if o["name"] == "main_road")
    zebra = [o for o in out if re.fullmatch(r"zebra_\d+", o["name"])]
    if not zebra:
        raise ValueError("Missing crosswalk primitives")
    xlo = min(o["position"][0] - o["size"][0]/2 for o in zebra)
    xhi = max(o["position"][0] + o["size"][0]/2 for o in zebra)
    ylo, yhi = (road["position"][1]-road["size"][1]/2, road["position"][1]+road["size"][1]/2)
    return {"source": "EyeofAngle Cyberwave Universal Schema export; numeric box primitives only",
            "units": "m", "crossing": {"x_min": xlo, "x_max": xhi, "y_min": ylo, "y_max": yhi},
            "box_primitives": out,
            "source_counts": {"procedural_links": sum(l["name"].startswith("procedural__") for l in data["links"]),
                              "unique_procedural_links": sum(name.startswith("procedural__") for name in links),
                              "ambiguous_primitive_names_skipped": len(duplicates),
                              "declared_sensors": len(data["sensors"]), "declared_actuators": len(data["actuators"])}}

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("export", type=Path)
    p.add_argument("--output", type=Path, default=Path("scene_geometry.json"))
    args = p.parse_args()
    result = extract(json.loads(args.export.read_text()))
    args.output.write_text(json.dumps(result, indent=2)+"\n")
    print("Extracted", len(result["box_primitives"]), "numeric primitives; crossing", result["crossing"])
