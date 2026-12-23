---
title: TypeScript
section: how-to
order: 6
description: The stylesheet imports have type declarations, and the JSON files can be imported with their shapes.
---

The root, `index.css`, `400.css` and `700.css` exports have type declarations. With TypeScript's `bundler` module resolution and `noUncheckedSideEffectImports`, no wildcard CSS declaration is needed. Set `resolveJsonModule` to import the JSON files.

```ts no-check
import "@johnmorrisdotca/michroma-jp";
import metadata from "@johnmorrisdotca/michroma-jp/metadata.json" with { type: "json" };

export type Weight = 400 | 700;

/** The canvas or CSS `font` shorthand for Microma JP at a size in pixels. */
export const microma = (size: number, weight: Weight = 400): string => `${weight} ${size}px "${metadata.family}"`;
```
