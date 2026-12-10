import unittest
from unittest.mock import patch
import groups

class TestGroups(unittest.TestCase):

    @patch("groups.storage.read_rows")
    def test_is_member(self, mock_read):
        mock_read.return_value = [["1","2"]]
        self.assertTrue(groups.is_member("1","2"))

    @patch("groups.storage.read_rows")
    def test_is_not_member(self, mock_read):
        mock_read.return_value = [["1","2"]]
        self.assertFalse(groups.is_member("1","3"))

    @patch("groups.storage.read_rows")
    def test_get_user_groups(self, mock_read):
        mock_read.side_effect = [[["1", "2"]], [["1", "Kelompok melati", "2", "harumSekaliABC"]]]
        result = groups.get_user_groups("2")
        self.assertEqual(len(result), 1)
        self.assertTrue(result[0]["is_leader"])

    @patch("groups.auth.get_user")
    @patch("groups.storage.read_rows")
    def test_get_members(self, mock_read, mock_user):
        mock_read.return_value = [["1", "2"]]
        mock_user.return_value = {
            "id" : "2",
            "username" : "Ammar",
            "email" : "ammarrasyad@contoh.com"
        }
        result = groups.get_members("1")

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["username"], "Ammar")

if __name__ == "__main__":
    unittest.main()