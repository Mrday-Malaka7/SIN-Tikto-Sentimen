import unittest

from bs4 import BeautifulSoup

from sentinel_core.tiktok_html_parser import (
    extract_tiktok_comments_from_soup,
    extract_tiktok_meta,
    parse_canonical_info,
)


class TestTikTokHtmlParser(unittest.TestCase):
    def test_parse_canonical_info(self):
        username, video_id = parse_canonical_info(
            "https://www.tiktok.com/@sumselfiveminutes/photo/7602328798327098644"
        )
        self.assertEqual(username, "sumselfiveminutes")
        self.assertEqual(video_id, "7602328798327098644")

    def test_extract_meta_and_comments(self):
        html = """
        <html>
            <head>
                <meta property=\"og:title\" content=\"Judul Uji\" />
                <meta property=\"og:description\" content=\"Deskripsi Uji\" />
                <meta name=\"keywords\" content=\"a,b,c\" />
                <link rel=\"canonical\" href=\"https://www.tiktok.com/@userx/photo/123456\" />
            </head>
            <body>
                <div class=\"DivCommentItemWrapper\">
                    <a href=\"https://www.tiktok.com/@alpha\">@alpha</a>
                    <span class=\"TUXText\">komentar alpha</span>
                    <span style=\"color: var(--ui-text-placeholder)\">2d</span>
                </div>
                <div class=\"DivCommentItemWrapper\">
                    <a href=\"https://www.tiktok.com/@alpha\">@alpha</a>
                    <span class=\"TUXText\">komentar alpha</span>
                    <span style=\"color: var(--ui-text-placeholder)\">2d</span>
                </div>
            </body>
        </html>
        """
        soup = BeautifulSoup(html, "html.parser")

        meta = extract_tiktok_meta(soup)
        comments = extract_tiktok_comments_from_soup(soup, "")

        self.assertEqual(meta["title"], "Judul Uji")
        self.assertEqual(meta["keywords"], "a,b,c")
        self.assertEqual(len(comments), 1)
        self.assertEqual(comments[0]["user"], "@alpha")
        self.assertEqual(comments[0]["comment"], "komentar alpha")


if __name__ == "__main__":
    unittest.main()
