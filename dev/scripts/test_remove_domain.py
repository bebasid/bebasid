import unittest

from remove_domain import remove_domain


HOSTS = (
    "# [abc.com]\r\n"
    "1.1.1.1 abc.com\r\n"
    "1.1.1.2 www.abc.com\r\n"
    "\r\n"
    "# [xabc.com]\n"
    "2.2.2.2 xabc.com\n"
    "2.2.2.3 abc.com.evil.net\n"
    "2.2.2.4 abcxcom.net\n"
    "# note about abc.com\n"
    "127.0.0.1 ads.abc.com\n"
)


class RemoveDomainTests(unittest.TestCase):
    def test_only_exact_domain_and_subdomains_are_removed(self):
        text, removed = remove_domain(HOSTS, "ABC.com.")
        self.assertEqual(removed, 4)
        self.assertEqual(
            text,
            "\r\n"
            "# [xabc.com]\n"
            "2.2.2.2 xabc.com\n"
            "2.2.2.3 abc.com.evil.net\n"
            "2.2.2.4 abcxcom.net\n"
            "# note about abc.com\n",
        )

    def test_plain_domainlist(self):
        text, removed = remove_domain("xvideos.com\njavxxxvideos.com\nxnxx.com\n", "xvideos.com")
        self.assertEqual(removed, 1)
        self.assertEqual(text, "javxxxvideos.com\nxnxx.com\n")


if __name__ == "__main__":
    unittest.main()
