# -*- coding: utf-8 -*-
"""Phase 2 helper: untrack build.py generated HTML files after switching GitHub Pages to Actions.

Run ONLY AFTER GitHub Settings -> Pages -> Source is set to "GitHub Actions"
and the "Deploy Orbit to GitHub Pages" workflow has succeeded at least once.

Usage:
    python tools/untrack_generated.py           # dry run (shows what will change)
    python tools/untrack_generated.py --apply   # untrack from Git index & update .gitignore
"""
import argparse
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GITIGNORE = os.path.join(ROOT, ".gitignore")

GENERATED_FILES = [
    "arcgis.html",
    "bw-admin.html",
    "bw-talk.html",
    "competitions.html",
    "ebook.html",
    "guide.html",
    "index.html",
    "kaoyan-remote.html",
    "kaoyan.html",
    "maogai.html",
    "modules.html",
    "nature-geo.html",
    "nature-notes.html",
    "opensource.html",
    "probability.html",
    "python-guide.html",
    "python.html",
    "remote.html",
    "sem2-1.html",
    "sem2-2.html",
    "sem3-1.html",
    "sem3-2.html",
    "semesters.html",
    "zero-python.html",
    "zero-remote.html",
    "zero.html",
    "assets/opensource-data.js",
]

MARKER_START = "# generated site outputs (built by build.py and deployed via GitHub Actions)"
MARKER_END = "# end generated site outputs"


def tracked_targets():
    out = subprocess.check_output(["git", "-C", ROOT, "ls-files", "-z"]).split(b"\0")
    tracked = {p.decode("utf-8", errors="replace") for p in out if p}
    return [f for f in GENERATED_FILES if f in tracked]


def build_ignore_block():
    lines = [MARKER_START] + ["/" + f for f in GENERATED_FILES] + [MARKER_END]
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description="Untrack generated HTML outputs after switching Pages to Actions.")
    parser.add_argument("--apply", action="store_true", help="Actually untrack files from Git and update .gitignore")
    args = parser.parse_args()

    targets = tracked_targets()
    print("Tracked generated files:", len(targets))
    for f in targets:
        print("  -", f)

    if not args.apply:
        print("\nDry run only. After confirming GitHub Pages deploys via Actions, run:")
        print("  python tools/untrack_generated.py --apply")
        return

    if targets:
        subprocess.run(["git", "-C", ROOT, "rm", "--cached", "--"] + targets, check=True)

    current = open(GITIGNORE, encoding="utf-8").read() if os.path.exists(GITIGNORE) else ""
    if MARKER_START not in current:
        sep = "" if (not current or current.endswith("\n")) else "\n"
        updated = current + sep + "\n" + build_ignore_block()
        open(GITIGNORE, "w", encoding="utf-8", newline="\n").write(updated)
        print("Updated .gitignore with generated outputs block.")
    else:
        print(".gitignore already contains generated outputs block.")

    print("\nDone! Local HTML files were kept on disk for local preview.")
    print("Next step: commit via a PR branch and merge to main.")


if __name__ == "__main__":
    main()
