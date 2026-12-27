"""Print "true" if a domain is already listed in hosts-style or plain lists.

Usage: python domain_exists.py domain.com dev/domainlist releases/hosts

Uses the same matching as remove_domain.py, so "true" means the bug solver has
something to replace. Ad-block entries that point to a loopback or null address
do not count: they block the domain instead of unblocking it.
"""

import sys
from pathlib import Path

from remove_domain import line_hostname, matches


BLOCK_ADDRESSES = {"0.0.0.0", "127.0.0.1", "::1"}


def domain_exists(text, domain):
    domain = domain.strip().rstrip(".").lower()
    for line in text.splitlines():
        hostname = line_hostname(line)
        if hostname is None or not matches(hostname, domain):
            continue
        if line.split()[0] not in BLOCK_ADDRESSES:
            return True
    return False


def main(argv):
    if len(argv) < 3 or not argv[1].strip():
        raise SystemExit(__doc__)
    found = any(
        domain_exists(Path(name).read_text(encoding="utf-8"), argv[1])
        for name in argv[2:]
    )
    print("true" if found else "false")


if __name__ == "__main__":
    main(sys.argv)
