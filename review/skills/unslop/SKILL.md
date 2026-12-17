---
name: unslop
description: "Edits any drafted text so it reads as written by a careful professional for its one reader, by principle rather than rule list, and covers all five readers: a paying client's deliverable (deck, report-out, readout), an email or short message, a proposal, SOW, MSA or the note carrying it, editorial or marketing writing (posts, seminar scripts, landing pages), and technical writing for engineers (README, ADR, commit message, PR text). Applies the five universal principles, then reads the one reader file that fits. Must apply to any drafted writing; use for \"unslop this\", \"tighten this\", \"make it sound less like AI\". It edits and drafts nothing: a new email is comms-draft-email, a reply comms-reply-to-email, a proposal bd-proposal-workstream, a PR body's structure software-pr."
---

# Unslop

Edit text so it reads as written by a careful professional for a specific reader. This file holds
the principles that apply to all writing and decides which reader file to read. Each reader file
in `references/` holds what changes by reader: who is reading, how the principles bite, the
reader's own principles with examples, what to keep, the mechanics and a self-audit. Read only the
one the text needs.

## The five universal principles

Each principle states the goal, then the question to ask of a sentence. Apply the question; do not pattern-match.

1. **Information, not rhythm.** A sentence earns its place by what it tells the reader, never by how it sounds. Ask: can a clause be removed or reordered without losing a fact? If yes, the shape was doing the work. Rewrite flat. This one question catches the escalating series, the matched two-part contrast, the fragment followed by a maxim, and the closing epigram, without naming any of them.

2. **State the thing; do not name it.** A coined label, a metaphor, a nickname, or a clever heading asks the reader to decode before they can understand. Ask: does the reader learn more from the label than from the plain statement it replaces? If not, write the statement. Exception: a term that is defined once and used consistently (a glossary entry, a defined contract term, a named component in a design record) is vocabulary, not decoration. The test is definition and consistent use, not part of speech.

3. **Specific to this reader, or gone.** If a sentence could appear unchanged in a document for a different client, project, or audience, it says nothing about this one. Ask: swap the name; does the sentence still hold? If yes, delete it or replace it with the fact that only applies here.

4. **Write from the reader's side of the page.** The reader wants what they learn or must decide, not what the author did to produce it. Ask: does this line change what the reader knows or does? Process narration, reassurance, and transitions fail this test.

5. **Register is a promise.** The reader has an expectation of how this kind of text behaves. A paying client reads a deliverable as a record of work and judgment; a signer reads a contract as a set of obligations; an engineer reads a doc as instructions. Anything that reads as performance (cleverness, drama, rhythm for effect) spends the trust that register promised. Editorial writing is the one place this principle relaxes, because that reader expects a voice.

## Invariants that do not change by reader

- No em dashes and no en dashes, anywhere, including ranges. Write "30 to 45 minutes" or "Weeks 2-3".
- Sentence-case headings except proper nouns.
- Straight quotes.
- No decorative emoji.

## The reader files

| Read | When the text is |
|---|---|
| `references/deliverable.md` | Billed work product handed to a client who will act on it: decks, report-outs, executive updates, findings readouts, workshop summaries. |
| `references/email.md` | Addressed to named people and sent as a message rather than delivered as a document, client-facing or internal. |
| `references/proposal.md` | Creating, limiting or pricing an obligation: proposals, SOWs, MSAs, exhibits, and the cover notes that carry them. |
| `references/editorial.md` | Teaching or persuading a reader rather than handing them work product: seminar scripts, posts, newsletters, landing pages, teaching decks, thought leadership. |
| `references/technical.md` | For an engineer who has to act without asking: READMEs, ADRs, glossaries, design docs, code comments, runbooks, commit messages, PR descriptions. |

`references/symptoms.md` is the scanning list of surface patterns, the same for every reader. A
caller that names the reader, as in "`unslop` (email)", has chosen the file; read that one.

## Steps

1. [judgment] Read the whole text. Decide who receives it and what they will do with it. That decides the reader file, not the format of the text: a deck can be editorial, an email can carry a contract term. Say in one line which file you chose so the user can override. If the text mixes readers (a deck with a contract slide, an email that attaches a proposal), split it and edit each part under its own file. If the reader is genuinely unclear, state your assumption in one line and proceed; ask only when the two candidate readers would produce different edits.
2. [judgment] Read that one reader file from `references/`, and not the others.
3. [judgment] Edit by principle: the five questions above, then the reader file's principles, keep list and mechanics. Preserve meaning. Compress, do not cut substance.
4. [judgment] Scan `references/symptoms.md`. A match is a prompt to ask the relevant principle's question, never an automatic edit. A word on the metaphor list that the document defines and uses consistently stays.
5. [judgment] Self-audit: the reader file's self-audit first, then ask what in this text would make a careful reader suspect a model wrote it, whether the author would say each sentence out loud to this reader, and whether the edit lost any fact, number, name or commitment. Fix what those surface.
   → done

## Output

The edited text, then a short list of what changed and why, grouped by principle, naming the reader file used.

## Never

- Add voice, opinion or texture to text whose reader did not ask for it. Deliverables, proposals and technical docs are finished when every sentence carries a fact the reader needs and nothing else; only `references/editorial.md` carries guidance on voice.
- Drop a fact, number, name, defined term or commitment to make the text shorter.
- Draft the text itself. A new email, a reply, a proposal or a PR body comes from its own skill, then comes here.
