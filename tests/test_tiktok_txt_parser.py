import unittest

from sentinel_core.tiktok_txt_parser import parse_tiktok_txt_lines, time_to_sort_order


class TestTikTokTxtParser(unittest.TestCase):
    def test_time_to_sort_order(self):
        self.assertEqual(time_to_sort_order("5h"), 0)
        self.assertEqual(time_to_sort_order("3d"), 3)
        self.assertEqual(time_to_sort_order("2w"), 14)
        self.assertEqual(time_to_sort_order("2-4"), 100)

    def test_parse_tiktok_blocks(self):
        lines = [
            "user_a",
            "Ini komentar pertama",
            "3d",
            "Reply",
            "11",
            "View 4 replies",
            "user_b",
            "Komentar kedua",
            "2h ago",
            "5",
            "View 1 repl",
        ]

        rows = parse_tiktok_txt_lines(lines)

        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["Username"], "user_a")
        self.assertEqual(rows[0]["Likes"], 11)
        self.assertEqual(rows[0]["Replies"], 4)
        self.assertEqual(rows[1]["Username"], "user_b")
        self.assertEqual(rows[1]["Likes"], 5)
        self.assertEqual(rows[1]["Replies"], 1)


if __name__ == "__main__":
    unittest.main()
