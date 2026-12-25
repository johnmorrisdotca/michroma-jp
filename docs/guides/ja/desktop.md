---
title: パソコンで使う
section: how-to
order: 2
description: 2つの TTF ファイルをインストールして、アプリで Microma JP を選びます。
---

1. [最新リリースの ZIP](https://github.com/johnmorrisdotca/michroma-jp/releases/latest) か、[デモ](https://johnmorrisdotca.github.io/michroma-jp/?lang=ja#downloads)から2つの TTF ファイルをダウンロードします。
2. `MicromaJP-Regular.ttf` と `MicromaJP-Bold.ttf` を開いて、インストールを選びます。両方ともインストールしてください。
3. アプリのフォント一覧で **Microma JP** を選び、Regular（標準）か Bold（太字）を選びます。

インストール中にアプリを開いていた場合は、一度閉じて開き直してください。

## Linux

2 つのファイルがあるフォルダーでターミナルを開き、次のように入力します。

```sh
mkdir -p ~/.local/share/fonts
cp MicromaJP-*.ttf ~/.local/share/fonts/
fc-cache -f
```

`fc-list | grep MicromaJP` を実行して 2 つのファイルが表示されれば、インストールできています。
