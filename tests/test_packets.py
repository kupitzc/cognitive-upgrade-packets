import json
import tempfile
import unittest
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path

import packet


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []
        self.links = []
        self.tags = []

    def handle_starttag(self, tag, attrs):
        props = dict(attrs)
        self.tags.append(tag)
        if "id" in props:
            self.ids.append(props["id"])
        if tag == "a":
            self.links.append(props["href"])


class PacketTests(unittest.TestCase):
    def setUp(self):
        self.example = packet.ROOT / "examples/camera-checkout.json"
        self.data = packet.load(self.example)
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.work = Path(temp.name)

    def test_finished_book_and_routes(self):
        html = packet.render(self.data["book"])
        self.assertEqual(html, self.example.with_suffix(".html").read_text(encoding="utf-8"))
        page = Page()
        page.feed(html)
        self.assertEqual(set(Counter(page.ids).values()), {1})
        self.assertTrue(all(link.startswith("#") and link[1:] in page.ids for link in page.links))
        self.assertEqual(set(page.ids), {link[1:] for link in page.links})
        for path in self.data["book"]["paths"]:
            self.assertIn(f"path-{path['id']}", page.ids)
        for value in self.data["assessment"].values():
            self.assertNotIn(value, html)

    def test_text_is_literal_and_unconnected(self):
        self.data["book"]["scene"] = '<script>alert(1)</script> {{TITLE}}'
        html = packet.render(self.data["book"])
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt; {{TITLE}}", html)
        page = Page()
        page.feed(html)
        self.assertFalse({"script", "form", "iframe", "img"}.intersection(page.tags))

    def test_invalid_branches(self):
        dst = self.work / "packet.json"
        for key, bad in (("id", "rewrite"), ("id", "count-kits"), ("id", '"bad'),
                         ("next_if_unhelpful", "change-the-view"),
                         ("next_if_unhelpful", "unknown"), ("choice", ""), ("try", 42)):
            with self.subTest(key=key, bad=bad):
                data = packet.load(self.example)
                data["book"]["paths"][1][key] = bad
                dst.write_text(json.dumps(data), encoding="utf-8")
                with self.assertRaises(ValueError):
                    packet.load(dst)

    def test_private_case_and_duplicate_inputs(self):
        folder = self.work / "case"
        packet.new_case(folder)
        self.assertEqual({p.name for p in folder.iterdir()},
                         {"packet.personal.json", "intake.md", "follow-up.md"})
        with self.assertRaisesRegex(ValueError, "assessment.episode"):
            packet.load(folder / "packet.personal.json")
        with self.assertRaises(FileExistsError):
            packet.new_case(folder)
        versioned = self.work / "versioned"
        (versioned / ".git").mkdir(parents=True)
        with self.assertRaisesRegex(ValueError, "outside version control"):
            packet.new_case(versioned / "case")
        dst = folder / "invalid.json"
        dst.write_text('{"version": 1, "version": 2}', encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            packet.load(dst)
