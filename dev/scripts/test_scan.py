import socket
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import scan


POOL = {"152.233.100.{0}".format(i) for i in range(1, 16)}
OWN_RECORDS = {
    "static.xnxx.com": ["69.55.51.14", "69.55.51.210"],
    "researcher-data.xnxx.com": ["79.127.170.246"],
    "plain.org": ["93.184.216.34"],
    "internal.xnxx.com": ["10.189.10.146"],
    "dual.xnxx.com": ["172.16.9.20", "8.8.8.8"],
}


def fake_dns(wildcard_domains):
    def gethostbyname_ex(hostname):
        if hostname in OWN_RECORDS:
            return hostname, [], OWN_RECORDS[hostname]
        for domain in wildcard_domains:
            if hostname == domain or hostname.endswith("." + domain):
                return hostname, [], sorted(POOL)
        raise socket.gaierror("NXDOMAIN")

    return gethostbyname_ex


class WildcardTests(unittest.TestCase):
    def test_wildcard_ips_detects_pool_or_nothing(self):
        with mock.patch.object(scan, "gethostbyname_ex", fake_dns(["xnxx.com"])):
            self.assertEqual(scan.wildcard_ips("xnxx.com"), POOL)
            self.assertEqual(scan.wildcard_ips("plain.org"), set())

    def test_is_wildcard_only(self):
        check = scan.is_wildcard_only
        self.assertTrue(check("junk.a.xnxx.com", POOL, "xnxx.com", POOL))
        self.assertTrue(check("x.xnxx.com", {"152.233.100.3"}, "xnxx.com", POOL))
        self.assertFalse(check("xnxx.com", POOL, "xnxx.com", POOL))
        self.assertFalse(check("www.xnxx.com", POOL, "xnxx.com", POOL))
        self.assertFalse(check("static.xnxx.com", {"69.55.51.14"}, "xnxx.com", POOL))
        self.assertFalse(check("mixed.xnxx.com", {"152.233.100.3", "1.2.3.4"}, "xnxx.com", POOL))
        self.assertFalse(check("junk.xnxx.com", POOL, "xnxx.com", set()))
        self.assertFalse(check("junk.xnxx.com", POOL, None, POOL))


class ExecuteTests(unittest.TestCase):
    def run_scan(self, hostnames, domain, wildcard_domains):
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "list").write_text("\n".join(hostnames), encoding="utf-8")
            with mock.patch.object(scan, "path", [tmp]), mock.patch.object(
                scan, "gethostbyname_ex", fake_dns(wildcard_domains)
            ), mock.patch("builtins.print"):
                scan.execute("list", domain)
            return Path(tmp, "hosts-list").read_text(encoding="utf-8")

    def test_wildcard_junk_is_dropped(self):
        result = self.run_scan(
            [
                "xnxx.com",
                "www.xnxx.com",
                "static.xnxx.com",
                "games-direct.xnxx.com",
                "researcher-data.xnxx.com",
                "xnxx.comwxnxxww.xnxx.com",
                "internal.xnxx.com",
                "dual.xnxx.com",
            ],
            "xnxx.com",
            ["xnxx.com"],
        )
        hosts = {line.split()[1] for line in result.splitlines() if line and not line.startswith("#")}
        self.assertEqual(
            hosts,
            {"xnxx.com", "www.xnxx.com", "static.xnxx.com", "researcher-data.xnxx.com", "dual.xnxx.com"},
        )
        self.assertIn("8.8.8.8 dual.xnxx.com", result)
        self.assertIn("# [xnxx.com]", result)

    def test_no_domain_or_no_wildcard_keeps_everything(self):
        names = ["plain.org", "a.plain.org"]
        for domain in (None, "plain.org"):
            result = self.run_scan(names, domain, ["a.plain.org"])
            self.assertIn("a.plain.org", result)
            self.assertIn("93.184.216.34 plain.org\n", result)


if __name__ == "__main__":
    unittest.main()
