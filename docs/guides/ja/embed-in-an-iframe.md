---
title: iframe で埋め込む
section: how-to
order: 7
description: iframe を1つ置くだけで、どのページにも Microma JP の文字を表示できます。スクリプトは要りません。
---

デモのサイトには、埋め込み用のページ `embed.html` があります。アドレスに書いた文字を表示するので、自分のページにフォントファイルやスクリプトは要りません。

```html
<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Microma JP in an iframe</title>
  </head>
  <body>
    <iframe
      src="https://johnmorrisdotca.github.io/michroma-jp/embed.html?text=HORIZON%20%E3%83%9B%E3%83%A9%E3%82%A4%E3%82%BA%E3%83%B3&weight=700&size=40&spacing=20&ink=101d29&paper=fffdf5"
      title="HORIZON, set in Microma JP"
      width="640"
      height="160"
      loading="lazy"
      style="border: 0"
    ></iframe>
  </body>
</html>
```

## アドレスに指定できること

| パラメーター | 指定すること |
|---|---|
| `text` | 表示する言葉 |
| `weight` | 標準は `400`、太字は `700` |
| `size` | 文字の大きさ（ピクセル）。8から400まで |
| `spacing` | 文字の間隔の追加分。文字の大きさの1000分の1の単位で、-50から500まで |
| `ink` | 文字の色。`#` を付けない6桁の16進数 |
| `paper` | 背景の色。書き方は同じ。指定しないと背景は透明 |
| `lang` | `en` か `ja`。文字の下のクレジットの言語 |

言葉は、ほかのアドレスと同じようにエンコードします。空白は `%20` です。言葉は500文字まで指定できます。

画面読み上げソフトが内容を伝えられるように、iframe には言葉を示す `title` を付けてください。
