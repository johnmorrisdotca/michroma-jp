---
title: TypeScript
section: how-to
order: 6
description: スタイルシートの読み込みには型定義があり、JSON ファイルは型の付いたまま読み込めます。
---

パッケージ名そのもの、`index.css`、`400.css`、`700.css` には型定義があります。TypeScript のモジュール解決を `bundler` にして `noUncheckedSideEffectImports` を使っても、CSS 用の宣言を自分で書く必要はありません。JSON ファイルを読み込むには `resolveJsonModule` を指定します。

```ts no-check
import "@johnmorrisdotca/michroma-jp";
import metadata from "@johnmorrisdotca/michroma-jp/metadata.json" with { type: "json" };

export type Weight = 400 | 700;

/** The canvas or CSS `font` shorthand for Microma JP at a size in pixels. */
export const microma = (size: number, weight: Weight = 400): string => `${weight} ${size}px "${metadata.family}"`;
```
