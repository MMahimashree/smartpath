"""
SmartPath — Emoji Grid Simulator with Green Corridor + extras

Features:
 - 10x14 emoji grid with table borders
 - Cars, Ambulances, Incidents (🚗, 🚑, 🔥)
 - Green corridor highlight for active ambulance routes
 - Dispatch ambulance to chosen start/end or nearest incident
 - Multiple ambulances supported
 - Auto incidents, manual incident, auto-clear incidents after lifetime
 - Logs and CSV export
 - Controls: Start, Pause, Reset, Clear Incidents, Toggle Corridor
"""

import streamlit as st
import random
import time
import io
import csv

# --------------------------
# Config
# --------------------------
GRID_ROWS = 10
GRID_COLS = 14

CAR_EMOJI = "🚗"
AMB_EMOJI = "🚑"
INC_EMOJI = "🔥"
EMPTY = ""

# --------------------------
# Helpers & State init
# --------------------------

def init_state():
    if st.session_state.get("initialized"):
        return

    st.session_state.initialized = True
    st.session_state.tick = 0
    st.session_state.running = False
    st.session_state.speed = 0.5  # seconds per tick
    st.session_state.auto_incidents = False
    st.session_state.incident_lifetime = 30  # auto-clear after this many ticks unless served
    st.session_state.show_corridor = True

    # Entities: list of dicts {id, type:'car'|'ambulance', pos:(r,c), dir, stuck}
    st.session_state.cars = []
    # seed cars
    for i in range(14):  # initial car count
        st.session_state.cars.append({
            "id": f"car_{i}",
            "type": "car",
            "pos": (random.randint(0, GRID_ROWS-1), random.randint(0, GRID_COLS-1)),
            "dir": random.choice(["R","L","U","D"]),
            "stuck": False
        })

    # Incidents: dict pos -> {created_tick: int, served: bool}
    st.session_state.incidents = {}

    # Ambulance routes: list of dicts {amb_id, route:list of cells, active:bool}
    st.session_state.ambulance_routes = []

    # logs as list of (tick, message)
    st.session_state.logs = []
    st.session_state.logs.append((st.session_state.tick, "Simulation initialized"))

def manhattan(a,b):
    return abs(a[0]-b[0]) + abs(a[1]-b[1])

# --------------------------
# Simulation logic
# --------------------------

def step_simulation():
    st.session_state.tick += 1
    # move cars (simple rules)
    move_cars()
    # maybe create auto incident
    if st.session_state.auto_incidents and random.random() < 0.06:
        pos = random_incident()
        if pos:
            st.session_state.logs.append((st.session_state.tick, f"🚨 Auto incident at {pos}"))
    # move ambulances along their routes
    move_ambulances()
    # auto-clear incidents older than lifetime (if not served)
    auto_clear_incidents()

def move_cars():
    occupied = {tuple(e["pos"]): e for e in st.session_state.cars}
    for e in st.session_state.cars:
        if e["type"] == "ambulance":
            continue  # ambulances handled separately
        if e.get("stuck"):
            continue
        r,c = e["pos"]
        dr,dc = 0,0
        if e["dir"] == "R": dc = 1
        elif e["dir"] == "L": dc = -1
        elif e["dir"] == "U": dr = -1
        elif e["dir"] == "D": dr = 1
        nr = (r + dr) % GRID_ROWS
        nc = (c + dc) % GRID_COLS
        # don't move into incident cell
        if (nr,nc) in st.session_state.incidents:
            e["stuck"] = True
            st.session_state.logs.append((st.session_state.tick, f"{e['id']} stuck at {(nr,nc)} (incident)"))
            continue
        # also avoid ambulance route cells if corridor exists? (we keep simple: cars still move)
        # avoid collision (another car occupying position)
        if (nr,nc) in occupied:
            # small chance to change direction
            if random.random() < 0.15:
                e["dir"] = random.choice(["R","L","U","D"])
            continue
        # move
        e["pos"] = (nr,nc)
        # update occupied map
        occupied[(nr,nc)] = e

def random_incident():
    pos = (random.randint(0, GRID_ROWS-1), random.randint(0, GRID_COLS-1))
    if pos in st.session_state.incidents:
        return None
    st.session_state.incidents[pos] = {"created_tick": st.session_state.tick, "served": False}
    return pos

def create_incident_at(pos):
    if pos in st.session_state.incidents:
        return False
    st.session_state.incidents[pos] = {"created_tick": st.session_state.tick, "served": False}
    st.session_state.logs.append((st.session_state.tick, f"🚨 Manual incident at {pos}"))
    return True

def define_route(start, end):
    # simple Manhattan route: vertical first then horizontal
    (sr,sc) = start
    (er,ec) = end
    route = []
    r,c = sr,sc
    # vertical
    step_r = 1 if er > r else -1
    while r != er:
        route.append((r,c))
        r += step_r
    # horizontal
    step_c = 1 if ec > c else -1
    while c != ec:
        route.append((r,c))
        c += step_c
    route.append((er,ec))
    return route

def dispatch_ambulance(start, end):
    route = define_route(start,end)
    amb_id = f"ambulance_{len(st.session_state.ambulance_routes)+1}"
    # create ambulance entity placed at start (if start occupied we still spawn)
    amb_ent = {"id": amb_id, "type":"ambulance", "pos": start, "dir":"R", "stuck": False}
    st.session_state.cars.append(amb_ent)
    st.session_state.ambulance_routes.append({"amb_id": amb_id, "route": route.copy(), "active": True})
    eta = len(route) - 1
    st.session_state.logs.append((st.session_state.tick, f"🚑 {amb_id} dispatched from {start} -> {end} (ETA {eta} ticks)"))
    return amb_id

def dispatch_nearest_ambulance_to_nearest_incident():
    # pick nearest incident to existing ambulance (or spawn from a default garage)
    if not st.session_state.incidents:
        st.session_state.logs.append((st.session_state.tick, "No incidents to dispatch to"))
        return
    # choose an available ambulance start point: use first ambulance position if exists, else (0,0)
    amb_starts = [e["pos"] for e in st.session_state.cars if e["type"]=="ambulance"]
    base = amb_starts[0] if amb_starts else (0,0)
    # find nearest incident to base
    incidents = list(st.session_state.incidents.keys())
    incidents.sort(key=lambda p: manhattan(base,p))
    target = incidents[0]
    amb_id = dispatch_ambulance(base, target)
    # mark it in logs
    st.session_state.logs.append((st.session_state.tick, f"Dispatched {amb_id} to nearest incident at {target}"))

def move_ambulances():
    # for each active route, find ambulance entity and move one step forward
    routes_to_remove = []
    for route_entry in st.session_state.ambulance_routes:
        if not route_entry["active"]:
            continue
        amb_id = route_entry["amb_id"]
        route = route_entry["route"]
        # find ambulance entity
        amb_ent = next((e for e in st.session_state.cars if e["id"]==amb_id), None)
        if amb_ent is None:
            continue
        pos = amb_ent["pos"]
        if pos in route:
            idx = route.index(pos)
        else:
            # ambulance not exactly on route (spawned at start then returned?) place it at start
            amb_ent["pos"] = route[0]
            idx = 0
        if idx + 1 < len(route):
            # move forward
            amb_ent["pos"] = route[idx+1]
            st.session_state.logs.append((st.session_state.tick, f"{amb_id} moved to {amb_ent['pos']}"))
            # if moved into an incident, mark served and remove incident
            if amb_ent["pos"] in st.session_state.incidents:
                st.session_state.incidents[amb_ent["pos"]]["served"] = True
                st.session_state.logs.append((st.session_state.tick, f"{amb_id} reached incident at {amb_ent['pos']} - served"))
                # remove incident
                del st.session_state.incidents[amb_ent["pos"]]
                # clear route after arrival
                route_entry["active"] = False
                routes_to_remove.append(route_entry)
        else:
            # arrived at end
            st.session_state.logs.append((st.session_state.tick, f"{amb_id} reached destination {pos}"))
            route_entry["active"] = False
            routes_to_remove.append(route_entry)
    # optionally remove inactive routes (we keep them but mark inactive)
    return

def auto_clear_incidents():
    remove = []
    for pos, meta in list(st.session_state.incidents.items()):
        if meta.get("served"):
            remove.append(pos)
            continue
        age = st.session_state.tick - meta["created_tick"]
        if age >= st.session_state.incident_lifetime:
            remove.append(pos)
            st.session_state.logs.append((st.session_state.tick, f"Incident at {pos} auto-cleared after {age} ticks"))
    for p in remove:
        if p in st.session_state.incidents:
            del st.session_state.incidents[p]

# --------------------------
# Grid build + rendering
# --------------------------

def build_grid_cells():
    # grid of empties
    grid = [[EMPTY for _ in range(GRID_COLS)] for _ in range(GRID_ROWS)]
    # incidents first (we want incidents visible)
    for (r,c), meta in st.session_state.incidents.items():
        grid[r][c] = INC_EMOJI
    # cars and ambulances (overwrite empties)
    for e in st.session_state.cars:
        r,c = e["pos"]
        if 0 <= r < GRID_ROWS and 0 <= c < GRID_COLS:
            grid[r][c] = AMB_EMOJI if e["type"]=="ambulance" else CAR_EMOJI
    return grid

def active_corridor_cells():
    # combine all active routes' cells into a set
    cells = set()
    for route_entry in st.session_state.ambulance_routes:
        if route_entry["active"]:
            for pos in route_entry["route"]:
                cells.add(pos)
    return cells

def grid_to_html(grid, corridor_cells, show_corridor):
    # create HTML table with green background for corridor cells and red/pink background for incidents
    html = "<table style='border-collapse: collapse;'>"
    for r in range(GRID_ROWS):
        html += "<tr>"
        for c in range(GRID_COLS):
            cell = grid[r][c] or ""
            style = "border:1px solid #333; width:48px; height:48px; text-align:center; font-size:28px;"
            if show_corridor and (r,c) in corridor_cells:
                style += " background:#b7f0a1;"  # light green
            if (r,c) in st.session_state.incidents:
                style += " background:#ffd6d6;"  # light red/pink for incidents
            html += f"<td style='{style}'>{cell}</td>"
        html += "</tr>"
    html += "</table>"
    return html

# --------------------------
# Utility: logs export
# --------------------------

def logs_to_csv_bytes():
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["tick","message"])
    for tick, msg in st.session_state.logs:
        writer.writerow([tick, msg])
    return output.getvalue().encode("utf-8")

# --------------------------
# Streamlit UI
# --------------------------

def main():
    st.set_page_config(page_title="SmartPath — Green Corridor Demo", layout="wide")
    init_state()

    # Sidebar controls
    with st.sidebar:
        st.header("Controls")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Start"):
                st.session_state.running = True
                st.session_state.logs.append((st.session_state.tick, "▶ Simulation started"))
        with col2:
            if st.button("Pause"):
                st.session_state.running = False
                st.session_state.logs.append((st.session_state.tick, "⏸ Simulation paused"))

        if st.button("Reset"):
            # wipe state and re-init
            for k in list(st.session_state.keys()):
                del st.session_state[k]
            init_state()
            st.rerun()

        st.write("---")
        st.slider("Speed (seconds per tick)", 0.05, 1.5, st.session_state.speed, key="speed_slider")
        st.session_state.speed = st.session_state.get("speed_slider", st.session_state.speed)

        st.checkbox("Auto incidents", value=st.session_state.auto_incidents, key="auto_inc_cb")
        st.session_state.auto_incidents = st.session_state.get("auto_inc_cb", st.session_state.auto_incidents)
        st.number_input("Incident auto-clear lifetime (ticks)", min_value=5, max_value=500, value=st.session_state.incident_lifetime, key="inc_lifetime")
        st.session_state.incident_lifetime = st.session_state.get("inc_lifetime", st.session_state.incident_lifetime)

        st.write("---")
        st.subheader("Manual Incident")
        if st.button("Trigger Manual Incident"):
            pos = (random.randint(0, GRID_ROWS-1), random.randint(0, GRID_COLS-1))
            create_incident_at(pos)

        if st.button("Clear all incidents"):
            st.session_state.incidents.clear()
            st.session_state.logs.append((st.session_state.tick, "All incidents cleared"))

        st.write("---")
        st.subheader("Ambulance / Corridor")
        colA, colB = st.columns(2)
        with colA:
            sr = st.number_input("Start row", 0, GRID_ROWS-1, 0, key="sr")
            sc = st.number_input("Start col", 0, GRID_COLS-1, 0, key="sc")
        with colB:
            er = st.number_input("End row", 0, GRID_ROWS-1, GRID_ROWS-1, key="er")
            ec = st.number_input("End col", 0, GRID_COLS-1, GRID_COLS-1, key="ec")

        if st.button("Dispatch Ambulance"):
            dispatch_ambulance((sr,sc),(er,ec))

        if st.button("Dispatch Ambulance to Nearest Incident"):
            dispatch_nearest_ambulance_to_nearest_incident()

        st.checkbox("Show corridor highlight", value=st.session_state.show_corridor, key="show_corr")
        st.session_state.show_corridor = st.session_state.get("show_corr", st.session_state.show_corridor)

        st.write("---")
        st.subheader("Export & Utilities")
        csv_bytes = logs_to_csv_bytes()
        st.download_button("Download logs (CSV)", data=csv_bytes, file_name="smartpath_logs.csv", mime="text/csv")

    # Main layout
    left, right = st.columns([3,1])
    with left:
        st.subheader("Traffic Grid")
        grid = build_grid_cells()
        corridor_cells = active_corridor_cells()
        html = grid_to_html(grid, corridor_cells, st.session_state.show_corridor)
        st.markdown(html, unsafe_allow_html=True)

    with right:
        st.subheader("Status & Logs")
        st.write(f"Tick: {st.session_state.tick}")
        st.write(f"Running: {st.session_state.running}")
        car_count = sum(1 for e in st.session_state.cars if e["type"]=="car")
        amb_count = sum(1 for e in st.session_state.cars if e["type"]=="ambulance")
        st.write(f"Cars: {car_count}")
        st.write(f"Ambulances: {amb_count}")
        st.write(f"Active incidents: {len(st.session_state.incidents)}")
        st.write("---")
        # last 15 logs
        for tick, msg in list(reversed(st.session_state.logs[-30:]))[:30]:
            st.write(f"[{tick}] {msg}")

    # simulation stepping
    if st.session_state.running:
        step_simulation()
        time.sleep(st.session_state.speed)
        st.rerun()

if __name__ == "__main__":
    main()
