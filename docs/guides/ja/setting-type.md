---
title: 文字の組み方
section: how-to
order: 1
description: 太さの選び方、漢字に使う代わりのフォント、ブラウザーに太字を作らせない指定です。
---

Microma JP は横長の見出し用書体です。長い文章より、名前やラベルのような短い行に向いています。

## 漢字など、この書体にない文字

欧文、数字、ひらがな、カタカナ、日本語の句読点を収録しています。漢字のために、後ろに日本語のフォントを指定してください。次の例は、読む人の端末にあるフォントを使います。

```html
<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Microma JP with a font for kanji</title>
    <link rel="stylesheet" href="./index.css">
    <style>
      .departure {
        font-family: "Microma JP", "Hiragino Kaku Gothic ProN", "Yu Gothic", sans-serif;
        font-synthesis: none;
        font-size: 2rem;
      }
      h1.departure { font-weight: 700; }
      p.departure { font-weight: 400; }
    </style>
  </head>
  <body>
    <h1 class="departure" lang="ja">HOKUTO ほくと</h1>
    <p class="departure" lang="ja">東京から さっぽろへ</p>
  </body>
</html>
```

## 2つの太さ

標準は `400`、太字は `700` です。どちらも同じフォント名です。`font-synthesis: none` を指定すると、ブラウザーが斜体やほかの太さを自動で作るのを防げます。

## 最初の見出しの読み込み

画面で最初に見える見出しが太字なら、[自分のサーバーから配る例](html-and-cdn.md)のように、そのファイルだけを先に読み込めます。アドレスは、バンドラーが付け足す部分も含めて、スタイルシートと同じにしてください。
