---
title: How it is made
section: explanation
order: 2
description: The two source fonts and what the build does to them.
---

Microma JP combines two fonts that are under the SIL Open Font License 1.1. [NOTICE.md](../../NOTICE.md) is the record.

## Latin letters

The Latin letters are [Michroma](https://github.com/google/fonts/tree/ba5b6e57f9ba58c967fbe54dafb5eaa12fcc77c9/ofl/michroma)'s. The build draws a capital ẞ from ß and B, and uses Michroma's grave accent in twelve double-grave letters.

## Kana

The kana and Japanese punctuation are adapted from [M PLUS 2](https://github.com/google/fonts/tree/ba5b6e57f9ba58c967fbe54dafb5eaa12fcc77c9/ofl/mplus2), from weight 425 for Regular and 725 for Bold. The build changes their proportions, stroke endings, spacing and the placement of voicing marks. Several kana take curves from Michroma's lowercase letters.

## Building it

The font is built by scripts, never edited by hand. [Contributing](../../CONTRIBUTING.md) has the commands.
