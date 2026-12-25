---
title: Use it on a computer
section: how-to
order: 2
description: Install the two TTF files and choose Microma JP in your app.
---

1. Download [the ZIP of the latest release](https://github.com/johnmorrisdotca/michroma-jp/releases/latest), or the two TTF files from the [demo](https://johnmorrisdotca.github.io/michroma-jp/#downloads).
2. Open `MicromaJP-Regular.ttf` and `MicromaJP-Bold.ttf` and choose Install. Install both.
3. In your app's font menu, choose **Microma JP**, then Regular or Bold.

If the app was open while you installed, close it and open it again.

## Linux

Open a terminal in the folder with the two files and run:

```sh
mkdir -p ~/.local/share/fonts
cp MicromaJP-*.ttf ~/.local/share/fonts/
fc-cache -f
```

`fc-list | grep MicromaJP` lists both files when they are installed.
