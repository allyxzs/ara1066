"""Core of ARA 1066 Public Transport Guide.

Route search (Dijkstra over (stop, line) states) over a network the user
provides. Total time = ride minutes + expected wait (headway/2 each time
you board a line) + a transfer penalty per line change. The fare is
charged once per boarding (flat fare per line), using that leg's fare.
Legs are treated as bidirectional unless "one_way": true.
"""
import heapq
import html

DEFAULT_TRANSFER_PENALTY = 5.0


def _num(value, field, leg):
    try:
        v = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"leg {leg!r}: {field} must be a number")
    if v < 0:
        raise ValueError(f"leg {leg!r}: {field} must not be negative")
    return v


def normalize_legs(network):
    """Accept {"legs":[...]} or {"lines":[{name,stops,segment_minutes,...}]}
    (optionally with "stops":[...]) and return a flat list of leg dicts."""
    if not isinstance(network, dict):
        raise ValueError("network must be a JSON object with 'legs' or 'lines'")
    legs = []
    for raw in network.get("legs") or []:
        if not raw.get("from") or not raw.get("to"):
            raise ValueError(f"leg without from/to: {raw!r}")
        legs.append({
            "from": str(raw["from"]), "to": str(raw["to"]),
            "line": str(raw.get("line") or "—"),
            "minutes": _num(raw.get("minutes", 0), "minutes", raw),
            "fare": _num(raw.get("fare", 0), "fare", raw),
            "headway_min": _num(raw.get("headway_min", 0), "headway_min", raw),
            "one_way": bool(raw.get("one_way")),
        })
    for line in network.get("lines") or []:
        name = str(line.get("name") or line.get("line") or "—")
        stops = [str(s) for s in (line.get("stops") or [])]
        if len(stops) < 2:
            raise ValueError(f"line {name!r} needs at least 2 stops")
        seg = line.get("segment_minutes", line.get("minutes", 5))
        segs = seg if isinstance(seg, list) else [seg] * (len(stops) - 1)
        if len(segs) != len(stops) - 1:
            raise ValueError(f"line {name!r}: segment_minutes must have {len(stops)-1} values")
        for a, b, m in zip(stops, stops[1:], segs):
            legs.append({
                "from": a, "to": b, "line": name,
                "minutes": _num(m, "segment_minutes", name),
                "fare": _num(line.get("fare", 0), "fare", name),
                "headway_min": _num(line.get("headway_min", 0), "headway_min", name),
                "one_way": bool(line.get("one_way")),
            })
    if not legs:
        raise ValueError("network has no legs or lines")
    return legs


def stops_of(network, legs=None):
    legs = legs if legs is not None else normalize_legs(network)
    declared = [str(s) for s in (network.get("stops") or [])]
    seen = []
    for s in declared + [x for leg in legs for x in (leg["from"], leg["to"])]:
        if s not in seen:
            seen.append(s)
    return seen


def plan_route(network, origin, destination, transfer_penalty_min=DEFAULT_TRANSFER_PENALTY):
    legs = normalize_legs(network)
    stops = stops_of(network, legs)
    origin, destination = str(origin or ""), str(destination or "")
    if origin not in stops:
        raise ValueError(f"unknown origin stop: {origin!r}")
    if destination not in stops:
        raise ValueError(f"unknown destination stop: {destination!r}")
    penalty = _num(transfer_penalty_min, "transfer_penalty_min", "plan")
    base = {"agent": "ara1066", "date": "2026-12-17",
            "origin": origin, "destination": destination, "stops": stops}
    if origin == destination:
        return {**base, "steps": [], "legs": [], "transfers": 0,
                "travel_minutes": 0.0, "wait_minutes": 0.0,
                "transfer_penalty_minutes": 0.0, "total_minutes": 0.0,
                "total_fare": 0.0}
    adj = {}
    for leg in legs:
        adj.setdefault(leg["from"], []).append(leg)
        if not leg["one_way"]:
            adj.setdefault(leg["to"], []).append({**leg, "from": leg["to"], "to": leg["from"]})
    # Dijkstra; state = (stop, current line or None)
    start = (origin, None)
    dist = {start: 0.0}
    prev = {}
    pq = [(0.0, 0, start)]
    counter = 1
    goal = None
    while pq:
        cost, _, state = heapq.heappop(pq)
        if cost > dist.get(state, float("inf")) + 1e-9:
            continue
        stop, line = state
        if stop == destination:
            goal = state
            break
        for leg in adj.get(stop, []):
            boarding = leg["line"] != line
            wait = leg["headway_min"] / 2.0 if boarding else 0.0
            pen = penalty if (boarding and line is not None) else 0.0
            step_cost = leg["minutes"] + wait + pen
            nxt = (leg["to"], leg["line"])
            new = cost + step_cost
            if new < dist.get(nxt, float("inf")) - 1e-9:
                dist[nxt] = new
                prev[nxt] = (state, {**leg, "wait_min": round(wait, 2),
                                      "penalty_min": round(pen, 2),
                                      "fare_charged": leg["fare"] if boarding else 0.0})
                heapq.heappush(pq, (new, counter, nxt))
                counter += 1
    if goal is None:
        raise ValueError(f"no route from {origin!r} to {destination!r} in the provided network")
    route_legs = []
    state = goal
    while state in prev:
        state, leg = prev[state]
        route_legs.append(leg)
    route_legs.reverse()
    steps = []
    for leg in route_legs:
        if steps and steps[-1]["line"] == leg["line"]:
            s = steps[-1]
            s["to"] = leg["to"]
            s["stops"].append(leg["to"])
            s["minutes"] = round(s["minutes"] + leg["minutes"], 2)
        else:
            steps.append({"line": leg["line"], "from": leg["from"], "to": leg["to"],
                          "stops": [leg["from"], leg["to"]],
                          "minutes": round(leg["minutes"], 2),
                          "wait_min": leg["wait_min"],
                          "penalty_min": leg["penalty_min"],
                          "fare": round(leg["fare_charged"], 2)})
    travel = round(sum(l["minutes"] for l in route_legs), 2)
    wait = round(sum(l["wait_min"] for l in route_legs), 2)
    pen = round(sum(l["penalty_min"] for l in route_legs), 2)
    return {**base, "steps": steps,
            "legs": [{k: l[k] for k in ("from", "to", "line", "minutes",
                                         "wait_min", "penalty_min", "fare_charged")}
                     for l in route_legs],
            "transfers": max(0, len(steps) - 1),
            "travel_minutes": travel, "wait_minutes": wait,
            "transfer_penalty_minutes": pen,
            "total_minutes": round(travel + wait + pen, 2),
            "total_fare": round(sum(l["fare_charged"] for l in route_legs), 2)}


def demo_network():
    return {
        "stops": ["Central", "Mercado", "Universidade", "Parque", "Hospital",
                  "Bairro Alto", "Porto", "Aeroporto"],
        "legs": [
            {"from": "Central", "to": "Mercado", "line": "Verde", "minutes": 4, "fare": 4.50, "headway_min": 6},
            {"from": "Mercado", "to": "Universidade", "line": "Verde", "minutes": 5, "fare": 4.50, "headway_min": 6},
            {"from": "Universidade", "to": "Parque", "line": "Verde", "minutes": 6, "fare": 4.50, "headway_min": 6},
            {"from": "Hospital", "to": "Parque", "line": "Azul", "minutes": 8, "fare": 4.00, "headway_min": 8},
            {"from": "Parque", "to": "Aeroporto", "line": "Azul", "minutes": 11, "fare": 4.00, "headway_min": 8},
            {"from": "Mercado", "to": "Hospital", "line": "Vermelha", "minutes": 6, "fare": 3.50, "headway_min": 10},
            {"from": "Hospital", "to": "Porto", "line": "Vermelha", "minutes": 9, "fare": 3.50, "headway_min": 10},
            {"from": "Central", "to": "Bairro Alto", "line": "Amarela", "minutes": 10, "fare": 3.00, "headway_min": 24},
            {"from": "Bairro Alto", "to": "Aeroporto", "line": "Amarela", "minutes": 18, "fare": 3.00, "headway_min": 24},
            {"from": "Bairro Alto", "to": "Porto", "line": "Amarela", "minutes": 12, "fare": 3.00, "headway_min": 24},
        ],
        "origin": "Central", "destination": "Aeroporto",
    }


def demo():
    net = demo_network()
    result = plan_route(net, net["origin"], net["destination"])
    result["network"] = net
    return result


def chart_svg():
    """Deterministic chart: demo route timeline (wait + ride per step)."""
    r = demo()
    total = r["total_minutes"] or 1
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 460" role="img" aria-label="Demo route timeline">',
           '<rect width="880" height="460" fill="#04120b"/>',
           '<text x="40" y="48" font-family="monospace" font-size="24" font-weight="700" fill="#eafff3">ARA 1066 — Demo route timeline (estimated minutes)</text>',
           f'<text x="40" y="80" font-family="monospace" font-size="16" fill="#8fe8bb">{html.escape(r["origin"])} → {html.escape(r["destination"])} · {r["total_minutes"]:.0f} min · fare {r["total_fare"]:.2f} · {r["transfers"]} transfer(s)</text>']
    colors = ["#52e39a", "#2dd4bf", "#a3e635", "#34d399"]
    x = 40.0
    width = 800.0
    y = 150
    for i, s in enumerate(r["steps"]):
        for label, mins, fill, opacity in (
                (f'wait {s["wait_min"]:.0f}', s["wait_min"], "#14532d", "1"),
                (f'{s["line"]} {s["minutes"]:.0f} min', s["minutes"], colors[i % len(colors)], "1")):
            w = width * mins / total
            out.append(f'<rect x="{x:.1f}" y="{y}" width="{max(w,2):.1f}" height="64" rx="10" fill="{fill}" opacity="{opacity}"/>')
            if w > 62:
                out.append(f'<text x="{x+10:.1f}" y="{y+40}" font-family="monospace" font-size="15" font-weight="700" fill="#04120b">{html.escape(label)}</text>')
            x += w
        if s["penalty_min"]:
            w = width * s["penalty_min"] / total
            out.append(f'<rect x="{x:.1f}" y="{y}" width="{max(w,2):.1f}" height="64" rx="10" fill="#facc15"/>')
            x += w
    yy = 270
    for s in r["steps"]:
        out.append(f'<circle cx="52" cy="{yy-6}" r="8" fill="#52e39a" stroke="#ffffff" stroke-width="2"/>')
        out.append(f'<text x="74" y="{yy}" font-family="monospace" font-size="17" fill="#d9ffe9">{html.escape(s["line"])}: {html.escape(s["from"])} → {html.escape(s["to"])} · wait {s["wait_min"]:.0f} min · ride {s["minutes"]:.0f} min · fare {s["fare"]:.2f}</text>')
        yy += 44
    out.append('<text x="40" y="430" font-family="monospace" font-size="13" fill="#6fae8c">Estimates from the provided data (wait = headway/2, transfer penalty 5 min). Not official operator information.</text>')
    out.append("</svg>")
    return "\n".join(out) + "\n"
