#!/usr/bin/env python3
"""Deterministic parts of the kit: tasks.md parsing, Jira mapping, work dates, spec.md header."""
import json, re, shutil, subprocess, sys, pathlib

PHASE = re.compile(r"^##\s+Phase\s+(\d+)\s*:\s*(.+?)\s*$")
TASK = re.compile(r"^\s*-\s+\[( |x|X)\]\s+(T\d+)\s+(.*\S)\s*$")

def parse(feature):
    phases, seen = [], set()
    for line in (feature / "tasks.md").read_text(encoding="utf-8").splitlines():
        if m := PHASE.match(line):
            phases.append({"id": f"P{m[1]}", "title": m[2], "tasks": []})
        elif line.startswith("## "):
            phases.append(None)  # section that is not a phase
        elif m := TASK.match(line):
            if not phases or phases[-1] is None:
                sys.exit(f"Task {m[2]} is outside a phase")
            if m[2] in seen:
                sys.exit(f"Duplicate ID: {m[2]}")
            seen.add(m[2])
            phases[-1]["tasks"].append({"id": m[2], "title": m[3], "done": m[1] != " "})
    phases = [p for p in phases if p and p["tasks"]]
    if not phases:
        sys.exit("No tasks found in tasks.md")
    return phases

def mapping(feature):
    f = feature / "jira-mapping.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}

def plan(feature):
    known, key = mapping(feature), feature.name
    m = re.match(r"([A-Z][A-Z0-9]+-\d+)", key)
    if not m:
        sys.exit(f"Folder {key} does not start with the Epic key")
    epic = m[1]
    def item(i):
        return {**i, "label": f"sk-{epic}-{i['id']}", "jira": known.get(i["id"])}
    return {"epic": epic, "phases": [
        {**item({"id": p["id"], "title": p["title"]}), "tasks": [item(t) for t in p["tasks"]]}
        for p in parse(feature)]}

def git(feature, *args):
    r = subprocess.run(["git", "-C", str(feature), *args], capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        sys.exit(r.stderr.strip())
    return r.stdout

def dates(feature):
    """Start and end of the actual work, from the commits that carry each Jira key."""
    if git(feature, "rev-parse", "--is-shallow-repository").strip() == "true":
        sys.exit("Shallow clone: run `git fetch --unshallow` first, or start dates would be wrong")
    fields = git(feature, "log", "--all", "-z", "--format=%as%x00%B").split("\0")
    commits = list(zip(fields[::2], fields[1::2]))
    data = plan(feature)
    phases = []
    for p in data["phases"]:
        tasks = []
        for t in p["tasks"]:
            days = []
            if t["jira"]:
                key = re.compile(rf"(?<![A-Za-z0-9]){re.escape(t['jira'])}(?![A-Za-z0-9])")
                days = [day for day, message in commits if key.search(message)]
            tasks.append({"id": t["id"], "jira": t["jira"], "start": min(days, default=None),
                          "end": max(days) if days and t["done"] else None})
        starts = [t["start"] for t in tasks if t["start"]]
        ends = [t["end"] for t in tasks]
        phases.append({"id": p["id"], "jira": p["jira"], "start": min(starts, default=None),
                       "end": max(ends) if all(ends) else None, "tasks": tasks})
    started = [p["start"] for p in phases if p["start"]]
    return {"epic": {"jira": data["epic"], "start": min(started, default=None)}, "phases": phases}

def header(feature):
    text = (feature / "spec.md").read_text(encoding="utf-8")
    page = re.search(r"^\*\*Confluence page\*\*:\s*(\d+)", text, re.M)
    ver = re.search(r"^\*\*Confluence version\*\*:\s*(\d+)", text, re.M)
    if not (page and ver):
        sys.exit("spec.md has no Confluence page or version: regenerate it with /project-spec")
    return {"page_id": page[1], "version": int(ver[1]),
            "open_points": text.count("[NEEDS CLARIFICATION")}

def state_file(root):
    return root / ".project-kit" / "migration.json"

def state(root):
    f = state_file(root)
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}

def note(old, key, value):
    """Remember what was already migrated for an old Spec Kit feature folder."""
    root = old.parent.parent
    s = state(root)
    s.setdefault(old.name, {})[key] = value
    state_file(root).write_text(json.dumps(s, indent=2) + "\n", encoding="utf-8")
    return s[old.name]

def scan(root):
    """Inventory of the Spec Kit features still to migrate."""
    done, features = state(root), []
    for d in sorted((root / "specs").glob("*")):
        if not d.is_dir() or re.match(r"[A-Z][A-Z0-9]+-\d+", d.name):
            continue
        item = {"folder": f"specs/{d.name}", "files": sorted(p.name for p in d.iterdir()),
                "tasks": 0, "done": 0, "error": None, "migration": done.get(d.name, {})}
        if (d / "tasks.md").exists():
            try:
                tasks = [t for p in parse(d) for t in p["tasks"]]
                item.update(tasks=len(tasks), done=sum(t["done"] for t in tasks))
            except SystemExit as e:
                item["error"] = str(e)
        features.append(item)
    return {"constitution": (root / ".specify/memory/constitution.md").exists(), "features": features}

def copy(old, new):
    """Copy design documents into the new feature folder, never overwriting."""
    new = pathlib.Path(new).resolve()
    if not re.match(r"[A-Z][A-Z0-9]+-\d+", new.name):
        sys.exit(f"Folder {new.name} does not start with the Epic key")
    if not old.is_dir():
        sys.exit(f"Folder not found: {old}")
    copied, skipped = [], []
    for src in sorted(p for p in old.rglob("*") if p.is_file() and p.name != "jira-mapping.json"):
        rel = src.relative_to(old)
        if rel.as_posix() == "spec.md":
            rel = pathlib.Path("spec.speckit.md")
        dst = new / rel
        if dst.exists():
            skipped.append(rel.as_posix())
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        copied.append(rel.as_posix())
    note(old, "folder", f"specs/{new.name}")
    return {"copied": copied, "skipped": skipped}

def record(feature, item_id, key):
    m = mapping(feature)
    if m.get(item_id, key) != key:
        sys.exit(f"{item_id} is already mapped to {m[item_id]}")
    m[item_id] = key
    (feature / "jira-mapping.json").write_text(json.dumps(m, indent=2) + "\n", encoding="utf-8")
    return m

if __name__ == "__main__":
    cmd, feature, *rest = sys.argv[1:]
    fn = {"plan": plan, "header": header, "record": record, "dates": dates,
          "scan": scan, "note": note, "copy": copy}[cmd]
    print(json.dumps(fn(pathlib.Path(feature).resolve(), *rest), indent=2, ensure_ascii=False))
