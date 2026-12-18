"""Tests for herdr-up, herdr-lead-tab and herdr-status-pane. Run from the repo root:
python3 -m unittest discover -s herdr/tests -v

Every herdr call goes to tests/fake_herdr.py through a `herdr` wrapper put first on PATH; a test
stops before it runs anything if `herdr` would resolve to anything else."""
from __future__ import annotations

import importlib.machinery
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
from pathlib import Path

TESTS = Path(__file__).resolve().parent
HERDR_DIR = TESTS.parent
HERDR_UP = HERDR_DIR / "bin" / "herdr-up"
LEAD_TAB = HERDR_DIR / "bin" / "herdr-lead-tab"
STATUS_PANE = HERDR_DIR / "bin" / "herdr-status-pane"
EXAMPLE = HERDR_DIR / "spaces.example.yaml"
# Variables that point a real herdr at a live session; the runs below never carry them.
HERDR_VARS = ("HERDR_SOCKET_PATH", "HERDR_SESSION", "HERDR_PANE_ID", "HERDR_TAB_ID",
              "HERDR_WORKSPACE_ID", "HERDR_ENV")


def load_module(name: str, path: Path):
    loader = importlib.machinery.SourceFileLoader(name, str(path))
    spec = importlib.util.spec_from_loader(name, loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


herdr_up = load_module("herdr_up", HERDR_UP)
status_pane = load_module("herdr_status_pane", STATUS_PANE)


class LayoutParsing(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)

    def write(self, text: str) -> Path:
        path = self.tmp / "spaces.yaml"
        path.write_text(text)
        return path

    def test_example_file_parses(self):
        spaces = herdr_up.load_layout(EXAMPLE)
        home = Path(os.path.expanduser("~")).resolve()
        self.assertEqual([s["name"] for s in spaces], ["Clients", "Product", "Home"])
        clients, product, _ = spaces
        self.assertEqual(clients["folder"], str(home / "work" / "clients"))
        self.assertEqual(clients["lead"], "claude")
        self.assertEqual(clients["tabs"], [{"name": "Month end", "folder": str(home / "work" / "clients" / "close")}])
        self.assertEqual(product["lead"], "claude --continue")
        self.assertEqual(product["tabs"][0], {"name": "Docs", "folder": str(home / "code" / "product")})
        self.assertEqual(product["tabs"][1]["folder"], str(home / "code" / "website"))

    def test_quotes_comments_and_flush_list(self):
        path = self.write('spaces:\n- name: "C# work"   # quoted\n  folder: \'/tmp/a b\'\n  tabs:\n  - name: One\n')
        spaces = herdr_up.load_layout(path)
        self.assertEqual(spaces[0]["name"], "C# work")
        self.assertEqual(spaces[0]["folder"], str(Path("/tmp/a b").resolve()))
        self.assertEqual(spaces[0]["tabs"][0]["name"], "One")

    def test_bad_files_are_refused_with_a_reason(self):
        cases = {
            "": "empty",
            "areas:\n  - name: A\n    folder: /tmp\n": "one top-level key",
            "spaces:\n": "at least one space",
            "spaces:\n  - name: A\n": "'folder' is missing",
            "spaces:\n  - folder: /tmp\n": "'name' is missing",
            "spaces:\n  - name: A\n    folder: /tmp\n    colour: red\n": "unknown key 'colour'",
            "spaces:\n  - name: A\n    folder: /tmp\n  - name: a\n    folder: /tmp\n": "appears twice",
            "spaces:\n  - name: A\n    folder: /tmp\n    tabs:\n      - name: Lead\n": "named Lead",
            "spaces:\n  - name: A\n    folder: /tmp\n    tabs: [x, y]\n": "plain values only",
            "spaces:\n  - name: A\n      folder: /tmp\n": "unexpected indent",
            "spaces:\n\t- name: A\n": "spaces, not tabs",
            "spaces:\n  - name: A\n    folder: /tmp\n    tabs:\n      - folder: /tmp\n": "tab 1: 'name' is missing",
            "spaces:\n  - name: A\n    folder: /tmp\n    lead:\n": "'lead' must be a command",
        }
        for text, reason in cases.items():
            with self.subTest(text=text):
                with self.assertRaises(herdr_up.LayoutError) as caught:
                    herdr_up.load_layout(self.write(text))
                self.assertIn(reason, str(caught.exception))

    def test_a_quote_inside_a_plain_value_is_plain_text(self):
        path = self.write("spaces:\n  - name: Bob's work   # mine\n    folder: /tmp\n"
                          "    tabs:\n      - name: It's \"done\" # a comment\n")
        spaces = herdr_up.load_layout(path)
        self.assertEqual(spaces[0]["name"], "Bob's work")
        self.assertEqual(spaces[0]["tabs"][0]["name"], 'It\'s "done"')

    def test_quoted_values(self):
        path = self.write("spaces:\n  - name: 'Bob''s # work'  # mine\n    folder: '/tmp/a\\b'\n")
        spaces = herdr_up.load_layout(path)
        self.assertEqual(spaces[0]["name"], "Bob's # work")
        self.assertEqual(spaces[0]["folder"], str(Path("/tmp/a\\b").resolve()))

    def test_bad_quotes_and_names_are_refused(self):
        cases = {
            'spaces:\n  - name: "a\\b"\n    folder: /tmp\n': "backslash inside double quotes",
            'spaces:\n  - name: "a" b\n    folder: /tmp\n': "must end with it",
            "spaces:\n  - name: 'Bob's work'\n    folder: /tmp\n": "must end with it",
            'spaces:\n  - name: "open\n    folder: /tmp\n': "must end with it",
            "spaces:\n  - name: -x\n    folder: /tmp\n": "cannot start with '-'",
            "spaces:\n  - name: A\n    folder: /tmp\n    tabs:\n      - name: --help\n": "cannot start with '-'",
        }
        for text, reason in cases.items():
            with self.subTest(text=text):
                with self.assertRaises(herdr_up.LayoutError) as caught:
                    herdr_up.load_layout(self.write(text))
                self.assertIn(reason, str(caught.exception))

    def test_missing_file(self):
        with self.assertRaises(herdr_up.LayoutError):
            herdr_up.load_layout(self.tmp / "nope.yaml")


class AgainstFakeHerdr(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        bindir = self.tmp / "bin"
        bindir.mkdir()
        wrapper = bindir / "herdr"
        wrapper.write_text(f'#!/bin/sh\nexec "{sys.executable}" "{TESTS / "fake_herdr.py"}" "$@"\n')
        wrapper.chmod(0o755)
        self.state, self.log = self.tmp / "state.json", self.tmp / "calls.log"
        self.set_state({"next": 0, "workspaces": [], "tabs": [], "panes": []})
        self.env = {k: v for k, v in os.environ.items() if k not in HERDR_VARS}
        self.env.update(PATH=f"{bindir}{os.pathsep}{os.environ.get('PATH', '')}",
                        FAKE_HERDR_STATE=str(self.state), FAKE_HERDR_LOG=str(self.log))
        found = shutil.which("herdr", path=self.env["PATH"])
        if found != str(wrapper):  # never let a test reach a real herdr
            self.fail(f"herdr resolves to {found}, not the fake")
        self.folders = {}
        for name in ("clients", "close", "product", "home"):
            self.folders[name] = self.tmp / name
            self.folders[name].mkdir()
        self.layout = self.tmp / "spaces.yaml"
        self.layout.write_text(
            "spaces:\n"
            f"  - name: Clients\n    folder: {self.folders['clients']}\n"
            f"    tabs:\n      - name: Month end\n        folder: {self.folders['close']}\n"
            f"  - name: Product\n    folder: {self.folders['product']}\n    lead: claude --continue\n"
            f"  - name: Home\n    folder: {self.folders['home']}\n")

    def set_state(self, state: dict) -> None:
        self.state.write_text(json.dumps(state))

    def get_state(self) -> dict:
        return json.loads(self.state.read_text())

    def run_up(self, *args: str) -> subprocess.CompletedProcess:
        self.log.write_text("")
        return subprocess.run([sys.executable, str(HERDR_UP), "--file", str(self.layout), *args],
                              capture_output=True, text=True, env=self.env, timeout=60)

    def calls(self) -> list[list[str]]:
        return [json.loads(line) for line in self.log.read_text().splitlines() if line]

    def writes(self) -> list[list[str]]:
        reads = {("workspace", "list"), ("tab", "list"), ("pane", "list"), ("pane", "layout"),
                 ("pane", "process-info")}
        return [c for c in self.calls() if tuple(c[:2]) not in reads]

    def tab_labels(self, space: str) -> list[str]:
        state = self.get_state()
        wid = next(w["workspace_id"] for w in state["workspaces"] if w["label"] == space)
        return [t["label"] for t in state["tabs"] if t["workspace_id"] == wid]

    def test_dry_run_prints_the_plan_and_changes_nothing(self):
        done = self.run_up("--dry-run")
        self.assertEqual(done.returncode, 0, done.stderr)
        lines = done.stdout.splitlines()
        self.assertEqual(len(lines), 3)
        self.assertTrue(lines[0].startswith("Clients: made space Clients"))
        self.assertIn("made tab Month end", lines[0])
        self.assertTrue(all(line.endswith("(dry run)") for line in lines))
        self.assertEqual(self.writes(), [])
        self.assertEqual(self.get_state()["workspaces"], [])

    def test_builds_every_space_then_has_nothing_to_do(self):
        first = self.run_up()
        self.assertEqual(first.returncode, 0, first.stderr)
        state = self.get_state()
        self.assertEqual([w["label"] for w in state["workspaces"]], ["Clients", "Product", "Home"])
        self.assertEqual(self.tab_labels("Clients"), ["Lead", "Month end"])
        self.assertEqual(self.tab_labels("Home"), ["Lead"])
        runs = [c for c in self.calls() if c[:2] == ["pane", "run"]]
        self.assertEqual(len(runs), 3)  # one status pane per space, and no lead without --leads
        self.assertTrue(all(c[3].endswith("herdr-status-pane'") or c[3].endswith("herdr-status-pane")
                            for c in runs))
        self.assertIn("lead ready: herdr-up --space Clients --leads", first.stdout)
        second = self.run_up()
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertEqual(second.stdout.splitlines(),
                         ["Clients: nothing to do", "Product: nothing to do", "Home: nothing to do"])
        self.assertEqual(self.writes(), [])

    def test_space_option_limits_the_run(self):
        done = self.run_up("--space", "product")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual([w["label"] for w in self.get_state()["workspaces"]], ["Product"])
        self.assertEqual(len(done.stdout.splitlines()), 1)
        unknown = self.run_up("--space", "Nowhere")
        self.assertEqual(unknown.returncode, 2)
        self.assertIn("no space named", unknown.stderr)

    def test_existing_space_keeps_what_the_person_made(self):
        self.set_state({"next": 100,
                        "workspaces": [{"workspace_id": "w1", "label": "clients"}],
                        "tabs": [{"tab_id": "t1", "workspace_id": "w1", "label": "Notes"}],
                        "panes": [{"pane_id": "p1", "workspace_id": "w1", "tab_id": "t1",
                                   "cwd": str(self.folders["clients"]), "x": 0, "running": "vim"}]})
        done = self.run_up("--space", "Clients")
        self.assertEqual(done.returncode, 0, done.stderr)
        state = self.get_state()
        self.assertEqual([w["label"] for w in state["workspaces"]], ["clients"])  # not renamed
        self.assertEqual(self.tab_labels("clients"), ["Notes", "Lead", "Month end"])
        self.assertFalse([c for c in self.calls() if c[:2] in (["tab", "rename"], ["workspace", "rename"])])
        self.assertFalse([c for c in self.calls() if c[:2] == ["pane", "run"] and c[2] == "p1"])
        self.assertFalse([c for c in self.calls() if c[0] in ("close",) or c[1:2] == ["close"]])

    def test_leads_start_once_in_an_idle_left_pane(self):
        self.run_up()
        done = self.run_up("--leads", "--space", "Product")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stdout.strip(), "Product: started the lead (claude --continue)")
        runs = [c for c in self.calls() if c[:2] == ["pane", "run"]]
        self.assertEqual(len(runs), 1)
        self.assertEqual(runs[0][3], "claude --continue")
        again = self.run_up("--leads", "--space", "Product")
        self.assertEqual(again.stdout.strip(), "Product: nothing to do")
        self.assertEqual(self.writes(), [])

    def test_missing_folder_skips_that_space_only(self):
        shutil.rmtree(self.folders["product"])
        done = self.run_up()
        self.assertEqual(done.returncode, 1)
        self.assertIn("Product: skipped", done.stderr)
        self.assertEqual([w["label"] for w in self.get_state()["workspaces"]], ["Clients", "Home"])

    def test_a_herdr_failure_is_reported_and_the_run_goes_on(self):
        self.env["FAKE_HERDR_FAIL"] = "tab create"
        done = self.run_up()
        self.assertEqual(done.returncode, 1)
        self.assertIn("Clients: failed: herdr tab create failed: refused by the test", done.stderr)
        self.assertIn("Home: made space Home", done.stdout)

    def run_tool(self, tool: Path, *args: str) -> subprocess.CompletedProcess:
        self.log.write_text("")
        return subprocess.run([sys.executable, str(tool), *args],
                              capture_output=True, text=True, env=self.env, timeout=60)

    def test_lead_tab_split_top_and_bottom_never_types_into_the_lead(self):
        folder = str(self.folders["clients"])
        self.set_state({"next": 100,
                        "workspaces": [{"workspace_id": "w1", "label": "Clients"}],
                        "tabs": [{"tab_id": "t1", "workspace_id": "w1", "label": "Lead"}],
                        "panes": [{"pane_id": "p2", "workspace_id": "w1", "tab_id": "t1", "cwd": folder,
                                   "x": 0, "y": 50, "running": None},
                                  {"pane_id": "p1", "workspace_id": "w1", "tab_id": "t1", "cwd": folder,
                                   "x": 0, "y": 0, "running": None}]})
        done = self.run_tool(LEAD_TAB, "Clients", folder)
        self.assertEqual(done.returncode, 0, done.stderr)
        splits = [c for c in self.calls() if c[:2] == ["pane", "split"]]
        self.assertEqual([c[2] for c in splits], ["p1"])  # the top pane, not the bottom one
        runs = [c for c in self.calls() if c[:2] == ["pane", "run"]]
        self.assertEqual(len(runs), 1)
        self.assertNotIn(runs[0][2], ("p1", "p2"))
        again = self.run_tool(LEAD_TAB, "Clients", folder)
        self.assertEqual(again.stdout.strip(), "Clients: nothing to do")

    def test_lead_tab_is_found_whatever_its_case(self):
        folder = str(self.folders["clients"])
        self.set_state({"next": 100,
                        "workspaces": [{"workspace_id": "w1", "label": "Clients"}],
                        "tabs": [{"tab_id": "t1", "workspace_id": "w1", "label": "lead"}],
                        "panes": [{"pane_id": "p1", "workspace_id": "w1", "tab_id": "t1", "cwd": folder,
                                   "x": 0, "y": 0, "running": None},
                                  {"pane_id": "p2", "workspace_id": "w1", "tab_id": "t1", "cwd": folder,
                                   "x": 100, "y": 0, "running": "herdr-status-pane"}]})
        done = self.run_up("--space", "Clients", "--leads")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(self.tab_labels("Clients"), ["lead", "Month end"])
        runs = [c for c in self.calls() if c[:2] == ["pane", "run"]]
        self.assertEqual(runs, [["pane", "run", "p1", "claude"]])

    def test_lead_tab_with_no_pane_fails_with_a_reason(self):
        self.set_state({"next": 100,
                        "workspaces": [{"workspace_id": "w1", "label": "Clients"}],
                        "tabs": [{"tab_id": "t1", "workspace_id": "w1", "label": "Lead"}],
                        "panes": []})
        done = self.run_tool(LEAD_TAB, "Clients", str(self.folders["clients"]))
        self.assertEqual(done.returncode, 1)
        self.assertIn("has no pane", done.stderr)

    def test_lead_tab_refuses_a_name_that_starts_with_a_dash(self):
        done = self.run_tool(LEAD_TAB, "-x", str(self.folders["clients"]))
        self.assertEqual(done.returncode, 2)
        self.assertIn("cannot start with '-'", done.stderr)
        self.assertEqual(self.calls(), [])

    def test_status_pane_prints_no_control_characters(self):
        folder = self.folders["clients"]
        (folder / "STATUS.md").write_text("# Next\n- fix \x1b[31mred\x1b[0m\x07 thing\n")
        self.set_state({"next": 100,
                        "workspaces": [{"workspace_id": "w1", "label": "Clients"}],
                        "tabs": [{"tab_id": "t1", "workspace_id": "w1", "label": "Lead"}],
                        "panes": [{"pane_id": "p1", "workspace_id": "w1", "tab_id": "t1", "cwd": str(folder),
                                   "x": 0, "y": 0, "running": None}],
                        "agents": [{"workspace_id": "w1", "tab_id": "t1", "agent_status": "working",
                                    "terminal_title_stripped": "\x1b]0;evil\x07title\x1b[2J"}]})
        done = self.run_tool(STATUS_PANE, "--once", "--space", "w1")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("Lead: title", done.stdout)
        self.assertIn("fix red thing", done.stdout)
        self.assertFalse([ch for ch in done.stdout if ch != "\n" and (ord(ch) < 32 or 127 <= ord(ch) < 160)])


class StatusPaneGit(unittest.TestCase):
    def test_a_git_that_hangs_times_out(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        git = tmp / "git"
        git.write_text("#!/bin/sh\nsleep 5\n")
        git.chmod(0o755)
        with mock.patch.dict(os.environ, {"PATH": f"{tmp}{os.pathsep}{os.environ.get('PATH', '')}"}), \
                mock.patch.object(status_pane, "GIT_TIMEOUT", 0.5):
            self.assertEqual(status_pane.git_line(tmp), "git did not answer within 0.5 seconds")


if __name__ == "__main__":
    unittest.main()
