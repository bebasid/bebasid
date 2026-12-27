"""Turn a site request issue into a bug report using the GitHub CLI.

Usage: python convert_request.py "$GITHUB_EVENT_PATH" domain.com

Needs GH_TOKEN and GH_REPO in the environment. The issue is left open.
"""

import json
import re
import subprocess
import sys
from pathlib import Path


REQUEST_LABELS = ("request", "solve-request")
COMMENT = (
    "Domain `{domain}` sudah ada di daftar BEBASID, jadi permintaan ini diubah "
    "menjadi laporan bug. Subdomain diproses sebagai domain induknya.\n\n"
    "Pastikan hosts yang Anda gunakan sudah versi terbaru. Jika situs masih "
    "belum bisa diakses, tuliskan alamat dan pesan error yang muncul di sini."
)


def bug_title(title):
    title = re.sub(r"^\s*\[REQ\]\s*", "", title, flags=re.IGNORECASE).strip()
    if re.match(r"\[BUG\]", title, re.IGNORECASE):
        return title
    return "[BUG] " + title


def commands(issue, domain):
    number = str(issue["number"])
    edit = [
        "gh", "issue", "edit", number,
        "--title=" + bug_title(issue["title"]),
        "--add-label=bug",
    ]
    current = {label["name"] for label in issue.get("labels", ())}
    edit += ["--remove-label=" + name for name in REQUEST_LABELS if name in current]
    comment = [
        "gh", "issue", "comment", number, "--body=" + COMMENT.format(domain=domain)
    ]
    return [edit, comment]


def main(argv):
    if len(argv) != 3:
        raise SystemExit(__doc__)
    event = json.loads(Path(argv[1]).read_text(encoding="utf-8"))
    for command in commands(event["issue"], argv[2]):
        subprocess.run(command, check=True)


if __name__ == "__main__":
    main(sys.argv)
