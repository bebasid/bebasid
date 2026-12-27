import unittest

from convert_request import bug_title, commands


class BugTitleTests(unittest.TestCase):
    def test_titles(self):
        for title, expected in (
            ("[REQ] example.com", "[BUG] example.com"),
            ("[req]example.com", "[BUG] example.com"),
            ("example.com", "[BUG] example.com"),
            ("[BUG] example.com", "[BUG] example.com"),
            ("[REQ] a [REQ] b", "[BUG] a [REQ] b"),
        ):
            with self.subTest(title=title):
                self.assertEqual(bug_title(title), expected)


class CommandTests(unittest.TestCase):
    def test_edit_then_comment(self):
        issue = {
            "number": 7,
            "title": '[REQ] --body "x" $(id)',
            "labels": [{"name": "request"}, {"name": "sites"}],
        }
        edit, comment = commands(issue, "example.com")
        self.assertEqual(edit, [
            "gh", "issue", "edit", "7", '--title=[BUG] --body "x" $(id)',
            "--add-label=bug", "--remove-label=request",
        ])
        self.assertEqual(comment[:4], ["gh", "issue", "comment", "7"])
        self.assertIn("`example.com`", comment[4])

    def test_removes_solver_label_when_present(self):
        issue = {
            "number": 7,
            "title": "[REQ] example.com",
            "labels": [{"name": "request"}, {"name": "solve-request"}],
        }
        edit = commands(issue, "example.com")[0]
        self.assertIn("--remove-label=request", edit)
        self.assertIn("--remove-label=solve-request", edit)


if __name__ == "__main__":
    unittest.main()
