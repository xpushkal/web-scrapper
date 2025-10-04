import unittest
import sys
sys.path.insert(0, '../src')
from webscraper import GenericScraper, Record


class TestParser(unittest.TestCase):
    def setUp(self):
        self.s = GenericScraper()

    def test_parse_items_simple(self):
        html = """
        <div class="item"><h2 class="title">Hello</h2><a href="/x" class="link">Link</a></div>
        <div class="item"><h2 class="title">World</h2><a href="/y" class="link">Link</a></div>
        """
        fields = {"title": "h2.title", "url": "a.link@href"}
        records = self.s.parse_items(html, ".item", fields)
        self.assertEqual(len(records), 2)
        self.assertEqual(records[0].data["title"], "Hello")
        self.assertEqual(records[1].data["title"], "World")
        self.assertEqual(records[0].data["url"], "/x")


if __name__ == "__main__":
    unittest.main()
