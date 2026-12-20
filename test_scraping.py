import csv
import os
from pathlib import Path
import runpy
import tempfile
import unittest
from unittest.mock import Mock, patch


SCRIPT = Path(__file__).resolve().parent / "scripts" / "scraping.py"


@patch.dict(os.environ, {"EDA_X_PROVIDER": "blipbird", "EDA_X_USERNAME": "@desk",
                         "BLIPBIRD_API_KEY": "test"}, clear=True)
@patch("time.sleep")
@patch("requests.get")
class TimelineTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(tmp.name)
        self.csv = Path("desk_tweets.csv")

    def test_nested_tweets_and_csv_columns(self, get, sleep):
        get.return_value.status_code = 200
        get.return_value.json.return_value = {"status": "success", "data": {"tweets": [
            {"id": "42", "text": "first\nsecond", "createdAt": "Wed Oct 10 20:19:24 +0000 2018"}
        ]}}
        runpy.run_path(str(SCRIPT))
        with self.csv.open(encoding="utf-8") as stream:
            row = next(csv.DictReader(stream))
        self.assertEqual((row["id"], row["text"]), ("42", "first second"))
        self.assertIn("2018", row["createdAt"])
        self.assertEqual(get.call_args.args[0], "https://api.blipbird.com/twitter/user/last_tweets")
        self.assertEqual(get.call_args.kwargs["headers"]["X-API-Key"], "test")
        self.assertFalse(get.call_args.kwargs["allow_redirects"])

    def test_failed_second_page_preserves_previous_file(self, get, sleep):
        self.csv.write_text("prior")
        first = Mock(status_code=200)
        first.json.return_value = {"status": "success", "tweets": [{"id": "1"}],
                                   "has_next_page": True, "next_cursor": "more"}
        get.side_effect = [first, Mock(status_code=429)]
        with self.assertRaisesRegex(SystemExit, "429"):
            runpy.run_path(str(SCRIPT))
        self.assertEqual(get.call_args.kwargs["params"]["cursor"], "more")
        self.assertEqual(self.csv.read_text(), "prior")

    def test_missing_key_never_reads_legacy_settings(self, get, sleep):
        del os.environ["BLIPBIRD_API_KEY"]
        with self.assertRaisesRegex(SystemExit, "BLIPBIRD_API_KEY"):
            runpy.run_path(str(SCRIPT))
        get.assert_not_called()
