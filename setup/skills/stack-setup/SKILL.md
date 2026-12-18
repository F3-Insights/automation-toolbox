---
name: stack-setup
description: The front door of the F3 Insights automation toolbox. Checks the person's platform (Windows with WSL, macOS, Linux) and basics (git, Python, Claude Code), adds this repo as a Claude Code plugin marketplace, installs the plugins they pick (setup, herdr, review, everyday, and software for developers), then hands herdr to herdr-setup. Use for "set me up", "get me started", "what can I install from here". For herdr alone, use herdr-setup.
---

# Set someone up with the toolbox

You are helping a person install this repo's Claude Code plugins and, if they want it, herdr, the
terminal workspace their agents live in. If this skill runs from a clone, read the repo's
`README.md` (the plugins, the platform table) and `AGENTS.md` (the rules) first; otherwise (a
marketplace install with no clone) use the summary in this skill. Work one step at a time: say what the step does and why
in one or two plain sentences, run it, check it, then move on.

The person types every password, `sudo` command and sign-in. Ask before anything that downloads
and runs an installer. Never read or print a token or key.

## Steps

1. [judgment] The platform. Run `uname -a`; on Linux, `grep -i microsoft /proc/version` (WSL).
   - **WSL:** good. Check the clone is in the Linux file system (`pwd` does not start with
     `/mnt/`); if it does, explain that this is slow and fragile there, and offer to clone again
     into `~/automation-toolbox`.
   - **macOS or Linux:** good.
   - **Native Windows** (Git Bash, PowerShell): the plugins install here, but herdr's commands and
     restart setup need WSL. Give the steps from the README's platform table (`wsl --install -d
     Ubuntu` in an administrator PowerShell, a restart, a Linux user, Claude Code installed inside
     Ubuntu, this repo cloned again there) and recommend WSL. If they want the plugins only, go on
     without herdr.
2. [script] The basics, each with its version: `git --version`; `python3 --version` (3.9 or
   later); `claude --version`; on WSL and Linux, `ps -p 1 -o comm=` (systemd or not, which herdr's
   auto-start needs). For anything missing, give the one install line for their platform (README,
   "Before you start") and let them run it.
3. [judgment] Where the repo is. If this session runs in a clone of this repo (the folder holds
   `.claude-plugin/marketplace.json` with `"name": "f3-insights"`), use it. Otherwise ask whether
   to clone it: `git clone https://github.com/F3-Insights/automation-toolbox.git ~/automation-toolbox`.
   A clone is needed for herdr (its config and commands are linked from it) and keeps one copy of
   everything: a `git pull` there updates the skills and the commands together.
4. [script] Add the marketplace, once. From a clone: `claude plugin marketplace add <clone path>`.
   Without one: `claude plugin marketplace add F3-Insights/automation-toolbox`. Check
   `claude plugin marketplace list` shows `f3-insights`. If it was added before, skip this step.
5. [judgment] Show the plugins as a numbered list, from the README's "What is in it" table, and
   recommend the core set: `setup`, `herdr`, `review` and `everyday`; add `software` for someone
   who builds software. Ask which to install.
6. [script] Install each one they pick, for every folder they work in (user scope, the default):
   `claude plugin install <plugin>@f3-insights`. Then `claude plugin list` must show each as
   enabled. Tell the person the new skills load in their next Claude session, or after
   `/reload-plugins` in this one.
7. [judgment] If they picked `herdr`, follow the `herdr-setup` skill from its first step, from the
   clone. If they skipped herdr, say what it gives them in one sentence and that "set me up with
   herdr" starts it later.
8. [judgment] Close with a short summary.

## Done when

Each plugin the person picked is installed and listed as enabled, herdr is set up or skipped with
the reason, and the person knows what is left for them to do themselves.

## Output

A short summary: the platform, the clone's path (if any), the plugins installed, herdr's state,
what the person must still do themselves (a `sudo` line, a Windows setting), how to update later
(`git pull` in the clone, or `claude plugin marketplace update f3-insights` and
`claude plugin update <plugin>@f3-insights` without one), and where to read more.

## Never

- Read or print a password, token or key, or complete a sign-in for the person.
- Run a `sudo` or administrator command yourself.
- Install a plugin the person did not pick, or change their Claude settings beyond the
  marketplace and the plugins.
