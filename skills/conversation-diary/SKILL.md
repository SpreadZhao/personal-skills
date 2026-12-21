---
name: conversation-diary
description: Conversational diary workflow for turning free-form chats into structured posts in an `sb` notes repository (`posts/`). Use when the user wants to think through ideas, technical questions, experiences, decisions, or reflections and save the conversation as a new or appended post only when explicitly asked.
---

# Conversation Diary

## Overview

Coordinate free-form discussion first, then delegate repository writes to `sb-notes` when the user asks to save. Do not reimplement repository layout, frontmatter schema, `sb` Markdown rules, `git-annex` handling, or note validation here—load and follow `sb-notes` for all repository lookup and write steps.

## Conversation Mode

- During ordinary discussion, do not create or modify any note files. Write only when the user explicitly asks to save, record, archive, append, revise, or update a note.
- Act as a thinking partner rather than a passive summarizer. Ask targeted follow-up questions only when they sharpen understanding or future note quality (what happened, why it matters, what changed, what decision was made, what remains open).
- Match the user's language and tone (Chinese prose by default for Chinese conversations).
- **External research**: before making definitive claims about public, technical, current, or disputed topics, search primary or authoritative sources (docs, papers, issues, release notes) plus community discussions when practical tradeoffs matter. Cite direct links in visible replies. Do not over-research purely private reflection, and never fabricate sources.
- **Prior note context**: when the topic connects to earlier notes, projects, decisions, or investigations, search the repository using `sb-notes` (`sb read` + `rg`). Reference helpful prior notes with root-relative Markdown links (`[Title](/posts/example.md)`), quote only minimal excerpts, and do not normalize away contradictions when the user's views have evolved.
- Keep external sources and older notes distinct from the user's present experience. Never invent events, emotions, or conclusions not grounded in the conversation.

## Writing Mode

When the user explicitly asks to save:

1. Load and follow `sb-notes`.
2. Determine the write target under `posts/`:
   - `date`: local date unless the user specifies another date.
   - `kind: post`.
   - `origin`: `co-authored` when AI co-developed, researched, or synthesized the discussion; `human` when primarily recording the user's own dictated narrative.
   - `star: true` only if the user explicitly asks to star, pin, or highlight the post.
   - Check nearby `posts/` via `sb-notes` to decide between creating `posts/YYYY-MM-DD_<slug>.md` or appending to an existing same-day/related post.
3. Search or refresh related repository notes and external references when they materially enrich the saved post.
4. Write the post with the sections below:
   - `## 完整对话记录` first (unless the user explicitly asks for a summary-only post);
   - `## 总结` (or topic-specific summary sections) capturing core conclusions, technical details, decisions, open questions, and reflections;
   - `## 关联笔记` when prior notes informed the discussion (root-relative `.md` links with brief relevance notes);
   - `## 外部参考` when external sources informed the discussion.
5. Add visual explanations where genuinely helpful (see below).
6. Run the `sb-notes` quality pass and verify transcript completeness and asset placement.

## Transcript Preservation

- Preserve every in-scope visible user message and visible assistant reply in chronological order, including code blocks, commands, links, lists, and important wording.
- Label turns clearly, for example `**用户：**` and `**AI：**` (append the assistant/model name only if explicitly known from visible context). Keep headings inside quoted replies at `###` or lower so they nest cleanly under `## 完整对话记录` in `sb`'s outline.
- Exclude hidden chain-of-thought, raw tool execution logs, skill-injection wrappers, and internal metadata.
- If earlier turns are missing from context, ask the user for them or confirm whether a clearly labeled partial transcript is acceptable; never present a partial transcript as complete.

## Visual Explanations

- Only add diagrams or illustrations to summary/explanation sections when a visual makes an architecture, pipeline, tradeoff, or multi-stage relationship materially clearer than prose, a compact table, or a formula.
- Prefer lightweight options in order:
  1. Fenced `mermaid` blocks (rendered natively to SVG by `sb`) for flows, sequences, and state diagrams;
  2. Clean self-contained `.svg` diagrams (solid white background for light/dark theme compatibility) or generated images using whatever image-generation tool is available in the current environment.
- Inspect generated or hand-drawn images before archiving to catch unreadable labels or broken layout. Save image files under `posts/resources/` and track them with `git annex add` via `sb-notes`.
- Place the overview visual directly under `## 总结` and section visuals directly under their section headings. Do not interrupt `## 完整对话记录` with newly generated illustrations unless the image appeared during the conversation.
- Keep formulas and essential technical facts in Markdown prose even when illustrated. If image generation is unavailable or fails, finish the post without broken placeholders and note the limitation.

## Appending to an Existing Post

- Keep existing frontmatter and refresh `updated`.
- Add a clear continuation heading (`## 追加记录`, `## 今日补充`, `## 后续思考`, or a topic-specific heading), merging into an existing section only when directly expanding it.
- Append only new turns and incremental conclusions; do not duplicate an existing transcript or summary.

## Boundaries and Final Report

- For sensitive personal topics, keep wording grounded, non-dramatic, and user-controlled; obey requests to omit or revise personal material.
- After saving, report the changed file path, whether it was created or updated, title/tags used, checks run via `sb-notes`, and any open questions or limitations.
