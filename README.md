# Automation toolbox

Free agent skills and a terminal workspace setup for [Claude Code](https://claude.com/claude-code),
from [F3 Insights](https://f3insights.com). It is the generic layer of the way we work with agents:
a workspace where many agents run side by side, a reviewer that checks finished work against its
sources, a pair of skills that open and close every session, and skills for building software.

The repo is a Claude Code plugin marketplace. Each folder below is one plugin you can install on
its own. Claude Code sets it up with you: it checks your machine, installs what you pick, asks
about your areas of work and checks each step.

## What is in it

| Folder | Plugin | What it gives you |
|---|---|---|
| [`setup/`](setup/) | `setup` | The front door. Say "set me up": it checks your machine, installs the plugins you pick and sets up herdr with you. |
| [`herdr/`](herdr/README.md) | `herdr` | A terminal workspace for your agents, built on [herdr](https://herdr.dev): one space per area of your work, each with a Lead agent and a status pane, made from a layout file by `herdr-up`. On Linux and WSL with systemd, herdr starts again by itself after a reboot; on macOS you open herdr. |
| [`review/`](review/) | `review` | The `review-check` agent, a read-only reviewer you hand a piece of work and its sources; it picks the checklist that fits (figures, facts, a report tie-out, completeness, a red-team pass, plain writing) and returns PASS or FAIL with numbered fixes. |
| [`software/`](software/) | `software` | Skills for building software with Claude Code: questions a spec must answer, architecture, bug diagnosis, grilling a plan against the docs, code and security review, verification, pull requests and documentation. |
| [`everyday/`](everyday/) | `everyday` | The skills for every session: `session-orient` to start in any folder, `session-close` to end one by writing its decisions, finished work and next steps to `STATUS.md`, plus commands that read Excel, PDF and PowerPoint files, meeting transcripts and YouTube captions. |

We recommend `setup`, `herdr`, `review` and `everyday` as the core set, and `software` if you build
software.

## Before you start, by platform

| | Windows | macOS | Linux |
|---|---|---|---|
| Where it runs | Inside WSL (Ubuntu). Install it once: open PowerShell as administrator, run `wsl --install -d Ubuntu`, restart, and create your Linux user. Then use the **Ubuntu** profile in Windows Terminal for every step below | The Terminal app | Any terminal |
| Claude Code | Inside Ubuntu: `curl -fsSL https://claude.ai/install.sh \| bash` | `curl -fsSL https://claude.ai/install.sh \| bash` | `curl -fsSL https://claude.ai/install.sh \| bash` |
| Also needed | `git` and Python 3.9 or later (Ubuntu has Python; `sudo apt install git` if git is missing) | `git` and Python 3.9 or later (the first use offers to install Apple's command line tools: accept) | `git` and Python 3.9 or later |
| Where to clone | In Ubuntu's own file system (`~/automation-toolbox`), not on a Windows drive | Anywhere | Anywhere |
| herdr | Full setup, including auto-start after a reboot | Full setup; you open herdr after a restart | Full setup where systemd runs |

The plugins also work in Claude Code on native Windows; herdr runs there too, but the herdr
commands and auto-start in this repo need WSL. Sign in to Claude Code (`claude`, then follow its
prompt) before the next step.

Two `everyday` skills need a Python package or program: `office-files` needs openpyxl, pypdf and
python-pptx, and `youtube-transcript` needs yt-dlp. Each skill says how to install them.

## Quick start

```
git clone https://github.com/F3-Insights/automation-toolbox.git ~/automation-toolbox
cd ~/automation-toolbox && claude
```

Then say **"set me up"**. The `stack-setup` skill checks your platform and what is installed, adds
this repo as a marketplace, installs the plugins you pick and, if you want it, sets up herdr with
the `herdr-setup` skill. To set up herdr only, say "set me up with herdr".

On native Windows, a git checkout turns the links in `.claude/skills/` into plain files, so "set me
up" finds no skill. Add the marketplace with the commands in "Or add the marketplace directly"
below.

Every skill asks before it runs an installer. You type every password, `sudo` command and sign-in
yourself; no skill reads a token or a key.

### Or add the marketplace directly

Without a clone, from any terminal:

```
claude plugin marketplace add F3-Insights/automation-toolbox
claude plugin install setup@f3-insights
claude plugin install review@f3-insights
claude plugin install everyday@f3-insights
```

Inside Claude Code, `/plugin` does the same from a menu. herdr needs a clone (its config and
commands are linked from it); `setup` offers to make one.

## How install works

The marketplace is named `f3-insights`, so each plugin installs as `<plugin>@f3-insights`. A
plugin's skills are named after it, for example `/everyday:session-orient`, and Claude also picks
a skill on its own when your request fits its description. Plugins install for your user, so they
work in every folder.

- **From a clone** (the quick start), the marketplace points at your clone and the plugins load
  from it. `git pull` in the clone updates every skill and command; start a new Claude session, or
  run `/reload-plugins`, to load the change.
- **From GitHub**, Claude Code keeps its own copy. Update with
  `claude plugin marketplace update f3-insights`, then `claude plugin update <plugin>@f3-insights`.

The plugins carry no version number on purpose: each update follows the repo's latest commit.
Remove one with `claude plugin uninstall <plugin>@f3-insights`.

## Working on this repo

`AGENTS.md` holds the rules for any agent working here. Some skill folders are generated by
F3 Insights from its own library and listed in `.generated-from-library`; please report a fix to
one of them as a GitHub issue rather than a pull request. The herdr commands have tests:
`python3 -m unittest discover -s herdr/tests`.

## License

[PolyForm Shield 1.0.0](LICENSE). In short, you may use, change and share this toolbox for any
purpose except to offer a product or service that competes with it or with what F3 Insights
provides using it; the license text governs. F3 Insights also works with CFO firms on its finance
and consulting methods. To ask, contact us through https://f3insights.com.

herdr itself is Apache 2.0, from https://github.com/herdrdev/herdr, and is installed from its own
site, not copied here.

## Third-party notices

Four skills in `software/` are adapted from [mattpocock/skills](https://github.com/mattpocock/skills)
under the MIT License. [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md) lists each one, and its
license text travels in a `LICENSE` file in the skill's folder.
