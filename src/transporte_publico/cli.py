import argparse, json, sys
from .core import chart_svg, demo, demo_network, plan_route
from .server import serve

TEXT = {
    "en": {"title": "ARA 1066 — Public Transport Guide (demo, 2026-12-17)",
           "board": "Board", "wait": "wait", "ride": "ride", "fare": "fare",
           "total": "estimated total", "transfers": "transfer(s)",
           "same": "Already there: 0 min, no fare."},
    "pt": {"title": "ARA 1066 — Guia de Transporte Público (demo, 2026-12-17)",
           "board": "Embarque", "wait": "espera", "ride": "viagem", "fare": "tarifa",
           "total": "total estimado", "transfers": "baldeação(ões)",
           "same": "Você já está lá: 0 min, sem tarifa."},
    "es": {"title": "ARA 1066 — Guía de Transporte Público (demo, 2026-12-17)",
           "board": "Embarca", "wait": "espera", "ride": "viaje", "fare": "tarifa",
           "total": "total estimado", "transfers": "transbordo(s)",
           "same": "Ya estás allí: 0 min, sin tarifa."},
}


def show(result, lang="en"):
    t = TEXT.get(lang, TEXT["en"])
    print(t["title"])
    print(f"{result['origin']} -> {result['destination']}")
    if not result["steps"]:
        print(t["same"])
    for s in result["steps"]:
        print(f"- {s['line']}: {t['board']} {s['from']} -> {s['to']} "
              f"({t['wait']} {s['wait_min']:.0f} min, {t['ride']} {s['minutes']:.0f} min, "
              f"{t['fare']} {s['fare']:.2f})")
    print(f"{t['total']} {result['total_minutes']:.0f} min · "
          f"{result['transfers']} {t['transfers']} · {t['fare']} {result['total_fare']:.2f}")


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] in ("--version", "version"):
        print("ara1066 1.0.0"); return 0
    ap = argparse.ArgumentParser(prog="ara1066")
    ap.add_argument("cmd", nargs="?", default="demo",
                    choices=["demo", "plan", "grafico", "serve"])
    ap.add_argument("arg", nargs="?")
    ap.add_argument("--lang", default="en", choices=["en", "pt", "es"])
    ap.add_argument("--from", dest="origin")
    ap.add_argument("--to", dest="destination")
    a = ap.parse_args(argv)
    try:
        if a.cmd == "demo":
            net = demo_network()
            show(plan_route(net, a.origin or net["origin"],
                            a.destination or net["destination"]), a.lang)
            return 0
        if a.cmd == "plan":
            if not a.arg:
                print("usage: ara1066 plan exemplo/rede.json", file=sys.stderr); return 2
            with open(a.arg, encoding="utf-8") as f:
                data = json.load(f)
            network = data.get("network") or data
            show(plan_route(network,
                            a.origin or data.get("origin") or network.get("origin"),
                            a.destination or data.get("destination") or network.get("destination"),
                            data.get("transfer_penalty_min", 5.0)), a.lang)
            return 0
        if a.cmd == "grafico":
            out = a.arg or "assets/grafico.svg"
            with open(out, "w", encoding="utf-8") as f:
                f.write(chart_svg())
            print("wrote", out); return 0
        if a.cmd == "serve":
            serve(); return 0
    except (ValueError, KeyError, OSError) as e:
        print(f"error: {e}", file=sys.stderr); return 1
    return 2
