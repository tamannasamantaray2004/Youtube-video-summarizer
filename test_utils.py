import unittest

from utils import extract_video_id, normalize_watch_url


VIDEO_ID = "dQw4w9WgXcQ"


class TestExtractVideoId(unittest.TestCase):
    def test_watch_url(self):
        self.assertEqual(extract_video_id(f"https://www.youtube.com/watch?v={VIDEO_ID}"), VIDEO_ID)

    def test_time_before_v(self):
        url = f"https://www.youtube.com/watch?t=30&v={VIDEO_ID}&feature=share"
        self.assertEqual(extract_video_id(url), VIDEO_ID)

    def test_short_url_with_extra_params(self):
        self.assertEqual(extract_video_id(f"https://youtu.be/{VIDEO_ID}?t=10"), VIDEO_ID)

    def test_shorts_and_embed(self):
        self.assertEqual(extract_video_id(f"https://www.youtube.com/shorts/{VIDEO_ID}"), VIDEO_ID)
        self.assertEqual(extract_video_id(f"https://www.youtube.com/embed/{VIDEO_ID}"), VIDEO_ID)

    def test_live_and_mobile(self):
        self.assertEqual(extract_video_id(f"https://m.youtube.com/live/{VIDEO_ID}"), VIDEO_ID)

    def test_bare_id(self):
        self.assertEqual(extract_video_id(VIDEO_ID), VIDEO_ID)

    def test_invalid_inputs(self):
        for bad in ("", None, "hello", "https://example.com/watch?v=123"):
            self.assertIsNone(extract_video_id(bad))

    def test_normalize_watch_url(self):
        self.assertEqual(
            normalize_watch_url(VIDEO_ID),
            f"https://www.youtube.com/watch?v={VIDEO_ID}",
        )


if __name__ == "__main__":
    unittest.main()
