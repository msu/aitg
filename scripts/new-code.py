#!/usr/bin/env python3
"""Make a share code for the AITG password gate (gate.js), or set the password.

  scripts/new-code.py "Jane Doe, provost office"   new share code; prints the link
  scripts/new-code.py --list                       list the share codes (who, hash)
  scripts/new-code.py --revoke <hash-prefix>       remove a share code
  scripts/new-code.py --password                   set the password (asks for it; env AITG_PASSWORD also works)

Only the SHA-256 of a code or the password goes in gate.js. Commit and push gate.js after a change.
"""
import getpass, hashlib, os, re, secrets, sys

SITE = "https://aitg.cs.montana.edu/"
GATE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "gate.js")
END = "    // codes:end"


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def read():
    with open(GATE, encoding="utf-8") as f:
        return f.read()


def write(s):
    with open(GATE, "w", encoding="utf-8") as f:
        f.write(s)


def codes(s):
    return re.findall(r'^    "([0-9a-f]{64})": "(.*)",$', s, re.M)


def main(argv):
    s = read()
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    if argv[0] == "--list":
        for h, who in codes(s):
            print(h[:10], who)
        return 0
    if argv[0] == "--revoke":
        hits = [h for h, _ in codes(s) if h.startswith(argv[1])]
        if len(hits) != 1:
            print("error: the prefix matches %d codes. Give a longer prefix." % len(hits), file=sys.stderr)
            return 1
        write(re.sub(r'^    "%s": ".*",\n' % hits[0], "", s, flags=re.M))
        print("revoked", hits[0][:10])
        return 0
    if argv[0] == "--password":
        pw = os.environ.get("AITG_PASSWORD") or getpass.getpass("New password: ")
        if not pw:
            print("error: the password is empty.", file=sys.stderr)
            return 1
        write(re.sub(r'var PW_HASH = "[^"]*";', 'var PW_HASH = "%s";' % sha(pw), s, count=1))
        print("password set")
        return 0
    who = " ".join(argv).replace('"', "'").replace("\\", "/")
    code = secrets.token_urlsafe(9)
    if END not in s:
        print("error: gate.js has no codes:end line.", file=sys.stderr)
        return 1
    write(s.replace(END, '    "%s": "%s",\n%s' % (sha(code), who, END), 1))
    print(SITE + "?k=" + code)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
