---
name: sb-notes
description: Read, search, create, update, and validate notes in an `sb` (CommonMark + YAML + git-annex) knowledge base such as `study-notes`. Use when managing notes under `posts/`, `readings/`, or `topics/`, querying existing notes with `sb read`, fixing frontmatter or links, or handling `resources/` attachments.
---

# sb Notes

## Scope and Safety

- Work in the notes repository identified by the user's request or active workspace context. Resolve an ambiguous destination before writing; never write notes or temporary artifacts into the skill source directory.
- Check `git status --short` before editing and preserve unrelated user changes.
- Keep notes in ordinary Git and binary/media attachments under `resources/` in `git-annex`.

## Repository Layout

| Directory | Purpose | Naming and Resources |
| --- | --- | --- |
| `posts/` | Personal originals (diaries, tech essays, debugging notes, Q&A) | Flat `YYYY-MM-DD_<slug>.md`; assets in `posts/resources/` (or a per-post subfolder for multi-image posts) |
| `readings/<category>/` | External inputs and annotated readings (for example `wechat/`, `web/`) | `YYYY-MM-DD_<slug>.md`; assets in `readings/<category>/resources/` |
| `topics/<slug>/` | Focused single-level topics (books, courses, projects, problem sets, source studies) | Follow the topic's `README.md` and existing naming; assets in `topics/<slug>/resources/` |
| `_archive/` | Cold archive | Skip by default during lookup unless the user explicitly asks to search it |

Use lowercase hyphen-case English slugs when natural (`YYYY-MM-DD_slug.md`). Do not create future-dated notes unless explicitly requested; use the local date (`date +%F`) for "today".

## Frontmatter Schema

Every note uses this base YAML schema:

```yaml
---
title: "Human Readable Title"
date: YYYY-MM-DD
updated: YYYY-MM-DD
kind: post # post | reading | topic | index
origin: human # human | co-authored | annotated | clip | ai-generated
tags:
  - topic
summary: "One or two informative sentences summarizing the note."
---
```

- Set `updated` equal to `date` on creation and refresh `updated` when editing an existing note.
- Reuse existing tags from nearby notes when reasonable (flat tags or slash tags such as `android/activity`, `diary/work`, without `#`).
- Keep `summary` concrete and searchable; avoid generic labels like "daily note".
- Add `star: true` only when the user explicitly asks to star, favorite, pin, or highlight a post (used by `/POSTS.md`). Omit `star` otherwise.
- Topic notes may add flat top-level extension fields defined by that topic (for example `num`, `difficulty`, `pass`, `source` in `topics/leetcode/`).

## sb CommonMark Conventions

`sb` renders CommonMark with `pulldown-cmark`. Do not use Obsidian wikilinks (`[[...]]`) or Obsidian embeds (`![[...]]`).

- **Internal links**: start from the repository root `/`, keep `.md`, and percent-encode spaces (`%20`), for example `[View Flow](/posts/2024-02-08_view-create-flow.md)`. Reuse existing HTML block anchors when referencing a block, for example `[Source](#44ccf1)`.
- **Images**: embed with root-relative Markdown syntax, for example `![Architecture](/posts/resources/diagram.png)`. `sb` provides click-to-zoom lightbox display; use plain HTML `<img>` (with `align-center` or `align-right` classes if needed) only when explicit layout control is required.
- **Alerts**: use GFM alerts (`> [!NOTE]`, `TIP`, `IMPORTANT`, `WARNING`, `CAUTION`). Put custom titles on the first line inside `<span class="markdown-alert-title">...</span>`. Do not nest or stack adjacent alerts.
- **Math and diagrams**: use `$...$` for inline math and standalone `$$` lines for display math (never `\(...\)` or `\[...\]`). Fenced `mermaid` blocks render natively to SVG in `sb`.
- **Body**: start with one H1. Match the user's language (Chinese prose by default for Chinese notes; keep code, commands, paths, and proper nouns literal).

## Existing-Note Lookup

`sb read` accepts a single file or directory path per invocation. If `sb` is not on `PATH`, run it through the repository's Nix environment (`direnv exec . sb ...` or `nix develop -c sb ...`).

1. Inspect metadata first rather than dumping whole notes (filtering out `resources/` helpers):
   ```sh
   sb read --fields path,meta posts | jq -c 'select((.path | contains("/resources/") | not) and .meta.title != null) | {path, title: .meta.title, tags: .meta.tags, summary: .meta.summary}'
   ```
2. Search body text with `rg` over specific directories (`posts/`, `readings/`, `topics/`), skipping `_archive/` unless requested.
3. Respect directory and `origin` boundaries: query `posts/` (`human` / `co-authored`) for personal views or experiences, `readings/` for external articles, and `topics/` for structured studies.
4. Do not modify related notes unless the user explicitly asks to update them.

## Resource Handling

- Store binary and media attachments under the owning section's `resources/` directory (`posts/resources/`, `readings/<category>/resources/`, or `topics/<slug>/resources/`).
- Ask before copying files from outside the repository unless the user explicitly requested archiving or embedding them.
- Track added or updated attachments with `git annex add <path>`. Never add `.md` files to `git-annex`.

## Create or Update

- Prefer updating an existing note when the user asks to append, revise, or continue, or when a same-day note already covers the same topic. Preserve existing frontmatter (refreshing `updated`) and tone unless cleanup is requested.
- Prefer creating a new distinct slug when the topic is separate. Never silently overwrite unrelated content.

## Quality Pass

Before reporting completion:

1. From the repository root, validate frontmatter parsing and required base keys with `sb read`:
   ```sh
   sb read --fields path,meta <repo-relative-file>
   ```
   Confirm `meta` is non-null and includes `title`, `date`, `updated`, `kind`, `origin`, `tags`, and `summary`.
2. Confirm no Obsidian `[[...]]` or `![[...]]` syntax was introduced and that every local link and image path starts with `/` and points to an existing file.
3. Confirm new attachments under `resources/` were added with `git annex add` (annexed files become symlinks into `.git/annex/objects/`).
4. Confirm math delimiters (`$` / `$$`) are paired when formulas are present.
5. Check `git status --short` and report the changed paths plus any open questions.
