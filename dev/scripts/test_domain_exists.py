import unittest

from domain_exists import domain_exists


HOSTS = "\r\n".join((
    "# Optional",
    "# 142.250.4.113 commented.com",
    "# [header.com]",
    "1.2.3.4 www.header.com",
    "1.2.3.4 cdn.noheader.com",
    "0.0.0.0 ads.blocked.com",
    "127.0.0.1 blocked.com",
    "0.0.0.0 ads.mixed.com",
    "1.2.3.4 mixed.com",
    "",
))


class DomainExistsTests(unittest.TestCase):
    def test_listed_domains(self):
        for domain in ("header.com", "HEADER.com.", "noheader.com", "mixed.com"):
            with self.subTest(domain=domain):
                self.assertTrue(domain_exists(HOSTS, domain))

    def test_unlisted_commented_and_blocked_domains(self):
        for domain in ("new.com", "er.com", "commented.com", "blocked.com"):
            with self.subTest(domain=domain):
                self.assertFalse(domain_exists(HOSTS, domain))

    def test_plain_domainlist(self):
        text = "xvideos.com\ni.ibb.co\n"
        self.assertTrue(domain_exists(text, "xvideos.com"))
        self.assertTrue(domain_exists(text, "ibb.co"))
        self.assertFalse(domain_exists(text, "videos.com"))


if __name__ == "__main__":
    unittest.main()
