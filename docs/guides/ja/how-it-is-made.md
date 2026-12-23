---
title: 作り方
section: explanation
order: 2
description: もとになる2つの書体と、ビルドで加える変更です。
---

Microma JP は、SIL Open Font License 1.1 で公開されている2つの書体を組み合わせたものです。出典は [NOTICE.md](../../../NOTICE.md) に記録しています。

## 欧文

欧文は [Michroma](https://github.com/google/fonts/tree/ba5b6e57f9ba58c967fbe54dafb5eaa12fcc77c9/ofl/michroma) の字形です。大文字の ẞ は ß と B をもとに作り、ダブルグレイヴが付く12文字には Michroma のグレイヴを使っています。

## かな

かなと日本語の句読点は、[M PLUS 2](https://github.com/google/fonts/tree/ba5b6e57f9ba58c967fbe54dafb5eaa12fcc77c9/ofl/mplus2) をもとに調整しています。標準には太さ425、太字には太さ725を使っています。縦横の比率、画の終わり、字間、濁点・半濁点の位置を変えています。一部の仮名には Michroma の欧文小文字の曲線を取り入れています。

## ビルド

フォントはスクリプトで作り、手では編集しません。コマンドは[開発ガイド](../../../CONTRIBUTING.md)にあります。
