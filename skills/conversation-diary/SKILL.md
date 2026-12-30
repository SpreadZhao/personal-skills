---
name: conversation-diary
description: Discuss experiences, technical questions and decisions, then save or revise a post in an sb notes repository only on explicit request. Manages dialogue capture, companion transcripts, and refactoring of existing conversation logs.
---

# Conversation Diary

Help the user develop their thinking through discussion. Use `sb-notes` for repository operations and `learning-article-style` for the main article when writing begins. Keep transcript handling here.

## Conversation Mode

- During ordinary discussion, do not create or modify any note files. Write only when the user explicitly asks to save, record, archive, append, revise, refactor, or update a note.
- Act as a thinking partner rather than a passive summarizer. Ask targeted follow-up questions only when they sharpen understanding or future note quality (what happened, why it matters, what changed, what decision was made, what remains open).
- Match the user's language and tone (Chinese prose by default for Chinese conversations).
- **External research**: before making definitive claims about public, technical, current, or disputed topics, search primary or authoritative sources (docs, papers, issues, release notes) plus community discussions when practical tradeoffs matter. Cite direct links in visible replies. Do not over-research purely private reflection, and never fabricate sources.
- **Prior note context**: when the topic connects to earlier notes, projects, decisions, or investigations, search the repository using `sb-notes` (`sb read` + `rg`). Reference helpful prior notes with root-relative Markdown links (`[Title](/posts/example.md)`), quote only minimal excerpts, and do not smooth over contradictions when the user's views have evolved.
- Keep external sources and older notes distinct from the user's present experience. Never invent facts, events, emotions, or conclusions not grounded in the conversation.

## Writing Mode

When the user explicitly asks to save, write, or refactor a note:

1. Load and follow `sb-notes`.
2. Determine the write target under `posts/`:
   - `date`: local date for a new post unless the user specifies another date; preserve the original `date` and refresh `updated` when refactoring or appending to an existing post.
   - `kind: post`.
   - `origin`: `co-authored` when AI co-developed, researched, or synthesized the discussion; `human` when primarily recording the user's own dictated narrative.
   - `star: true` only if the user explicitly asks to star, pin, or highlight the post; omit `star` otherwise.
   - Check nearby `posts/` via `sb-notes` to decide between creating `posts/YYYY-MM-DD_<slug>.md` or updating an existing related post.
3. Search or refresh related repository notes and external references when they materially enrich the post.
4. Identify the user's starting point, evidence, changes of mind, decisions, and outstanding questions from the visible discussion. Load and follow `learning-article-style` for the main post, including revisions and appendices. Keep a personal diary in the user's voice. Apply the style only to the authored prose, never to the verbatim transcript.
5. Archive the full visible user-AI dialogue and link both files as described below. Run the quality checks on the resulting files.

## Companion Transcript File

Keep the main post focused on clean reading while preserving the full visible user-AI dialogue in a dedicated companion file under `posts/resources/`:

- **Path and Git tracking**:
  - Save the transcript at `posts/resources/YYYY-MM-DD_<slug>-transcript.md`, matching the main post's `YYYY-MM-DD_<slug>` basename.
  - Keep transcript `.md` files in **ordinary Git**—never run `git annex add` on Markdown files (only binary/media assets belong in `git-annex`). Because `resources/` is excluded from main note listings while direct links remain valid, companion transcripts stay out of the primary post index yet render cleanly when opened.
- **Frontmatter and bidirectional links**:
  - Give the transcript standard `sb` YAML frontmatter (`title: "<Main Title>（完整对话原文）"`, matching `date` and `updated`, `kind: post`, `origin: co-authored`, `tags` copying the main post's tags plus `transcript`, and a one-line `summary`).
  - At the top of the transcript (right below the H1), add a backlink to the main post:
    `> 返回整理后的正文：[<Main Title>](/posts/YYYY-MM-DD_<slug>.md)`
  - In the main post, place a single concise link right under the H1 before the opening paragraph:
    `> 完整逐轮对话见 [原始对话记录](/posts/resources/YYYY-MM-DD_<slug>-transcript.md)。`
- **Transcript fidelity and hygiene**:
  - Preserve all visible `**用户：**` and `**AI：**` turns faithfully without rewriting or summarizing them away.
  - Exclude hidden chain-of-thought, raw tool execution logs, and platform skill-injection wrappers (such as injected `SKILL.md` instructions or local skill file paths).
  - Demote headings inside quoted turns to `###` or lower (or use `## 对话 N` / `## 追加对话（YYYY-MM-DD）` for multi-session logs with inner headings at `###` or lower) so the document outline stays well-formed.
  - Keep `sb` CommonMark hygiene: no Obsidian `[[...]]` / `![[...]]` syntax, no `file://` URLs, and no accidental unescaped paired `$` currency signs that trigger inline math.
  - If earlier conversation turns are missing from context, note the boundary honestly or ask before claiming completeness.
  - If the user explicitly asks to omit the transcript (for example, private material they prefer not to archive verbatim) or explicitly asks to inline it in the main post, follow the user's request.

## Appending and Refactoring Existing Posts

- **Appending**: Keep existing frontmatter, refresh `updated` in both the main post and its companion transcript, integrate the new insight into the relevant section or add a clearly titled continuation, and append the new visible turns under `## 追加对话（YYYY-MM-DD）` in `posts/resources/YYYY-MM-DD_<slug>-transcript.md` (creating the companion file and top link if not yet present).
- **Refactoring an old dialogue-log post**:
  - Read the entire source note carefully first so no user observation, technical detail, bug, link, or attachment is missed.
  - Extract the original visible dialogue section(s)—including any addendum dialogue sections—into `posts/resources/YYYY-MM-DD_<slug>-transcript.md` with clean frontmatter, heading hierarchy, and backlink, and add the top link right under the main post's H1.
  - Keep the original `date`, refresh `updated`, and update `title`/`summary` if sharpening them improves clarity without changing the post's topic.
  - Preserve every valid local link and existing `posts/resources/` asset, and verify none were dropped.

## Quality Self-Audit and Final Report

Before reporting completion:

1. Run the full `sb-notes` quality pass on the main post and, unless explicitly omitted, the companion transcript (`sb read --fields path,meta`, bidirectional root-relative links verified on disk, no Obsidian wikilinks or `file://` URLs, math `$` delimiters checked so currency/variable signs do not accidentally trigger math mode, companion `.md` confirmed in ordinary Git rather than `git-annex`, `git annex` status verified for binary assets, and `git status --short`).
2. Run the `learning-article-style` review on the main post. Separately check transcript completeness against the available turns, including any explicit omissions or missing history.
3. For sensitive personal topics, keep wording grounded, non-dramatic, and user-controlled; obey requests to omit or revise personal material.
4. Report the changed file paths (main post and companion transcript), whether they were created or updated, title/tags used, checks run via `sb-notes`, and any open questions or follow-ups.
