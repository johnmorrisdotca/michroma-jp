# Microma JP examples / 使用例

[![Akatsuki and あかつき in Microma JP Bold and Regular](https://raw.githubusercontent.com/johnmorrisdotca/michroma-jp/v1.6.1/docs/specimen.png)](index.html)

[Download the examples with both weights](https://github.com/johnmorrisdotca/michroma-jp/releases/download/v1.6.1/Microma-JP-1.6.1.zip). Extract the ZIP and open `examples/index.html` in a browser. The demo runs offline. Use the arrows to change missions, type a name into the tester or compare the marks in ばぱ and バパ. The boarding pass uses Bold for airport codes, and the live Tokyo clock uses Regular for digits.

ZIP を展開し、`examples/index.html` をブラウザーで開いてください。オフラインで使えます。矢印で探査機の名前を切り替えたり、好きな文字を入力して太さや字間を比べたりできます。搭乗券と東京の時計も収録しています。

- [Type tester, boarding pass and clock](index.html) · [Styles](specimen.css) · [Controls](specimen.js)
- [3D lettering / 立体表示](fleet.html) · Rotate the original ISV Kaminari (SPX-207), isolate tank 01 or inspect its lettering. Compare Regular and Bold on maps of Jupiter, Mars and Neptune from Wakusei Planets ([credits](../NOTICE.md#3d-example)). Drag or use the arrow keys, then press Space to pause.
- [Original ship design](https://github.com/johnmorrisdotca/uchusen-rockets/blob/4a199a3a1908e0ecd648f4ba72e12168a4ac89cb/docs/fleet/ship-02.md) · The tank uses the complete geometry of the original design. The wide view leaves out small fittings. The name and kana are set in the local font. The newer Quiver design uses a different tank arrangement.
- [Minimal ship marking](ship.html) · A single HTML page with two lines of type
- [All 802 glyphs](https://github.com/johnmorrisdotca/michroma-jp/tree/v1.6.1/docs/characters) · [Bold](https://github.com/johnmorrisdotca/michroma-jp/tree/v1.6.1/docs/characters/bold)

The type tester uses SVG illustrations. The 3D example uses WebGL and draws the planets offline from the maps in `planets.js`. The type itself comes entirely from the two local font files, with system fallback for characters outside the family.

## Plain HTML / HTML で使う

Copy `index.css` and `fonts/` next to your page. Put the link in the document head.

```html
<link rel="stylesheet" href="./index.css">
<style>
  .flight {
    font: 700 clamp(2rem, 6vw, 5rem)/1.25 "Microma JP", sans-serif;
    font-synthesis: none;
  }
  .flight span { display: block; font-weight: 400; }
</style>
<h1 class="flight">HAYABUSA 2 <span lang="ja">はやぶさ2</span></h1>
```

## Vite and React / アプリで使う

Install the packaged release directly from GitHub. This works with npm without a registry listing.

```sh
npm install https://codeload.github.com/johnmorrisdotca/michroma-jp/tar.gz/refs/tags/v1.6.1
```

Import the CSS once in your application entry point.

```jsx
import "@johnmorrisdotca/michroma-jp";
import "./flight.css";

export function FlightLabel() {
  return (
    <h1 className="flight">
      AKATSUKI <span lang="ja">あかつき</span>
    </h1>
  );
}
```

In `flight.css`, use the `.flight` rules from the HTML example. In a Next.js App Router project, place the stylesheet imports in your root layout.

### One weight at a time / ウェイト別の読み込み

The default import registers both weights. When a project uses just one, choose one of these imports in place of the default.

```js
import "@johnmorrisdotca/michroma-jp/400.css";
```

```js
import "@johnmorrisdotca/michroma-jp/700.css";
```

## Japanese fallback / 漢字の表示

Microma JP covers kana and Japanese punctuation. For mixed text, specify a font for kanji. These fallbacks use fonts already installed on the reader’s device.

```css
.departure {
  font-family: "Microma JP", "Hiragino Kaku Gothic ProN", "Yu Gothic", sans-serif;
  font-weight: 400;
}
```

```html
<p class="departure" lang="ja">東京から さっぽろへ</p>
```

## Next.js App Router

In `app/layout.tsx`, import the stylesheet once. Use the family name in a CSS module or global stylesheet. This example uses Bold only.

```tsx
import "@johnmorrisdotca/michroma-jp/700.css";
import type { ReactNode } from "react";

export default function Layout({ children }: { children: ReactNode }) {
  return <html lang="ja"><body>{children}</body></html>;
}
```

## Tailwind CSS v4

Register the family in your CSS entry point.

```css
@import "tailwindcss";
@import "@johnmorrisdotca/michroma-jp/index.css";

@theme {
  --font-microma: "Microma JP", "Yu Gothic", sans-serif;
}
```

```html
<h1 class="font-microma font-bold">HORIZON</h1>
<p class="font-microma font-normal" lang="ja">ホライズン</p>
```

## Loading the first heading / 見出しの先読み

The Regular WOFF2 is 43,572 bytes. Bold is 36,444 bytes. Browsers load the faces used on the page. If the first visible heading uses Bold, you can preload that file in the document head. Match the URL in the CSS, including any asset path added by your bundler.

最初の見出しが太字なら Bold のみを先読みできます。CSS と同じ URL を指定してください。本文で漢字を使う場合は日本語フォントも指定します。

```html
<link rel="preload" href="./fonts/MicromaJP-Bold.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="./index.css">
```

## Distribution / 再配布

Keep the [Michroma](../OFL-Michroma.txt) and [M PLUS 2](../OFL-M-PLUS-2.txt) licence notices with copies of the fonts. See the [source credits](../NOTICE.md).
