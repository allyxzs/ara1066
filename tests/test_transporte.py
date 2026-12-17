import json, os, re, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from transporte_publico.core import chart_svg, demo, demo_network, plan_route
from transporte_publico.web import PAGE

ROOT = os.path.join(os.path.dirname(__file__), "..")


class TestRoute(unittest.TestCase):
    def test_demo_optimal_with_transfer(self):
        r = demo()
        self.assertEqual([s["line"] for s in r["steps"]], ["Verde", "Azul"])
        self.assertEqual(r["total_minutes"], 38)
        self.assertEqual(r["travel_minutes"], 26)
        self.assertEqual(r["wait_minutes"], 7)          # 6/2 + 8/2
        self.assertEqual(r["transfer_penalty_minutes"], 5)
        self.assertEqual(r["transfers"], 1)
        self.assertEqual(r["total_fare"], 8.50)          # flat fare per boarding
        self.assertEqual(r["steps"][0]["stops"],
                         ["Central", "Mercado", "Universidade", "Parque"])

    def test_direct_beats_transfer_when_penalty_huge(self):
        r = plan_route(demo_network(), "Central", "Aeroporto",
                       transfer_penalty_min=60)
        self.assertEqual([s["line"] for s in r["steps"]], ["Amarela"])
        self.assertEqual(r["total_minutes"], 40)          # wait 12 + ride 28
        self.assertEqual(r["transfers"], 0)
        self.assertEqual(r["total_fare"], 3.00)

    def test_same_stop_and_reverse(self):
        r = plan_route(demo_network(), "Central", "Central")
        self.assertEqual((r["total_minutes"], r["total_fare"], r["steps"]), (0, 0, []))
        back = plan_route(demo_network(), "Aeroporto", "Central")
        self.assertEqual(back["total_minutes"], 38)

    def test_no_route_and_unknown_stop(self):
        net = {"legs": [{"from": "A", "to": "B", "line": "L1", "minutes": 5,
                         "fare": 1, "headway_min": 10},
                        {"from": "C", "to": "D", "line": "L2", "minutes": 5,
                         "fare": 1, "headway_min": 10}]}
        with self.assertRaisesRegex(ValueError, "no route"):
            plan_route(net, "A", "D")
        with self.assertRaisesRegex(ValueError, "unknown origin"):
            plan_route(net, "Z", "B")
        with self.assertRaises(ValueError):
            plan_route({"legs": []}, "A", "B")
        with self.assertRaises(ValueError):
            plan_route({"legs": [{"from": "A", "to": "B", "line": "L",
                                  "minutes": -1}]}, "A", "B")

    def test_lines_format_and_one_way(self):
        net = {"lines": [{"name": "Metro", "stops": ["A", "B", "C"],
                          "segment_minutes": [3, 4], "fare": 2.5,
                          "headway_min": 4, "one_way": True}]}
        r = plan_route(net, "A", "C")
        self.assertEqual(r["total_minutes"], 9)           # wait 2 + ride 7
        self.assertEqual(r["total_fare"], 2.5)
        with self.assertRaisesRegex(ValueError, "no route"):
            plan_route(net, "C", "A")

    def test_chart_deterministic(self):
        self.assertEqual(chart_svg(), chart_svg())
        self.assertIn("Verde", chart_svg())
        self.assertIn("38 min", chart_svg())

    def test_trilingual_page(self):
        for needle in ["en:{", "pt:{", "es:{", "localStorage", "ara1066-lang",
                       'data-lang="en"', 'data-lang="pt"', 'data-lang="es"',
                       'id="origin"', 'id="dest"']:
            self.assertIn(needle, PAGE)
        dicts = {}
        for lang in ("en", "pt", "es"):
            m = re.search(r"\n" + lang + r":\{(.*?)\}(?:,|\};)", PAGE, re.S)
            self.assertIsNotNone(m, lang)
            dicts[lang] = set(re.findall(r"(?<![A-Za-z])([A-Za-z]+):\"", m.group(1)))
        self.assertEqual(dicts["en"], dicts["pt"])
        self.assertEqual(dicts["en"], dicts["es"])
        self.assertGreaterEqual(len(dicts["en"]), 20)

    def test_readmes(self):
        for f in ["README.md", "README.pt-BR.md", "README.es.md"]:
            with open(os.path.join(ROOT, f), encoding="utf-8") as fh:
                txt = fh.read()
            for link in ["README.pt-BR.md", "README.es.md", "assets/demo.gif",
                         "assets/print.png", "assets/grafico.svg", "10660"]:
                self.assertIn(link, txt, f)

    def test_example_file(self):
        with open(os.path.join(ROOT, "exemplo/rede.json"), encoding="utf-8") as fh:
            data = json.load(fh)
        r = plan_route(data, data["origin"], data["destination"])
        self.assertEqual(r["total_minutes"], 38)


if __name__ == "__main__":
    unittest.main()
