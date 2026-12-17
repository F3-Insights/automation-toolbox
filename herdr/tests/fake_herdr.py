#!/usr/bin/env python3
"""A stand-in for the herdr CLI, for tests only. It keeps a session in a JSON file
($FAKE_HERDR_STATE), answers the commands herdr-up, herdr-lead-tab and herdr-status-pane use the
way herdr does (JSON with a "result" key on stdout), and appends each call to $FAKE_HERDR_LOG, one
JSON list a line.
It never talks to a real herdr server."""
from __future__ import annotations

import json
import os
import sys

STATE = os.environ["FAKE_HERDR_STATE"]
LOG = os.environ["FAKE_HERDR_LOG"]


def load() -> dict:
    with open(STATE) as fh:
        return json.load(fh)


def save(state: dict) -> None:
    with open(STATE, "w") as fh:
        json.dump(state, fh)


def ok(result: dict) -> int:
    print(json.dumps({"result": result}))
    return 0


def fail(message: str) -> int:
    print(json.dumps({"error": {"message": message}}), file=sys.stderr)
    return 1


def opt(args: list[str], name: str) -> str | None:
    return args[args.index(name) + 1] if name in args else None


def new_pane(state: dict, wid: str, tid: str, cwd: str, x: int, y: int = 0) -> dict:
    state["next"] += 1
    pane = {"pane_id": f"p{state['next']}", "workspace_id": wid, "tab_id": tid, "cwd": cwd,
            "x": x, "y": y, "running": None}
    state["panes"].append(pane)
    return pane


def new_tab(state: dict, wid: str, label: str, cwd: str) -> tuple[dict, dict]:
    state["next"] += 1
    tab = {"tab_id": f"t{state['next']}", "workspace_id": wid, "label": label}
    state["tabs"].append(tab)
    return tab, new_pane(state, wid, tab["tab_id"], cwd, 0)


def main(args: list[str]) -> int:
    with open(LOG, "a") as fh:
        fh.write(json.dumps(args) + "\n")
    state = load()
    if os.environ.get("FAKE_HERDR_FAIL") and args[:2] == os.environ["FAKE_HERDR_FAIL"].split():
        return fail("refused by the test")
    cmd = args[:2]
    if cmd == ["workspace", "list"]:
        return ok({"workspaces": state["workspaces"]})
    if cmd == ["workspace", "create"]:
        state["next"] += 1
        space = {"workspace_id": f"w{state['next']}", "label": opt(args, "--label")}
        state["workspaces"].append(space)
        tab, pane = new_tab(state, space["workspace_id"], "1", opt(args, "--cwd"))
        save(state)
        return ok({"workspace": space, "tab": tab, "root_pane": {"pane_id": pane["pane_id"]}})
    if cmd == ["tab", "list"]:
        wid = opt(args, "--workspace")
        return ok({"tabs": [t for t in state["tabs"] if t["workspace_id"] == wid]})
    if cmd == ["tab", "create"]:
        tab, pane = new_tab(state, opt(args, "--workspace"), opt(args, "--label"), opt(args, "--cwd"))
        save(state)
        return ok({"tab": tab, "root_pane": {"pane_id": pane["pane_id"]}})
    if cmd == ["tab", "rename"]:
        for tab in state["tabs"]:
            if tab["tab_id"] == args[2]:
                tab["label"] = args[3]
        save(state)
        return ok({})
    if cmd == ["pane", "list"]:
        wid = opt(args, "--workspace")
        return ok({"panes": [{k: p[k] for k in ("pane_id", "workspace_id", "tab_id", "cwd")}
                             for p in state["panes"] if p["workspace_id"] == wid]})
    if cmd == ["pane", "layout"]:
        pane = next(p for p in state["panes"] if p["pane_id"] == opt(args, "--pane"))
        same = [p for p in state["panes"] if p["tab_id"] == pane["tab_id"]]
        return ok({"layout": {"panes": [{"pane_id": p["pane_id"], "rect": {"x": p["x"], "y": p.get("y", 0)}}
                                        for p in same]}})
    if cmd == ["pane", "split"]:
        pane = next(p for p in state["panes"] if p["pane_id"] == args[2])
        made = new_pane(state, pane["workspace_id"], pane["tab_id"], opt(args, "--cwd"), 100, pane.get("y", 0))
        save(state)
        return ok({"pane": {"pane_id": made["pane_id"]}})
    if cmd == ["pane", "process-info"]:
        pane = next(p for p in state["panes"] if p["pane_id"] == opt(args, "--pane"))
        procs = [{"pid": 10}] + ([{"pid": 11, "name": pane["running"]}] if pane["running"] else [])
        return ok({"process_info": {"shell_pid": 10, "foreground_processes": procs}})
    if cmd == ["agent", "list"]:
        return ok({"agents": state.get("agents", [])})
    if cmd == ["pane", "run"]:
        for pane in state["panes"]:
            if pane["pane_id"] == args[2]:
                pane["running"] = args[3]
        save(state)
        return 0  # herdr pane run prints nothing when it works
    return fail(f"the fake does not know: {' '.join(args)}")


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
