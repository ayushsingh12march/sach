#!/usr/bin/env python3
"""Stock and fund lists you can change.

  lists.py all                                   every list
  lists.py show big-2010
  lists.py new mine RELIANCE.NS TCS.NS           start a list
  lists.py new mine --from big-2010              or start from a published one
  lists.py add mine INFY.NS | remove mine TCS.NS
  lists.py new myfunds --funds 148703 120716     AMFI codes

Your lists live in ~/.sach/lists, so plugin updates never overwrite them. Published lists are read-only here,
because the results in the README depend on them. They change only through the repo, with the date updated.
"""
import argparse, hashlib, json, os, re, sys
from datetime import date
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "reality-check", "scripts"))
from reality import DataError, fetch  # noqa: E402

BUILTIN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lists")
MINE = os.path.expanduser("~/.sach/lists")


def path(folder, name):
    if not re.match(r"^[a-z0-9][a-z0-9-]{0,40}$", name):
        raise DataError("list names use small letters, numbers and dashes: %r" % name)
    return os.path.join(folder, name + ".json")


def published(name): return os.path.exists(path(BUILTIN, name))


def load(name):
    for folder in (BUILTIN, MINE):
        p = path(folder, name)
        if os.path.exists(p):
            with open(p) as f: d = json.load(f)
            if d.get("kind") not in ("stocks", "funds") or not isinstance(d.get("items"), list) or not d.get("updated"):
                raise DataError("%s needs kind (stocks or funds), updated and items" % p)
            return d
    raise DataError("no list called %s. Try: lists.py all" % name)


def fingerprint(d):
    """Same id = same contents, so two people can tell whether they tested the same list."""
    keep = {k: d.get(k) for k in ("kind", "items", "demergers", "checked_jumps")}
    return hashlib.sha256(json.dumps(keep, sort_keys=True).encode()).hexdigest()[:8]


def save(name, d):
    if published(name):
        raise DataError("%s is a published list. Make your own: lists.py new NAME --from %s" % (name, name))
    d["updated"] = date.today().isoformat()
    os.makedirs(MINE, exist_ok=True)
    tmp = path(MINE, name) + ".tmp"
    with open(tmp, "w") as f: json.dump(d, f, indent=2, ensure_ascii=False); f.write("\n")
    os.replace(tmp, path(MINE, name))


def check(kind, items):
    """Turn typed names into items, and make sure each one really exists before saving."""
    out = []
    for x in items:
        if kind == "funds":
            if not x.isdigit(): raise DataError("fund codes are numbers: %r" % x)
            import rank
            rank.fund(int(x)); out.append(int(x))
        else:
            x = x.upper(); x = x if "." in x or x.startswith("^") else x + ".NS"
            fetch(x); out.append(x)
    return out


def change(command, name, items=(), base=None, funds=False):
    if command == "new":
        if published(name) or os.path.exists(path(MINE, name)): raise DataError("%s already exists" % name)
        d = dict(load(base), about="Based on %s." % base) if base else {"kind": "funds" if funds else "stocks", "about": "My list.", "items": []}
    else:
        d = load(name)
        if published(name): save(name, d)       # raises, with advice
    if command == "remove":
        gone = {str(x).upper() for x in items}; gone |= {x + ".NS" for x in gone}
        left = [x for x in d["items"] if str(x) not in gone]
        if len(left) == len(d["items"]): raise DataError("none of those are in %s" % name)
        d["items"] = left
    else:
        d["items"] = list(dict.fromkeys(d["items"] + check(d["kind"], items)))
    save(name, d)
    return d


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("command", choices=["all", "show", "new", "add", "remove"])
    p.add_argument("name", nargs="?"); p.add_argument("items", nargs="*")
    p.add_argument("--from", dest="base"); p.add_argument("--funds", action="store_true")
    a = p.parse_intermixed_args(argv)
    try:
        if a.command == "all":
            for label, folder in (("published", BUILTIN), ("yours", MINE)):
                for f in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
                    if f.endswith(".json"):
                        d = load(f[:-5]); print("%-18s %-9s %3d %-6s updated %s" % (f[:-5], label, len(d["items"]), d["kind"], d["updated"]))
            return
        if not a.name: p.error("give a list name")
        if a.command in ("add", "remove") and not a.items: p.error("say what to %s" % a.command)
        d = load(a.name) if a.command == "show" else change(a.command, a.name, a.items, a.base, a.funds)
        print("%s: %s\nUpdated %s, id %s, %d items\n  %s" % (a.name, d.get("about", ""), d["updated"], fingerprint(d), len(d["items"]), " ".join(map(str, d["items"]))))
        if d.get("missing"): print("  No price data, so not included: " + ", ".join(d["missing"]))
    except (DataError, OSError, ValueError) as e:
        sys.exit("error: %s" % e)


if __name__ == "__main__":
    main()
