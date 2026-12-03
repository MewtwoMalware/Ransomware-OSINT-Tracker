import unittest
from unittest.mock import patch

from scripts import victim_tracker


class TestVictimQueue(unittest.TestCase):

    @patch("scripts.victim_tracker.save_json")
    @patch("scripts.victim_tracker.load_queue")
    def test_approved_new_victim_records_source(
        self, mock_load_queue, mock_save_json
    ):
        mock_load_queue.return_value = [
            {
                "group": "TestGroup",
                "victim": "New Victim",
                "source": "Example News",
                "source_url": "https://example.com/report",
                "review_status": "approved"
            }
        ]

        victims, added, duplicates = victim_tracker.process_queue(
            [], {}
        )

        self.assertEqual(added, 1)
        self.assertEqual(duplicates, 0)
        self.assertEqual(len(victims), 1)
        self.assertEqual(
            victims[0]["sources"][0]["source_name"],
            "Example News"
        )

    @patch("scripts.victim_tracker.save_json")
    @patch("scripts.victim_tracker.load_queue")
    def test_approved_duplicate_adds_source(
        self, mock_load_queue, mock_save_json
    ):
        existing = {
            "id": victim_tracker.create_id(
                "TestGroup", "Existing Victim"
            ),
            "group": "TestGroup",
            "victim": "Existing Victim",
            "source": "Manual",
            "source_url": ""
        }

        mock_load_queue.return_value = [
            {
                "group": "TestGroup",
                "victim": "Existing Victim",
                "source": "Example News",
                "source_url": "https://example.com/report",
                "review_status": "approved"
            }
        ]

        victims, added, duplicates = victim_tracker.process_queue(
            [existing], {}
        )

        self.assertEqual(added, 0)
        self.assertEqual(duplicates, 1)
        self.assertEqual(len(victims), 1)

        source_names = [
            source["source_name"]
            for source in existing["sources"]
        ]

        self.assertIn("Manual", source_names)
        self.assertIn("Example News", source_names)


if __name__ == "__main__":
    unittest.main()
