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

    @patch("groups.get_members")
    @patch("groups.ui.header")
    def test_show_members(self, mock_header, mock_members):
        mock_members.return_value = [
                {"id" : "2", 
                 "username" : "Ammar", 
                 "email" : "ammarrasyad@contoh.com"}]

        group = {"id" : "1", "name" : "Kelompok suksesbersama", "leader_id" : "2"}

        with patch("builtins.print") as mock_print: 
            groups.show_members(group)

            mock_print.assert_any_call("Jumlah anggota : 1")

    @patch("groups.get_members")
    @patch("groups.ui.header")
    def test_show_members_empty(self, mock_header, mock_members):
        mock_members.return_value = []

        group = {"id" : "1", "name" : "Kelompok suksesbersama", "leader_id" : "2"}

        with patch("builtins.print") as mock_print:
            groups.show_members(group)

            mock_print.assert_any_call("Jumlah anggota : 0")
            mock_print.assert_any_call("Anggota belum ditemukan dalam grup ini.")

if __name__ == "__main__":
    unittest.main()