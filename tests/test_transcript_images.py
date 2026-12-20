"""Verify the reviewed transcript image boundary with the standard library."""
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "viewer"))
import build


class TranscriptTest(unittest.TestCase):
    def setUp(self):
        self.manifest = json.loads((build.HERE / "public-sources.json").read_bytes())
        self.images = build.transcript_images(build.ROOT, self.manifest)
        self.raw = (build.ROOT / build.TRANSCRIPT).read_text()

    def render(self, raw):
        intro, content, _ = build.render(build.TRANSCRIPT, raw, self.manifest, set(), set(), self.images)
        return intro + content

    def test_rejects_other_sources_and_missing_placement(self):
        for replacement in ("../model.jpg", "https://example.com/model.jpg",
                            "data:image/svg+xml,test", "assets/adversarial-engineering/other.jpg"):
            with self.subTest(replacement=replacement), self.assertRaises(ValueError):
                self.render(self.raw.replace("assets/adversarial-engineering/model.jpg", replacement))
        with self.assertRaises(ValueError):
            self.render(self.raw.replace("![The adversarial engineering model]", "[Model]"))

    def test_requires_reviewed_hash(self):
        self.manifest[build.TRANSCRIPT_IMAGES[0]] = "0" * 64
        with self.assertRaises(ValueError):
            build.transcript_images(build.ROOT, self.manifest)

    def test_literal_markup_and_unrelated_markdown(self):
        html = self.render(self.raw + '\n<svg onload="example"></svg>\n*<img src=x>*')
        self.assertEqual(html.count('<img '), 7)
        self.assertIn('&lt;svg', html)
        self.assertIn('<em>&lt;img src=x&gt;</em>', html)
        self.assertEqual(build.inline('![sample](https://example.com/x.jpg)', 'other.md', {}, set()), 'sample')


if __name__ == '__main__':
    unittest.main()
