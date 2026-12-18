"""Remove a domain and its subdomains from hosts-style or plain domain lists.

Usage: python remove_domain.py domain.com releases/hosts [dev/domainlist ...]

A line is removed when its hostname is the domain itself or one of its
subdomains: "# [host]" group headers, "IP host" entries, and plain "host"
lines. Other lines, and the file's line endings, are kept as they are.
"""

import sys
from pathlib import Path


def matches(hostname, domain):
    hostname = hostname.strip().rstrip(".").lower()
    return hostname == domain or hostname.endswith("." + domain)


def line_hostname(line):
    text = line.strip()
    if text.startswith("# [") and "]" in text:
        return text[3:text.index("]")]
    if not text or text.startswith("#"):
        return None
    parts = text.split()
    return parts[1] if len(parts) >= 2 else parts[0]


def remove_domain(text, domain):
    domain = domain.strip().rstrip(".").lower()
    kept, removed = [], 0
    for line in text.splitlines(keepends=True):
        hostname = line_hostname(line)
        if hostname is not None and matches(hostname, domain):
            removed += 1
        else:
            kept.append(line)
    return "".join(kept), removed


def main(argv):
    if len(argv) < 3:
        raise SystemExit(__doc__)
    domain = argv[1]
    for name in argv[2:]:
        path = Path(name)
        text, removed = remove_domain(path.read_bytes().decode("utf-8"), domain)
        path.write_bytes(text.encode("utf-8"))
        print("{0}: removed {1} line(s) for {2}".format(name, removed, domain))


if __name__ == "__main__":
    main(sys.argv)
