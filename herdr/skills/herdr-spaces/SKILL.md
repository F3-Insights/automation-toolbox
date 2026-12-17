---
name: herdr-spaces
description: Changes which herdr spaces and tabs a person keeps, through their layout file (~/.config/herdr/spaces.yaml), then runs herdr-up to bring the live session in line. Use for "add a space for my new client", "give Product a Docs tab", "my status panes are gone after a restart", or "start the lead in Home". Not for first-time setup (herdr-setup) or for running the agents inside a space (herdr-supervise).
---

# Change the herdr layout

The layout file `~/.config/herdr/spaces.yaml` says which spaces the person keeps, in order, with
each space's folder, lead command and extra tabs. `herdr-up` makes the live session match it. It
adds what is missing and never closes, renames or moves anything it did not make. The format is
in the header of `herdr/spaces.example.yaml` in this repo (the `herdr` plugin's folder).

## Steps

1. [script] Read the layout file. If it is missing, offer to write one from the person's areas of
   work (the interview in `herdr-setup`, step 7) and stop here until they agree.
2. [judgment] Make the change they asked for in the file, in its own shape:
   - **A new space:** a `- name:` item with its `folder` (check the folder exists), placed where
     they want it in the order. A new space appears after the existing ones whatever its place in
     the file, because herdr cannot reorder spaces from here; say so.
   - **A new tab:** a `- name:` item under the space's `tabs:`, with a `folder` if it differs from
     the space's.
   - **Another lead command:** the space's `lead:` line (for example `claude --continue`).
   - **Remove or rename:** edit the file, then tell the person that herdr-up will not close or
     rename the live space or tab. They close it with `ctrl+b D` (space) or `ctrl+b X` (tab), or
     rename it with `ctrl+b W` or `ctrl+b T`, so the live name matches the file.
3. [script] Show the change: the lines you edited, then `herdr-up --dry-run` (add `--space NAME`
   for one space). A layout error names its line; fix it and run the dry run again.
4. [script] Run `herdr-up` with the same options and show its output.
5. [script] To start a lead, run `herdr-up --space NAME --leads`. It types the lead command only
   into a Lead pane that sits at an idle shell. Start leads one at a time, when a space needs work.

After a restart, `herdr-up` alone starts again each status pane that came back as a bare shell.

## Where you run

Inside herdr, every `herdr` command acts on the session your pane lives in (`HERDR_SOCKET_PATH`
wins over `--session`). Outside herdr, it acts on the default session. Never reach another session
without the `env -u ...` line in `herdr/README.md`, "One rule that prevents a bad morning".

## Never

- Close, rename or move a live space, tab or pane yourself; the person does that.
- Type into a pane that runs something, or start every lead at once.
- Run `herdr server stop`, `herdr update` or a server restart.
