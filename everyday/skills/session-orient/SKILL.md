---
name: session-orient
description: The opening move of a Claude Code session in any folder, and the pair of session-close. Reads the folder's rules and status files, checks git against the remote, finds what changed since the last session, then gives a short report and a numbered list of next jobs and waits for the person to pick. Reads only. Use for the first message of a session, "where were we" or "get oriented". Not for wrapping up (session-close) or for overseeing agents in a herdr space (herdr-supervise).
---

# Get oriented

A quick look around before any work starts: what this folder is for, what its rules are, where the
last session stopped, what changed since, and what to do next. This skill reads and reports. It
changes nothing, then asks the person what to do. `session-close` is its pair: it writes what a
session settled into the files this skill reads.

## Inputs

- **The folder:** the one the session started in.
- **What the person said** (optional): a goal, a file, a question. If it already names the job,
  give the report without the question and start that job.

## Steps

1. [judgment] Read the folder's rules from the top down. Find the top of this piece of work: the
   git repository root if there is one, else the start folder (never go above the home folder).
   In that folder and each folder down to the start folder, read `AGENTS.md`, `CLAUDE.md`,
   `README.md` and `STATUS.md` where they exist, and in a repository `CONTEXT.md` too. Follow a
   file's pointers only as far as the next job needs.
   → a file the rules name is missing: note it and carry on
2. [script] Git, when the folder is a repository:
   - `git status --short --branch` (branch, uncommitted changes);
   - `git fetch --quiet`, then `git rev-list --left-right --count HEAD...@{upstream}` (behind and
     ahead of the remote; say "no upstream" when the branch has none, and "fetch failed" with the
     reason when it fails, then carry on);
   - `git log --oneline -n 10` and `git stash list`.
3. [judgment] Where the last session stopped. In `STATUS.md`: the date of the last update, what
   it says is next, the open items with their owners, and the last few log lines. No `STATUS.md`:
   say so; it is the first thing `session-close` would write.
4. [script] What changed since. The commits after the last `STATUS.md` update
   (`git log --since=<that date> --oneline`), and files modified after it
   (`find . -newer STATUS.md -type f -not -path './.git/*' | head -30`, skipping build and
   dependency folders). Outside git, the newest files in the folder with their dates.
5. [judgment] What looks off: a remote ahead of you, uncommitted work nobody mentioned, a
   `STATUS.md` older than the last commits, a next step that the log shows is already done, a rule
   file that contradicts another.
6. [ask] Report, then ask. The report is a few short lines: what the folder is for, the branch and
   where it stands against the remote, where `STATUS.md` left off and when, what changed since,
   and anything off. Then one numbered list of next jobs, most likely first: the `## Next` items
   from `STATUS.md`, an obvious fix for what looked off (for example "pull the 3 new commits
   first"), and last "something else". Recommend one. Then wait.
   → the person picks a job: start it, following the folder's rules
   → the folder has no `STATUS.md` or `AGENTS.md` and the person wants one: write it with them
     as `session-close` describes, and only then

## Done when

The person has a short, true picture of the folder and has said what to do next.

## Output

The report and the numbered list, in the session. No file.

## Never

- Write, move, stage or commit anything, or pull or push, before the person picks a job.
- Run a build, a test suite or an installer as part of orienting.
- Read a secrets file (`.env`, keys, credentials), even when the rules point to one.
- Describe a file or a commit you did not open or list.
