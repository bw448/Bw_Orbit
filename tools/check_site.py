# -*- coding: utf-8 -*-
"""Validate Orbit data files, local links, secrets, and repo size.

Run: python tools/check_site.py
     python tools/check_site.py --pr-base FETCH_HEAD   (CI PR diff guard)
Exit code 1 if any hard error is found.
"""
import argparse
import base64
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ERRORS = []
WARNS = []

PR_FILE_LIMIT_MB = 15.0
REPO_WARN_LIMIT_MB = 800.0
REPO_HARD_LIMIT_MB = 950.0

SECRET_PATTERNS = [
    ("API key (sk-...)", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b")),
    ("GitHub classic token", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}\b")),
    ("GitHub fine-grained token", re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}\b")),
    ("Tencent Cloud SecretId", re.compile(r"\bAKID[A-Za-z0-9]{20,}\b")),
    ("Private key block", re.compile(r"-----BEGIN (?:RSA |EC |DSA |OPENSSH )?PRIVATE KEY-----")),
    (
        "Hardcoded secret assignment",
        re.compile(r"""(?i)(?:secret_?key|secret_?id|service_role)\s*[:=]\s*["'][A-Za-z0-9+/=_-]{16,}["']"""),
    ),
]


def err(msg):
    ERRORS.append(msg)


def warn(msg):
    WARNS.append(msg)


def load(name):
    path = os.path.join(ROOT, "src", name)
    try:
        return json.load(open(path, encoding="utf-8"))
    except Exception as e:
        err("%s: %s" % (name, e))
        return None


def check_arcgis():
    d = load("arcgis_bank.json")
    if not d:
        return
    ids = set()
    for x in d.get("bank", []):
        qid = x.get("id", "")
        if qid in ids:
            err("arcgis duplicate id " + qid)
        ids.add(qid)
        if x.get("type") == "fill":
            if x.get("q", "").count("____") != len(x.get("answers", [])):
                err("arcgis %s blank/answer mismatch" % qid)
        elif x.get("type") == "single":
            if not isinstance(x.get("answer"), int) or not 0 <= x["answer"] < len(x.get("options", [])):
                err("arcgis %s bad answer index" % qid)
        elif x.get("type") == "multi":
            opts = x.get("options", [])
            ans = x.get("answer")
            if not isinstance(ans, list) or not ans or any(not isinstance(i, int) or not 0 <= i < len(opts) for i in ans):
                err("arcgis %s bad multi answer" % qid)
        elif x.get("type") == "judge":
            if not isinstance(x.get("answer"), bool):
                err("arcgis %s judge answer not bool" % qid)
        if len(x.get("options", [])) not in (0, 4):
            warn("arcgis %s has %d options" % (qid, len(x.get("options", []))))
    for arr, name in (("short", "short"), ("analysis", "analysis")):
        for x in d.get(arr, []):
            if not x.get("q") or not x.get("answer"):
                err("arcgis %s %s missing q/answer" % (name, x.get("id")))
    multi_n = sum(1 for x in d.get("bank", []) if x.get("type") == "multi")
    print("arcgis:", len(d.get("bank", [])), "objective (multi=%d)," % multi_n, len(d.get("short", [])), "short,", len(d.get("analysis", [])), "analysis,", len(d.get("terms", [])), "terms")


def check_maogai():
    d = load("maogai_bank.json")
    if d:
        ids = set()
        for x in d.get("items", []):
            qid = x.get("id", "")
            if qid in ids:
                err("maogai duplicate id " + qid)
            ids.add(qid)
            if len(x.get("options", [])) != 4:
                err("maogai %s has %d options" % (qid, len(x.get("options", []))))
            if not x.get("answer") or max(x["answer"]) >= len(x.get("options", [])):
                err("maogai %s bad answer index" % qid)
            if not x.get("q", "").strip():
                err("maogai %s empty stem" % qid)
        print("maogai:", len(d.get("items", [])), "items", d.get("meta", {}))
    s = load("maogai_special.json")
    if s:
        if len(s.get("real", [])) != s.get("meta", {}).get("real"):
            err("maogai_special real != meta.real")
        for x in s.get("real", []):
            if len(x.get("options", [])) != 4 or not x.get("answer"):
                err("maogai_special %s bad options/answer" % x.get("id"))
        print("maogai special:", len(s.get("points", [])), "points,", len(s.get("real", [])), "real,", len(s.get("confusions", [])), "confusions")
    e = load("maogai_essay.json")
    if e:
        if len(e.get("items", [])) < 100:
            err("maogai_essay too few items")
        for x in e.get("items", []):
            if not x.get("q") or not x.get("points"):
                err("maogai_essay %s missing q/points" % x.get("id"))
        print("maogai essays:", len(e.get("items", [])), "items")
    m = load("maogai_materials.json")
    if m:
        rds = m.get("readings", [])
        cases = m.get("cases", [])
        if not rds or not cases:
            err("maogai_materials missing readings/cases")
        for ch in rds:
            for it in ch.get("items", []):
                if not it.get("title") or not it.get("excerpts"):
                    err("maogai_materials reading %s missing title/excerpts" % it.get("id"))
        for c in cases:
            if not c.get("materials") or not c.get("questions"):
                err("maogai_materials case %s missing materials/questions" % c.get("id"))
            for q in c.get("questions", []):
                if not q.get("q") or not q.get("points"):
                    err("maogai_materials case %s bad question" % c.get("id"))
        lit_n = sum(len(ch.get("items", [])) for ch in rds)
        print("maogai materials:", lit_n, "readings,", len(cases), "cases")


def check_course_bank(name):
    d = load(name)
    if not d:
        return
    ids = set()
    for x in d.get("items", []):
        qid = x.get("id", "")
        if qid in ids:
            err("%s duplicate id %s" % (name, qid))
        ids.add(qid)
        t = x.get("type")
        if t == "fill":
            if x.get("q", "").count("____") != len(x.get("answers", [])):
                err("%s %s blank/answer mismatch" % (name, qid))
        elif t in ("single", "multi"):
            opts = x.get("options", [])
            ans = x.get("answer", [])
            if len(opts) != 4:
                err("%s %s has %d options" % (name, qid, len(opts)))
            if not ans or any(not isinstance(i, int) or not 0 <= i < len(opts) for i in ans):
                err("%s %s bad answer index" % (name, qid))
            if t == "single" and len(ans) != 1:
                err("%s %s single answer not one index" % (name, qid))
        elif t == "judge":
            if not isinstance(x.get("answer"), bool):
                err("%s %s judge answer not bool" % (name, qid))
        else:
            err("%s %s unknown type %r" % (name, qid, t))
        if not x.get("q", "").strip():
            err("%s %s empty stem" % (name, qid))
    print(name + ":", len(d.get("items", [])), "items")


def check_appendix():
    path = os.path.join(ROOT, "assets", "rs-appendix-data.js")
    if not os.path.exists(path):
        err("missing assets/rs-appendix-data.js")
        return
    text = open(path, encoding="utf-8").read()
    try:
        data = json.loads(text[text.index("{"):text.rindex(";")])
    except Exception as e:
        err("rs-appendix-data.js: %s" % e)
        return
    ids = set()
    for key in ("app3", "app4"):
        for x in data.get(key, []):
            qid = x.get("id", "")
            if not qid or qid in ids:
                err("appendix duplicate/empty id %r" % qid)
            ids.add(qid)
            if key == "app3":
                if not (x.get("abbr") or x.get("en")) or not x.get("zh"):
                    warn("appendix %s missing prompt/answer" % qid)
            else:
                if not x.get("en") or not x.get("zh"):
                    err("appendix %s missing en/zh" % qid)
            if not isinstance(x.get("page"), int):
                err("appendix %s page not int" % qid)
    print("appendix:", len(data.get("app3", [])), "app3 +", len(data.get("app4", [])), "app4 =", len(data.get("app3", [])) + len(data.get("app4", [])))


def check_python():
    qs = load("python_questions.json")
    if qs is None:
        return
    if not isinstance(qs, list) or len(qs) != 599:
        err("python questions != 599: %r" % (len(qs) if isinstance(qs, list) else type(qs).__name__))
        return
    ids = set()
    by_id = {}
    for q in qs:
        qid = q.get("id", "")
        if qid in ids:
            err("python duplicate id " + qid)
        ids.add(qid)
        by_id[qid] = q
        opts = q.get("options")
        if q.get("type") == "single":
            if not isinstance(opts, list) or not opts:
                err("python %s missing options" % qid)
            else:
                a = q.get("a")
                if isinstance(a, bool) or not isinstance(a, int) or not 0 <= a < len(opts):
                    err("python %s bad single answer index %r" % (qid, a))
        elif q.get("type") == "multiple":
            ans = q.get("a")
            if not isinstance(opts, list) or not opts:
                err("python %s missing options" % qid)
            elif (not isinstance(ans, list) or not ans
                  or len(set(ans)) != len(ans)
                  or any(isinstance(i, bool) or not isinstance(i, int) or not 0 <= i < len(opts) for i in ans)):
                err("python %s bad multiple answer index %r" % (qid, ans))
    # Guard against stale downloadable papers in assets/papers/
    papers_dir = os.path.join(ROOT, "assets", "papers")
    if os.path.isdir(papers_dir):
        import zipfile
        import xml.etree.ElementTree as ET
        paper_files = ["paper-%02d" % n for n in range(1, 11)] + ["python-all-papers"]
        for stem in paper_files:
            dp = os.path.join(papers_dir, stem + ".docx")
            pp = os.path.join(papers_dir, stem + ".pdf")
            if not os.path.isfile(dp):
                err("python missing %s.docx" % stem)
                continue
            if not os.path.isfile(pp):
                err("python missing %s.pdf" % stem)
            try:
                with zipfile.ZipFile(dp) as zf:
                    xml_bytes = zf.read("word/document.xml")
                text = "".join(ET.fromstring(xml_bytes).itertext())
                if "原卷合并作答" in text:
                    err("python %s.docx contains stale '原卷合并作答' — run tools/make_python_papers.py" % stem)
            except Exception as e:
                err("python %s.docx unreadable: %s" % (stem, e))
    print("python:", len(qs), "questions")
    t = load("python_topics.json")
    if t and sum(t.get("counts", {}).values()) != 599:
        warn("python_topics counts sum %d != 599" % sum(t.get("counts", {}).values()))
    g = load("python_guide.json")
    if g and g.get("recall"):
        rec_items = [it for grp in g["recall"].get("groups", []) for it in grp.get("items", [])]
        for it in rec_items:
            if not it.get("q") or not it.get("answer"):
                err("python_guide recall missing q/answer: %r" % (it.get("num"),))
        print("python recall:", len(rec_items), "items")


def check_links():
    pages = [f for f in os.listdir(ROOT) if f.endswith(".html") and not f.startswith("_qa")]
    missing = 0
    for page in pages:
        text = open(os.path.join(ROOT, page), encoding="utf-8").read()
        for m in re.finditer(r'(?:href|src)="([^"]+)"', text):
            url = m.group(1)
            if not url or url.startswith(("#", "http", "mailto:", "javascript:", "data:")):
                continue
            if any(ch in url for ch in "'\"+{}"):
                continue
            url = url.split("#")[0].split("?")[0]
            if not url:
                continue  # same-page link with only ?query / #hash
            if not os.path.exists(os.path.join(ROOT, url)):
                # PDFs/DOCX may intentionally live only in a GitHub release
                if re.search(r"\.(pdf|docx|zip|mp4)$", url, re.I):
                    warn("%s -> missing download %s" % (page, url))
                else:
                    err("%s -> missing %s" % (page, url))
                    missing += 1
    print("links:", len(pages), "pages checked,", missing, "missing")


TEXT_EXTS = {".html", ".js", ".mjs", ".cjs", ".css", ".json", ".py", ".md", ".yml", ".yaml", ".sql", ".txt", ".webmanifest", ".svg"}
VENDOR_ASSET_DIRS = {"codemirror", "pdfjs", "_generated_unused", "courses"}
MAX_TEXT_SCAN_BYTES = 2 * 1024 * 1024


def _iter_dir_text_files(base_dir, prefix="", skip_dirs=()):
    if not os.path.isdir(base_dir):
        return
    skip_set = set(skip_dirs)
    for dirpath, dirnames, filenames in os.walk(base_dir, followlinks=False):
        dirnames[:] = sorted(d for d in dirnames if d not in skip_set)
        for name in sorted(filenames):
            if os.path.splitext(name)[1].lower() not in TEXT_EXTS:
                continue
            full = os.path.join(dirpath, name)
            if os.path.islink(full):
                continue
            try:
                if os.path.getsize(full) > MAX_TEXT_SCAN_BYTES:
                    continue
            except OSError:
                continue
            rel = os.path.relpath(full, base_dir).replace("\\", "/")
            if prefix:
                rel = prefix + "/" + rel
            if rel == "tools/check_site.py":
                continue
            yield rel, full


def _iter_text_files(site_dir=None):
    seen = set()
    for rel in ("build.py", "sw.js", "manifest.webmanifest", "robots.txt", "README.md", "CONTRIBUTING.md"):
        full = os.path.join(ROOT, rel)
        if os.path.isfile(full) and not os.path.islink(full):
            seen.add(rel)
            yield rel, full

    for folder, skips in (
        ("src", ("__pycache__", ".git")),
        ("assets", VENDOR_ASSET_DIRS | {"__pycache__", ".git"}),
        ("tools", ("__pycache__", ".git")),
        (".github", (".git",)),
        ("cloudbase", (".git",)),
    ):
        for rel, full in _iter_dir_text_files(os.path.join(ROOT, folder), folder, skips):
            if rel not in seen:
                seen.add(rel)
                yield rel, full

    if site_dir:
        site_abs = os.path.abspath(os.path.join(ROOT, site_dir))
        for rel, full in _iter_dir_text_files(site_abs, site_dir.rstrip("/"), VENDOR_ASSET_DIRS):
            yield rel, full


def check_symlinks(site_dir=None):
    if os.path.isdir(os.path.join(ROOT, ".git")):
        try:
            out = subprocess.check_output(["git", "-C", ROOT, "ls-files", "-s", "-z"], stderr=subprocess.DEVNULL)
            for rec in out.split(b"\0"):
                if not rec:
                    continue
                if rec.startswith(b"120000 "):
                    path_part = rec.split(b"\t", 1)[-1].decode("utf-8", errors="replace")
                    err("security: git-tracked symlink is forbidden: %s" % path_part)
        except Exception as e:
            err("security: failed to check git symlinks (%s)" % e)

    for check_root in [os.path.join(ROOT, "assets")] + ([os.path.abspath(os.path.join(ROOT, site_dir))] if site_dir else []):
        if not os.path.isdir(check_root):
            continue
        for dirpath, dirnames, filenames in os.walk(check_root, followlinks=False):
            for name in list(dirnames) + list(filenames):
                full = os.path.join(dirpath, name)
                if os.path.islink(full):
                    rel = os.path.relpath(full, ROOT).replace("\\", "/")
                    err("security: symlink is forbidden in published tree: %s" % rel)


def _check_cloudbase_jwt(cb_path, label):
    if not os.path.isfile(cb_path):
        err("security: missing %s" % label)
        return
    cb_text = open(cb_path, encoding="utf-8", errors="ignore").read()
    key_matches = re.findall(r'\bkey\s*:\s*["\']([^"\']+)["\']', cb_text)
    jwt_matches = re.findall(r"eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+", cb_text)
    if len(key_matches) != 1 or not jwt_matches:
        err("security: %s must contain exactly one anon JWT key" % label)
        return
    tokens = list(dict.fromkeys(key_matches + jwt_matches))
    for tok in tokens:
        parts = tok.split(".")
        if len(parts) != 3:
            err("security: %s contains malformed JWT token" % label)
            continue
        payload_b64 = parts[1] + ("=" * (-len(parts[1]) % 4))
        try:
            payload = json.loads(base64.urlsafe_b64decode(payload_b64).decode("utf-8"))
        except Exception as e:
            err("security: %s JWT payload could not be decoded (%s)" % (label, e))
            continue
        role = payload.get("role")
        sub = payload.get("sub")
        if role != "anon" or sub != "anon" or payload.get("is_system_admin"):
            err("security: %s JWT must have role=anon, sub=anon, is_system_admin=false (got role=%r sub=%r admin=%r)" % (
                label, role, sub, payload.get("is_system_admin")
            ))


def check_secrets(site_dir=None):
    checked = 0
    for rel, full in _iter_text_files(site_dir=site_dir):
        try:
            text = open(full, encoding="utf-8", errors="ignore").read()
        except OSError:
            continue
        checked += 1
        for label, pat in SECRET_PATTERNS:
            if pat.search(text):
                err("security: possible %s found in %s" % (label, rel))

    _check_cloudbase_jwt(os.path.join(ROOT, "assets", "cloudbase-config.js"), "assets/cloudbase-config.js")
    if site_dir:
        staged_cb = os.path.abspath(os.path.join(ROOT, site_dir, "assets", "cloudbase-config.js"))
        _check_cloudbase_jwt(staged_cb, site_dir.rstrip("/") + "/assets/cloudbase-config.js")
    print("security:", checked, "files scanned")


def check_repo_size(pr_base=None):
    if not os.path.isdir(os.path.join(ROOT, ".git")):
        if pr_base:
            err("PR diff size check requested but .git directory not found")
        return
    try:
        out = subprocess.check_output(["git", "-C", ROOT, "ls-files", "-z"], stderr=subprocess.DEVNULL)
    except Exception as e:
        err("failed to inspect git tracked files (%s)" % e)
        return
    total_bytes = 0
    count = 0
    for raw in out.split(b"\0"):
        if not raw:
            continue
        rel = raw.decode("utf-8", errors="replace")
        full = os.path.join(ROOT, rel)
        if os.path.isfile(full) and not os.path.islink(full):
            total_bytes += os.path.getsize(full)
            count += 1
    total_mb = total_bytes / (1024.0 * 1024.0)
    print("repo size: %.1f MB tracked (%d files; GitHub Pages budget 1024 MB)" % (total_mb, count))
    if total_mb >= REPO_HARD_LIMIT_MB:
        err("repo size %.1f MB exceeds %.0f MB safety limit (GitHub Pages limit is 1 GB)" % (total_mb, REPO_HARD_LIMIT_MB))
    elif total_mb >= REPO_WARN_LIMIT_MB:
        warn("repo size %.1f MB is approaching the 1 GB GitHub Pages budget" % total_mb)

    if pr_base:
        try:
            diff_out = subprocess.check_output(
                ["git", "-C", ROOT, "diff", "-z", "--no-renames", "--name-only", "--diff-filter=AM", pr_base, "HEAD"],
                stderr=subprocess.PIPE,
            )
        except Exception as e:
            err("PR diff size check failed against %s (%s)" % (pr_base, e))
            return
        oversized = []
        for raw in diff_out.split(b"\0"):
            if not raw:
                continue
            rel = raw.decode("utf-8", errors="replace")
            try:
                blob_size = int(
                    subprocess.check_output(
                        ["git", "-C", ROOT, "cat-file", "-s", "HEAD:" + rel],
                        stderr=subprocess.PIPE,
                    ).strip()
                )
            except Exception as e:
                err("PR diff size check could not read blob HEAD:%s (%s)" % (rel, e))
                continue
            mb = blob_size / (1024.0 * 1024.0)
            if mb > PR_FILE_LIMIT_MB:
                oversized.append((mb, rel))
        for mb, rel in oversized:
            err(
                "PR file too large: %s (%.1f MB > %.0f MB limit; compress or host via Release/external storage)"
                % (rel, mb, PR_FILE_LIMIT_MB)
            )


def main():
    parser = argparse.ArgumentParser(description="Validate Orbit data, links, security, and repo size.")
    parser.add_argument("--pr-base", default=None, help="Git ref to diff PR added/modified committed blobs against")
    parser.add_argument("--pre-build", action="store_true", help="Run only pre-build security, symlink, and repo/PR size guards")
    parser.add_argument("--site-dir", default=None, help="Also scan staged static site directory (e.g. _site) for symlinks/secrets")
    args = parser.parse_args()

    if not args.pre_build:
        check_arcgis()
        check_maogai()
        check_course_bank("nature_bank.json")
        check_course_bank("probability_bank.json")
        check_appendix()
        check_python()
        check_links()
    check_symlinks(site_dir=args.site_dir)
    check_secrets(site_dir=args.site_dir)
    check_repo_size(args.pr_base)
    for w in WARNS:
        print("WARN", w)
    for e in ERRORS:
        print("ERROR", e)
    if ERRORS:
        print("\nFAILED:", len(ERRORS), "errors")
        sys.exit(1)
    print("\nOK: no hard errors")


if __name__ == "__main__":
    main()
