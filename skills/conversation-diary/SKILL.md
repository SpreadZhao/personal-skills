---
name: conversation-diary
description: Conversational diary workflow for turning free-form chats into cohesive, tutorial-style narrative posts in an `sb` notes repository (`posts/`) paired with standalone verbatim transcripts in `posts/resources/`, or refactoring existing dialogue-log posts into that layout. Use when the user wants to think through ideas, technical questions, experiences, decisions, or reflections and save or revise a post only when explicitly asked.
---

# Conversation Diary

## Overview

Coordinate free-form discussion first, then delegate repository lookup, frontmatter, `sb` Markdown formatting, `git-annex` handling, and validation to `sb-notes` when the user asks to write or revise a note. Do not reimplement `sb-notes` rules here—load and follow `sb-notes` for every repository operation.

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
4. Draft the main post (`posts/YYYY-MM-DD_<slug>.md`) as **one cohesive, single-pass narrative essay** following the Narrative & Tutor Principles below—do **not** paste raw turn-by-turn chat logs into the main post body.
5. Archive the **full visible user-AI dialogue** in a separate companion Markdown file under `posts/resources/` (`posts/resources/YYYY-MM-DD_<slug>-transcript.md`) and link to it from the main post (see Companion Transcript File).
6. Add inline visuals where they clarify a mechanism, architecture, or failure loop better than prose alone (see Visual Explanations).
7. Run the self-audit and the `sb-notes` quality pass on both the main post and the companion transcript before reporting.

## Narrative and Tutor Principles

Write the main post as if a sharp, candid technical tutor is walking a reader through the entire inquiry from first intuition to final judgment—never as a stitched-together chat dump followed by a repetitive summary, and never as a dry encyclopedia entry.

- **Single-pass causal arc**:
  - Open with a thesis-driven title (`主标题：副标题点明核心矛盾或核心结论`) and a crisp 1–2 paragraph introduction that frames the starting question, tension, or turning point immediately.
  - Organize sections sequentially along the reasoning chain (`## 一、...`, `## 二、...`, ...) so each chapter motivates the next: starting intuition or problem -> mechanism and concrete evidence -> obstacle, counterexample, or failure -> deeper diagnosis and tradeoffs -> reusable engineering principles.
  - Use natural causal transitions ("按理说……但现实恰恰相反", "再往深追一步……", "到这里看似完美，直到实测撞上……") instead of disconnected catalog headings.
- **Tutor voice over encyclopedia tone**:
  - Explain *why* a mechanism works or breaks before naming abstractions or jargon.
  - Let concrete cases, real failures, source locations, numbers, and counterexamples carry the explanation rather than stacking abstract bullet lists.
  - Cut all conversational scaffolding and filler (greetings, meta-remarks like "目前仍在讨论阶段", "问得好", "顺手问一句", or restated points that already appeared earlier).
- **Weave evidence inline**:
  - Place external papers, issues, docs, code findings, and prior notes directly where they prove, challenge, or sharpen the current point, rather than hoarding all references into a disconnected middle section.
  - Be explicit about epistemic status: distinguish verified primary-source facts, hands-on measurements, and tentative inferences or custom adaptations.
- **Zero loss of user-originated substance (Fidelity Checklist)**:
  - Removing chat repetition must never drop substantive information from the conversation. Preserve every concrete element contributed or surfaced during the discussion:
    - the user's initial hypothesis, goals, constraints, and real-world project context;
    - concrete numbers, benchmarks, bugs found, failure root causes, and workarounds;
    - the user's follow-up skepticism, pushback, taste/preferences, and course corrections;
    - explicit decisions made and open questions left unresolved.
  - Preserve the user's actual voice and stance: use first-person `我` for the user's own intuitions, experiences, projects, and decisions, and neutral phrasing (e.g., "源码审查中发现", "对照文档可见") for jointly investigated research or code-audit findings so you neither falsely claim AI-surfaced findings as manual work nor break flow with meta-chatter like "AI 帮我查到".
- **Compact closing synthesis and references**:
  - Close with a short synthesis section (`## <N>、总结与可复用的经验` or equivalent) distilling 3–6 actionable, non-redundant takeaways—do not re-narrate earlier chapters paragraph by paragraph.
  - Nest `### 关联笔记` (root-relative `.md` links with one-line relevance notes) and `### 参考资料` (compact, grouped external links) directly under the closing synthesis chapter to keep the top-level outline focused on the narrative arc (use top-level `##` only when a short note has no closing synthesis chapter).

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

## Visual Explanations

- Add diagrams or illustrations **inline at the narrative point** where a visual makes an architecture, causal loop, tradeoff, or state transition materially clearer than prose, a compact table, or a formula.
- Prefer lightweight options in order:
  1. Fenced `mermaid` blocks (rendered natively to SVG by `sb`) using standard diagram types (`flowchart`, `sequenceDiagram`, `stateDiagram-v2`, etc.); quote labels containing parentheses or special punctuation, and avoid HTML tags inside labels.
  2. Clean self-contained `.svg` diagrams (solid white background for light/dark theme compatibility) or generated images using an available image-generation tool.
- Inspect generated or hand-drawn images before archiving to catch unreadable labels or broken layout. Store binary/media assets under `posts/resources/` and track them with `git annex add` via `sb-notes`.
- When refactoring an existing post that already embeds valid local images in `posts/resources/`, inspect each image first so you place it where its content naturally converges (avoiding forward-reference spoilers), avoid duplicating an infographic's contents in an adjacent table, and never drop or orphan existing valid assets.
- Keep formulas and essential technical facts in Markdown prose even when illustrated; never leave broken image placeholders.

## Appending and Refactoring Existing Posts

- **Appending**: Keep existing frontmatter, refresh `updated` in both the main post and its companion transcript, add a clearly titled continuation section to the main post matching its cohesive narrative voice, and append the new visible turns under `## 追加对话（YYYY-MM-DD）` in `posts/resources/YYYY-MM-DD_<slug>-transcript.md` (creating the companion file and top link if not yet present).
- **Refactoring an old dialogue-log post**:
  - Read the entire source note carefully first so no user observation, technical detail, bug, link, or attachment is missed.
  - Extract the original visible dialogue section(s)—including any addendum dialogue sections—into `posts/resources/YYYY-MM-DD_<slug>-transcript.md` with clean frontmatter, heading hierarchy, and backlink, and add the top link right under the main post's H1.
  - Keep the original `date`, refresh `updated`, and update `title`/`summary` if sharpening them improves clarity without changing the post's topic.
  - Preserve every valid local link and existing `posts/resources/` asset, and verify none were dropped.

## Quality Self-Audit and Final Report

Before reporting completion:

1. Run the full `sb-notes` quality pass on **both** the main post and the companion transcript (`sb read --fields path,meta`, bidirectional root-relative links verified on disk, no Obsidian wikilinks or `file://` URLs, math `$` delimiters checked so currency/variable signs do not accidentally trigger math mode, companion `.md` confirmed in ordinary Git rather than `git-annex`, `git annex` status verified for binary assets, and `git status --short`).
2. Check the finished main post against three tests:
   - **No repetition**: Does the note read cleanly in one pass without saying the same thing twice?
   - **No information loss**: Are all user intuitions, real-world details, skepticism/pushback, bugs/findings, decisions, and verified references intact, with the full verbatim dialogue preserved in the companion transcript?
   - **Tutor flow**: Does every section motivate the next through concrete reasoning rather than reading like a static encyclopedia?
3. For sensitive personal topics, keep wording grounded, non-dramatic, and user-controlled; obey requests to omit or revise personal material.
4. Report the changed file paths (main post and companion transcript), whether they were created or updated, title/tags used, checks run via `sb-notes`, and any open questions or follow-ups.
