# herdr

[herdr](https://herdr.dev) is the terminal workspace your agents live in. This folder holds a
config, the setup that brings herdr and every agent back after a reboot, the Lead convention for
running many agents across many areas of work, a layout file that describes your spaces, three
small commands, and two skills (`herdr-supervise` for a space's lead, `herdr-spaces` for changing
the layout). It is also the `herdr` plugin of this repo's marketplace.
The guided setup is the `herdr-setup` skill in `setup/` (say "set me up with herdr"); this page is
the reference, and the manual route.

Paths below are from the root of your clone of this repo.

## By hand

1. Install herdr (below), then `herdr integration install claude`.
2. Link the config: `mkdir -p ~/.config/herdr && ln -sf "$PWD/herdr/config/config.toml" ~/.config/herdr/config.toml`.
3. Put the commands on PATH: `mkdir -p ~/.local/bin && ln -sf "$PWD"/herdr/bin/herdr-* ~/.local/bin/`.
4. Set up "Coming back after a reboot" for your platform.
5. Write your layout: `cp herdr/spaces.example.yaml ~/.config/herdr/spaces.yaml`, then edit it:
   one space per area of your work, each with its folder (the file's header explains each key).
6. Open herdr in a terminal (`herdr`). From another terminal, run `herdr-up --dry-run` to see the
   plan, then `herdr-up` to build every space.
7. Start a lead when a space needs work: `herdr-up --space NAME --leads`, or type `claude` in the
   Lead tab's left pane.
8. Install the skills: `claude plugin install herdr@f3-insights` (after
   `claude plugin marketplace add` of this repo; see the repo's `README.md`).

## What herdr is

One `herdr` server owns every terminal and agent; a window (`herdr` in a terminal) shows them.
Closing the window, or detaching with `ctrl+b q`, does not stop the agents. A reboot stops the
server, which is why this repo has a restart setup.

- A **session** is one server. Most people use one, `default`.
- A **space** (the CLI says `workspace`) is one area of work: a client, a project, home.
- A **tab** is one job inside a space. A tab holds one or more **panes**, split right or down.
- An **agent** is a pane where herdr recognises Claude Code, Codex or another tool, with a state:
  `working`, `blocked` (waiting on your answer or approval), `idle`, `done` (finished, not yet
  seen), or `unknown` (a plain shell).

Install: `curl -fsSL https://herdr.dev/install.sh | sh` (Linux, WSL, macOS), `brew install herdr`,
or on Windows `powershell -ExecutionPolicy Bypass -c "irm https://herdr.dev/install.ps1 | iex"`.
herdr's own manual for agents is `herdr --skill`; `herdr <command> --help` is the authority on
syntax; the docs are at https://herdr.dev/tui/docs/.

## The Lead convention

Many agents across many areas get hard to follow. The convention that keeps it readable:

- **One space per area of your work**, named for the area, and one job per tab, named for the job
  ("Month end", "API refactor"), never "1".
- **Each space's first tab is its Lead tab.** On the left, the space's **lead**: one agent that
  oversees the others in that space, starts them, reads what they did and brings you only your
  decisions (the `herdr-supervise` skill in this repo is its method). On the right, 35% wide, the
  **status pane**: a board of that space, refreshed every minute.
- **Start leads on purpose.** A Lead tab waits with a shell until you start the lead. Each Claude
  session holds memory; start a space's lead when that space needs work.

`herdr-status-pane` shows, for the space it runs in: the space's agents, blocked first; the
lines under `## Next` in the folder's `STATUS.md`; the git branch and changed files; and one
"Next for you" line. It only reads. Make it your own: it is one short Python file with no
dependencies, so add what matters to you (your task list, your calendar, a build status).

## The layout file and herdr-up

`~/.config/herdr/spaces.yaml` lists your spaces in order: each with its name, its folder, an
optional lead command (default `claude`) and optional extra tabs, each with a name and a folder.
`herdr/spaces.example.yaml` is a commented example; its header is the reference for the format.

`herdr-up` makes the live session match the file. For each space, in the file's order, it makes
the space when no space has that name (case ignored), gives it a Lead tab with the status pane on
the right, and adds each listed tab the space lacks. `--dry-run` prints the plan; `--space NAME`
limits it to one space; `--leads` also starts each lead, but only in a Lead pane that sits at an
idle shell; `--file PATH` reads another layout. It never closes, renames or moves anything it did
not make in that run, and a second run prints "nothing to do". Spaces appear in the order they are
made, and a tab added to a space that already has tabs lands after them (herdr cannot reorder
tabs). A space you remove from the file stays in herdr until you close it (`ctrl+b D`).

After a restart, run `herdr-up` again: it starts each status pane that came back as a bare shell.
Leads should open a new tab for each job rather than split the Lead tab.

`herdr-lead-tab NAME DIR` does the Lead tab part for one space, without a layout file; `herdr-up`
uses it.

## Coming back after a reboot

Three pieces bring your spaces, tabs and Claude conversations back after a reboot. A job that was
running when the machine went down is cut off; you start it again.

1. **The Claude integration**, so each Claude pane resumes its own conversation:
   `herdr integration install claude`, then `herdr integration status` shows `claude: current`.
   Reinstall it after each herdr upgrade. `herdr/config/config.toml` keeps
   `resume_agents_on_restore = true`.
2. **herdr starts by itself** (Linux and WSL with systemd): `herdr/setup/herdr-server.service` is a
   systemd user service that starts the server, with no window, when your user session starts.
   Copy it and edit the copy (the comments at its top say what), then:
   ```
   sudo loginctl enable-linger "$USER"
   systemctl --user daemon-reload && systemctl --user enable herdr-server.service
   ```
   Linger is required: without it the server, and every agent, stops when you log out. The service
   skips its start when a server already runs, so it never disturbs a live herdr. On WSL without
   systemd, add `[boot]` and `systemd=true` to `/etc/wsl.conf` and run `wsl.exe --shutdown`.
3. **On Windows with WSL, WSL starts at logon**: copy `herdr/setup/keep-wsl-running.vbs` into your
   Startup folder (Win+R, `shell:startup`). It runs when you sign in. After an update restart,
   Windows can sign you back in on its own (Settings, Accounts, Sign-in options: "Use my sign-in
   info to automatically finish setting up after an update"); then WSL starts, systemd starts
   herdr, and every agent resumes. After a power cut or a manual restart, it all starts when you
   sign in.

On macOS, open herdr after a restart; every space, tab and agent comes back from its saved session.

A status pane or any other looping command comes back as a bare shell; `herdr-up` starts each
status pane again. A lost conversation is not gone: in the pane's folder,
`claude --resume` lists every saved session.

### Windows Update restarts

Windows Update can restart your machine overnight, just outside your active hours. With the setup
above your agents come back on their own, but a job that was running is cut off. What helps, in
Settings, Windows Update:

- **Active hours:** set them to cover when your agents run (up to 18 hours).
- **Pause updates** before a night of long-running work, and restart at a time you choose.
- **"Notify me when a restart is required"** (Advanced options), so a restart is never a surprise.

The registry policy `NoAutoRebootWithLoggedOnUsers` is often suggested for this. Microsoft calls it
a legacy policy that "doesn't work exactly as per description", and documents it only together
with `AUOptions` = 4, so do not count on it.

## One rule that prevents a bad morning

Inside a herdr pane, the variable `HERDR_SOCKET_PATH` points every `herdr` command at the session
that pane lives in, and it wins over `HERDR_SESSION` and `--session`. A test meant for a scratch
session can create things in, or stop, your real one, and `herdr server stop` stops every agent in
it. To reach another session from inside a pane:

```
env -u HERDR_SOCKET_PATH -u HERDR_PANE_ID -u HERDR_TAB_ID -u HERDR_WORKSPACE_ID -u HERDR_ENV herdr --session NAME workspace list
```

Check that it answers from that session before you change anything. Never run
`herdr server stop` or `herdr update` from inside a pane. The repo's `AGENTS.md` and the herdr
skills give your agents the same rule.

## More machines

herdr can show another computer's spaces and agents in the same sidebar:
`herdr machine add <ssh-target> --label <name>` (in a plain terminal, because it asks questions),
then any command takes `--machine <name>`. Long, unattended agents fit a desktop or a server;
interactive work fits your laptop. [Tailscale SSH](https://tailscale.com/kb/1193/tailscale-ssh) is
an easy way to reach a home machine. On a Windows desktop, SSH lands in Windows, not in WSL where
herdr runs: run Tailscale inside WSL too (`sudo tailscale up --ssh --hostname <name>-wsl`) and add
that name.

## Daily keys and commands

The prefix key is `ctrl+b`. A capital letter means shift (`ctrl+b N` is ctrl+b, then shift+n).
The mouse also works for everything: click a space, a tab or a pane, drag a border.

| To | Key | CLI |
|---|---|---|
| Detach (agents keep running) | `ctrl+b q` | `herdr` to come back |
| New space, rename, close | `ctrl+b N`, `ctrl+b W`, `ctrl+b D` | `herdr workspace create --cwd DIR --label NAME` |
| New tab, rename, close | `ctrl+b c`, `ctrl+b T`, `ctrl+b X` | `herdr tab create --workspace ID --cwd DIR --label NAME` |
| Next or previous tab, tab N | `ctrl+b n`, `ctrl+b p`, `ctrl+b 1..9` | `herdr tab focus ID` |
| Split right, split down | `ctrl+b v`, `ctrl+b -` | `herdr pane split ID --direction right --ratio 0.65` |
| Move between panes | `ctrl+b h j k l` | `herdr pane focus --direction left` |
| Zoom a pane | `ctrl+b z` | `herdr pane zoom ID --toggle` |
| Jump to a space | `ctrl+b w` | `herdr workspace focus ID` |
| See everything | | `herdr workspace list`, `tab list`, `pane list`, `agent list` |
| Read a pane | | `herdr pane read ID --source recent-unwrapped --lines 60` |
| Give an agent a prompt and wait | | `herdr agent prompt NAME "text" --wait --timeout 600000` |
| Help and all settings | `ctrl+b ?`, `ctrl+b s` | `herdr --default-config` |

## Good practice

1. **Detach, do not close.** `ctrl+b q` keeps the agents. Closing a pane or tab ends its process.
2. **Close what is done.** Each Claude session holds memory (about 0.3 GB); a finished tab closed
   is memory back. On a laptop, memory is what runs out first.
3. **Start leads on purpose**, one space at a time, not all at once.
4. **Name for the job.** A space per area, a tab per job, never "1" or a duplicate.
5. **Upgrade outside herdr.** `herdr update` refuses to run inside a pane: detach, update, then
   `herdr integration install claude` again.

## Files (paths from the repo root)

| File | What it is |
|---|---|
| `setup/skills/herdr-setup/` | The skill that sets everything up. Say "set me up with herdr". |
| `herdr/skills/herdr-supervise/` | The method for a space's lead. |
| `herdr/skills/herdr-spaces/` | How to change the layout file and bring the session in line. |
| `herdr/spaces.example.yaml` | A commented example layout, and the reference for its format. |
| `herdr/bin/herdr-up` | Builds every space in the layout file (link it into `~/.local/bin`). |
| `herdr/bin/herdr-lead-tab` | Builds one space's Lead tab with its status pane; `herdr-up` uses it. |
| `herdr/bin/herdr-status-pane` | The status pane. |
| `herdr/config/config.toml` | A starting herdr config, linked to `~/.config/herdr/config.toml`. |
| `herdr/setup/herdr-server.service` | Starts herdr when your Linux or WSL session starts. |
| `herdr/setup/keep-wsl-running.vbs` | Starts WSL at Windows logon. |
| `herdr/tests/` | Tests for `herdr-up`, against a fake herdr: `python3 -m unittest discover -s herdr/tests`. |
| `AGENTS.md` (repo root) | Rules for an AI agent working with your herdr. |
