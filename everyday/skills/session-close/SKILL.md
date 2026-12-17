---
name: session-close
description: Wraps up a Claude Code session so nothing lives only in the conversation. Gathers what was decided, done and left open, checks each claim against the files and git rather than memory, updates STATUS.md and any doc the session made wrong in the folders it touched, commits only when asked or when the folder's rules say so, and ends with one verdict, "Safe to /clear: yes" or "no" with why. Use for "wrap up", "close out", "checkpoint" or before /clear. The pair of session-orient; not for starting a session.
---

# Close a session

The pair of `session-orient`. A session decides things, finishes things and changes files; this
skill writes each of them where the next session will look, then says whether the person can
`/clear` or close the tab and lose nothing. It works in any folder. It sends nothing and never
pushes.

## Inputs

- **The session:** the conversation so far and the folders it worked in.
- **The mode** (optional): `close` (the default), or `checkpoint` in the middle of a long session
  after a big step; a checkpoint covers only what came after the last close or checkpoint.
- **The person's notes** (optional): anything they want filed.

## Steps

1. [judgment] **Gather.** Walk the conversation from its start and list, in the person's own words
   where they gave them:
   - decisions (what was chosen, and the reason they gave);
   - finished work (what changed, where);
   - next steps and open questions, each with who owns it;
   - changes outside the start folder (another repo, a config file, a machine setting);
   - every folder and repository touched, and every background job started (a server, a build,
     a sub-agent).
2. [script] **Verify against the record, not memory.** For each repository touched:
   `git -C <repo> status --short`, `git -C <repo> log --oneline -n 15`, and `git -C <repo> diff
   --stat`. Open each file an item names. Work that is not on disk or in the log is a next step,
   not finished work. A decision the person did not make or approve is not filed as a decision.
   An item nothing supports is dropped, with the reason.
3. [judgment] **Sweep the docs** in each folder touched: `README.md`, `AGENTS.md`, `CLAUDE.md`,
   `CONTEXT.md` and any index the folder's rules say to keep true. Search them for each name, path,
   command or setting the session changed. Each line now wrong is an item: fix it in place, in the
   doc's own shape, and change nothing else. A rule the person did not state in the session is not
   yours to change: list it for them instead. A file that belongs to someone else is never edited:
   name it and the stale line.
4. [judgment] **Update `STATUS.md`** at the top of each piece of work touched (the repository
   root, or the work folder). Keep its own shape; where there is none, use three parts: where it
   stands (one short paragraph), `## Next` (numbered, each with an owner), and what is unverified
   (claims not yet tested or checked). Add one dated line under `## Log` for this session. Never
   rewrite a past dated entry. Read what is already there first, so nothing is filed twice.
5. [script] **Commit only when asked.** Commit when the person asked for it in this session, or the
   folder's rules (`AGENTS.md`, `CLAUDE.md`) tell an agent to commit its own changes. Then stage
   only the files this session changed, by name (never `git add -A` or `git add .`), match the
   message style of the last five commits, and commit. Never push. Otherwise leave the changes
   uncommitted and say so in `STATUS.md` under `## Next`.
6. [script] **Check ready to clear.** Run `git -C <repo> status --short` again for each repository,
   and check each background job from step 1 (still running or finished).
7. [judgment] **Report** as one numbered list the person can answer item by item ("3) no"): each
   item filed (where, and the text), each doc line fixed, each item dropped with its reason, and
   anything left for them. Then one line for the next session: the most important next step and
   where it is filed. The very last line is the verdict.
   → the person reverses an item: undo it in place, then report again

## Safe to /clear

Write it exactly as `Safe to /clear: yes` or `Safe to /clear: no`. It is `no` while any of these
is true, and each is listed under it with where it should go:

- A repository has uncommitted changes this session made that are neither committed nor named in
  its `STATUS.md` as waiting, with why.
- A background job this session started is still running and nothing filed says what it will
  produce and how to check it.
- A question to the person is unanswered and not filed as an open item with an owner.
- An item could not be filed and is not in the report as text for them.

Anything else, filed, gives `yes`. In a checkpoint the verdict is given the same way; the session
goes on either way.

## Never

- Send a message or an email, or push to a remote.
- Commit a file this session did not change, or commit when neither the person nor the folder's
  rules asked for it.
- File a decision the person did not make, or a reason they did not give.
- Rewrite a past dated entry, or edit a file that belongs to someone else.
- Say `Safe to /clear: yes` while an item above is still open.
