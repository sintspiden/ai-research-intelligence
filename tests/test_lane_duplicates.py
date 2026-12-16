"""Check lane history and tool rows in a built reader: python3 tests/test_lane_duplicates.py."""
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]


def records(name):
    return json.loads((ROOT / "database" / (name + ".json")).read_text())


class LaneHistoryTest(unittest.TestCase):
    def test_public_reader(self):
        html = (ROOT / "_pages/index.html").read_text()
        sources = {s["id"]: s["url"] for s in records("sources")}
        events = {e["id"]: e for e in records("events")}
        landscapes = {l["lane_id"]: l for l in records("landscapes")}
        papers = records("papers")
        for lane in records("lanes"):
            key = lane["id"]
            with self.subTest(lane=key):
                history = html.split(f'<section id="history-{key}">', 1)[1].split("</section>", 1)[0]
                direct = [events[i] for i in lane["history"]]
                landscape = landscapes.get(key, {})
                milestones = landscape.get("milestones", [])
                represented = {(e["date"], sources[i]) for e in direct for i in e["sources"]}
                represented.update((m["date"], m["source"]) for m in milestones)
                unmatched = [p for p in papers if key in p["lanes"]
                             and (p["date"], p["url"]) not in represented]
                self.assertEqual(history.count("<li>"), len(direct) + len(milestones) + len(unmatched))
                for event in direct:
                    self.assertIn('href="#event-' + event["id"] + '"', history)
                for tool in landscape.get("tools", []):
                    row = html.split(f'<tr id="tool-{key}-{tool["id"]}">', 1)[1].split("</tr>", 1)[0]
                    links = re.findall(r'href="([^"]*)"', row)
                    self.assertEqual(len(links), len({tool["url"], tool["source"]}))
                    self.assertEqual(len(set(links)), len(links))


if __name__ == "__main__":
    unittest.main()
