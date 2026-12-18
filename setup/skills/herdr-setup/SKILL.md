---
name: herdr-setup
description: Sets a person up with herdr, the terminal workspace for AI coding agents, from nothing to a working layout. Installs herdr and its Claude Code integration, links this repo's config and commands, makes herdr come back on its own after a reboot, interviews the person about their areas of work and writes them as a layout file, builds one space per area with a Lead tab and a status pane through herdr-up, and checks each step. Use for "set me up with herdr", "install herdr", "help me organise my agents". Not for later layout changes (herdr-spaces) or overseeing agents (herdr-supervise).
---

# Set someone up with herdr

You are helping a person get started with herdr (https://herdr.dev, Apache 2.0): one server that
owns every terminal and agent, and a window that shows them. Closing the window does not stop the
agents. This repo's `herdr/` folder holds a starting config, the restart setup, three commands
(`herdr-up`, `herdr-lead-tab`, `herdr-status-pane` in `herdr/bin/`), an example layout and the
skills for leads. Read `herdr/README.md` first; it explains each idea this skill sets up.

Work from a clone of this repo (the folder that holds `herdr/bin/herdr-up`); the config and the
commands are linked from it, so they stay current with `git pull`. If there is none, ask to clone
it: `git clone https://github.com/F3-Insights/automation-toolbox.git ~/automation-toolbox`.
Below, `$REPO` is that clone's absolute path.

Work one step at a time. Say what the step does and why in one or two plain sentences, run it,
check it, then move on. Ask before anything that downloads and runs an installer, needs `sudo` or
an administrator, or stops anything. The person types every password and completes every sign-in
themselves: never ask for a password and never read a token or key file.

## Read first

- `$REPO/herdr/README.md` and the header of `$REPO/herdr/spaces.example.yaml`.
- Once herdr is installed: `herdr --skill`, herdr's own manual for agents, and
  `herdr <command> --help` for syntax.

## Where you run, and why that is allowed

You run in a plain terminal, outside herdr, on purpose: the person opened Claude Code to set herdr
up. herdr's manual tells an agent outside herdr to stop rather than control the person's session
from outside. For this setup the person has asked you to, so you may act on their `default`
session from outside, but only in these ways: `herdr-up` (which never closes anything or types
into a busy pane), `herdr agent start` in a Lead pane it made, and read-only commands
(`workspace list`, `tab list`, `pane list`, `agent list`, `pane read`). Nothing else from outside.

## Safety

- Inside a herdr pane, `HERDR_SOCKET_PATH` points every `herdr` command at that pane's session and
  wins over `HERDR_SESSION` and `--session`. If you find yourself inside herdr
  (`test "$HERDR_ENV" = 1`), reach another session only with
  `env -u HERDR_SOCKET_PATH -u HERDR_PANE_ID -u HERDR_TAB_ID -u HERDR_WORKSPACE_ID -u HERDR_ENV herdr --session NAME ...`,
  after `workspace list` that way shows it is that session.
- Never run `herdr server stop`, `herdr update` or a server restart: each stops every agent.
- Never close a pane, tab or space you did not open, and never type into a pane that runs one of
  the person's agents or programs.

## Steps

1. [judgment] Find the platform and what it has: `uname -a`; on Linux `grep -i microsoft
   /proc/version` (WSL); `ps -p 1 -o comm=` (`systemd` or not); `python3 --version` (3.9 or
   later) and `git --version`; `command -v claude`. On macOS, `python3` may open the Xcode tools
   prompt: let the person accept it. Say which path they are on:
   - **macOS or Linux:** the whole setup.
   - **WSL on Windows:** the whole setup, run inside WSL. The clone must live in the WSL file
     system (for example `~/automation-toolbox`), not on a Windows drive.
   - **Native Windows:** herdr runs there, but this repo's commands and restart setup need WSL. Do
     steps 2 and 3 only, then recommend WSL for the layout, and stop.
2. [script] Install herdr if `command -v herdr` finds nothing. Show the command and ask first:
   Linux, WSL, macOS `curl -fsSL https://herdr.dev/install.sh | sh` (or `brew install herdr`);
   native Windows `powershell -ExecutionPolicy Bypass -c "irm https://herdr.dev/install.ps1 | iex"`.
   Check `herdr --version`. If it went to `~/.local/bin` and that is not on PATH, add it to the
   shell profile; the running Claude session does not see the new PATH, so call
   `~/.local/bin/herdr` by its full path for the rest of this setup.
3. [script] Claude Code integration, so each Claude pane resumes its own conversation after a
   restart: `herdr integration install claude`. It writes a hook script under `~/.claude/hooks/`
   and adds hook entries to `~/.claude/settings.json`; tell the person so. It needs `~/.claude`
   to exist (run `claude` once first) and acts on Claude sessions started after it.
   `herdr integration status` must show `claude: current`.
4. [script] Config. If `~/.config/herdr/config.toml` exists and is not already a link, show the
   person its keys that this repo's file lacks, and copy it beside itself as
   `config.toml.bak-<YYYYMMDD>`. Then link this repo's file:
   `mkdir -p ~/.config/herdr && ln -sf "$REPO/herdr/config/config.toml" ~/.config/herdr/config.toml`.
   If a server runs, `herdr server reload-config` must report `"status":"applied"`.
5. [script] Commands on PATH, so herdr panes and leads in other folders find them:
   `mkdir -p ~/.local/bin && ln -sf "$REPO"/herdr/bin/herdr-up "$REPO"/herdr/bin/herdr-lead-tab "$REPO"/herdr/bin/herdr-status-pane ~/.local/bin/`.
   Check `command -v herdr-up`. The lead skills come with the `herdr` plugin: if
   `claude plugin list` does not show `herdr@f3-insights`, install it as `stack-setup` steps 4 and
   6 say.
6. [script] Come back after a reboot.
   - **Linux or WSL with systemd:**
     1. Ask the person to run `sudo loginctl enable-linger "$USER"`. It is required: without it
        the service stops, with every agent, when they log out. If they decline, skip this whole
        step and say what that means.
     2. `mkdir -p ~/.config/systemd/user && cp "$REPO/herdr/setup/herdr-server.service" ~/.config/systemd/user/`.
        Edit the copy: the herdr path (`command -v herdr`), and on plain Linux delete the
        `Environment=` line; on WSL check each Windows folder in it exists.
     3. `systemctl --user daemon-reload && systemctl --user enable herdr-server.service`. Do not
        start it now: it is for the next boot, and it skips when herdr already runs.
     4. WSL: ask the person to copy `herdr/setup/keep-wsl-running.vbs` into their Windows Startup
        folder (Win+R, `shell:startup`). From WSL, `wslpath` turns the Windows path of
        `%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup` into one `cp` can use; run
        `cmd.exe` from a Windows drive folder, or it prints a warning into the path. If their
        distro is not the default one (`wsl.exe -l -v`), add `-d NAME` in the copy.
   - **WSL without systemd:** tell the person to add `[boot]` and `systemd=true` to
     `/etc/wsl.conf` (with `sudo`) and run `wsl.exe --shutdown` from Windows, which stops
     everything in WSL. Then repeat step 1 and this step.
   - **Linux without systemd, or macOS:** say that this repo has no auto-start for them; after a
     restart they open herdr and every space and agent comes back from its saved session.
   - **Windows:** tell them about `herdr/README.md` "Windows Update restarts" and its limits. They
     change those settings themselves.
7. [judgment] Interview, one question at a time, in plain words:
   1. What are the areas of your work and life where you would run agents? (Clients, projects,
      a side business, home, money.) Three to eight is a good start.
   2. For each area: which folder is its home? On WSL, a Windows folder such as `C:\Users\...` is
      under `/mnt/c/` (the Windows drive). Check each folder exists; offer to make a missing one.
   3. For each area: does it need extra tabs from the start (a job that always runs there), and in
      which folder? Most areas need none.
   4. For each area: which command starts its lead? Plain `claude` is the default.
   5. In what order should the areas appear?
8. [script] Write the layout file `~/.config/herdr/spaces.yaml` in the format of
   `herdr/spaces.example.yaml` (keep its header comment). If the file exists, show it and ask
   whether to replace it or add to it; copy it beside itself as `spaces.yaml.bak-<YYYYMMDD>` first.
   Show the person the file, let them correct it, and save their corrections. Run
   `herdr-up --dry-run`; a layout error names its line: fix it and run the dry run again.
9. [script] Build the spaces. If no herdr server runs, ask the person to open herdr in a second
   terminal window (not this one, which runs Claude Code): type `herdr`. herdr makes a space for
   the folder it starts in; that extra space is expected, and the person may close it. Run
   `herdr-up --dry-run` and show what it will do, then `herdr-up`. Spaces appear in the file's
   order when none of them existed before.
10. [judgment] Offer a `STATUS.md` with a `## Next` section in each area folder that has none (the
    status pane shows those lines). Write one only where they agree, with only the items they give.
11. [script] Start one lead, so they see it work. Tell the person first that a new folder makes
    Claude ask whether to trust it, and that they answer it in that pane. Run
    `herdr-up --space "<area>" --leads`, then show `herdr agent list` with its state.
12. [judgment] Teach `herdr/README.md` "Good practice" and "Daily keys": detach with `ctrl+b q`,
    the mouse works for everything, a capital letter in a key means shift. To change the layout
    later, they edit `~/.config/herdr/spaces.yaml` and run `herdr-up` (the `herdr-spaces` skill).
13. [script] Check, and show the evidence: `herdr --version`; `herdr integration status`;
    `readlink ~/.config/herdr/config.toml`; `systemctl --user is-enabled herdr-server` (where set
    up); `herdr workspace list` shows each area; a second `herdr-up` prints "nothing to do" for
    each; for one area, read its status pane with
    `herdr pane read <right pane id> --source visible --lines 20` and see the board.

## Done when

herdr runs, the Claude integration is current, the config and commands are linked, the `herdr`
plugin is installed, the restart setup is in place or its absence is explained, the layout file
holds the person's areas, each area has a space with a Lead tab and a running status pane, and
the person has seen one lead start and knows how to detach without stopping anything.

## Output

A short summary: what was installed, what starts by itself after a reboot (or why not), the
layout file's path and its spaces as a table (area, folder, lead, tabs), what the person must
still do themselves (a Startup-folder copy, a `sudo` line, a Windows setting), and where to read
more (`herdr/README.md`, `herdr --skill`).

## Never

- Read or print a password, token or key, or complete a sign-in for the person.
- Run `herdr server stop`, `herdr update` or a server restart, or reach a session other than the
  one meant.
- Close or type into a pane, tab or space you did not open in this setup.
- Run a `sudo` or administrator command yourself; the person runs it.
