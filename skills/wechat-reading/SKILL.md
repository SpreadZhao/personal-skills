---
name: wechat-reading
description: Archive WeChat public account (`mp.weixin.qq.com`) articles into annotated reading notes under `readings/wechat/` in an `sb` notes repository. Coordinates `wechat-article-fetcher` and `sb-notes` to preserve the original article text, annex local images, add inline understanding callouts, and link external references and related notes.
---

# WeChat Reading

## Overview

Coordinate `wechat-article-fetcher` (fetching raw Markdown and local images) and `sb-notes` (repository layout, YAML schema, links, `git-annex`, lookup, and validation). Do not reimplement either skill here.

The output is an **annotated archive**, not a summary-only note: the article's original正文 must be preserved in full unless fetching itself failed to obtain readable article text.

## Workflow

1. Load `wechat-article-fetcher` and `sb-notes`. Check `git status --short` in the target notes repository before editing.
2. Fetch the WeChat article into a temporary directory outside the repository (for example `/tmp/wechat_fetch_<id>/`) using `wechat-article-fetcher`.
3. Read the fetched Markdown completely. Verify that real article正文 was extracted—not a verification/CAPTCHA page, stub, or broken scrape. If extraction failed, retry with appropriate fetcher options or report the blocker instead of writing a summary-only note.
4. Use `sb-notes` to search related repository notes (`posts/`, `readings/`, `topics/`) and check primary external sources when the article makes technical, factual, or timely claims.
5. Create or update one reading note at `readings/wechat/YYYY-MM-DD_<slug>.md` (`kind: reading`, `origin: annotated`). Do not create a separate raw-article copy.
6. Copy useful article images into `readings/wechat/resources/` with deterministic names such as `wechat_<article-id>_image01.png`, track them with `git annex add`, and rewrite all image embeds to root-relative Markdown: `![caption](/readings/wechat/resources/wechat_<article-id>_image01.png)`.
7. Preserve the original正文 with inline `我的理解` callouts, then append `## 关联笔记`, `## 外部参考`, and personal takeaways (`## 留给自己的判断` or similar) after the article body when material.
8. Remove the temporary fetch directory and run the quality pass below plus `sb-notes` checks.

## Original Article Preservation

- Keep the original section order, paragraphs, examples, named entities, timelines, numbers, tables, captions, caveats, and conclusions close to the fetched wording. A paraphrase or outline never satisfies this rule.
- Clean only spacing, broken Markdown, duplicated title/author chrome, QR codes, account promotion blocks, share/star prompts, and unrelated recommendation lists. When unsure whether a paragraph belongs to the article, keep it.
- Convert bold section titles to real Markdown headings (`##` / `###`) when it improves readability without changing meaning.
- Skip decorative or promo-only images; preserve informative figures and captions.

## Note Structure

```markdown
---
title: "Article or Topic Title"
date: YYYY-MM-DD
updated: YYYY-MM-DD
kind: reading
origin: annotated
tags:
  - ai
summary: "One or two sentences summarizing the article and key annotations."
---

参考：

- 原文：[Article Title](https://mp.weixin.qq.com/s/...)
- 作者：<Public Account / Author>

# Article or Topic Title
```

- Place high-signal commentary right after the relevant article section using `sb`'s GFM alert syntax with a custom title:

```markdown
> [!NOTE]
> <span class="markdown-alert-title">我的理解</span>
>
> Concise explanation, fact-check, or connection to active projects and prior notes.
```

- Prefer a few sharp callouts over commenting after every paragraph. Never let commentary replace the original text.
- Keep the author's claims, external verification, and your own judgment clearly separated. Do not silently rewrite the author's position based on external sources.
- Cite prior vault notes with root-relative Markdown links (`[Title](/posts/example.md)`) and minimal excerpts. Do not modify related notes unless explicitly asked.

## Quality Pass

In addition to `sb-notes` checks:

1. Compare the final note's headings and distinctive body paragraphs against the fetched temp file to confirm full正文 preservation. Treat summary-only output as a failure and revise before finishing.
2. Verify no remote WeChat image URLs or temporary paths remain:
   ```sh
   rg -n "mmbiz\.qpic\.cn|!\[[^]]*\]\(https?://|/tmp/" <file>
   ```
3. Confirm the number of embedded local images matches the images copied and added via `git annex add` under `readings/wechat/resources/`.
4. Verify external URLs and repository links are valid, temp files are removed, and `git status --short` shows only intended files.
