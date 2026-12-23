---
title: Frameworks
section: how-to
order: 5
description: Use Microma JP in React, Vue, Svelte and Angular.
---

There is no component to install. Import the stylesheet once and name the family in your styles.

```sh
npm install @johnmorrisdotca/michroma-jp
```

## React

```jsx no-check
import "@johnmorrisdotca/michroma-jp";
import { createRoot } from "react-dom/client";

function Title({ children, kana }) {
  return (
    <>
      <h1 style={{ fontFamily: "'Microma JP', sans-serif", fontWeight: 700 }}>{children}</h1>
      <p style={{ fontFamily: "'Microma JP', sans-serif", fontWeight: 400 }}>{kana}</p>
    </>
  );
}

createRoot(document.getElementById("app")).render(<Title kana="ホライズン">HORIZON</Title>);
```

## Vue

```vue
<script setup>
import "@johnmorrisdotca/michroma-jp";

defineProps({ title: String, kana: String });
</script>

<template>
  <h1>{{ title }}</h1>
  <p>{{ kana }}</p>
</template>

<style scoped>
h1,
p {
  font-family: "Microma JP", sans-serif;
  font-synthesis: none;
}

h1 {
  font-weight: 700;
}
</style>
```

```js no-check
import { createApp } from "vue";
import MicromaTitle from "./MicromaTitle.vue";

createApp(MicromaTitle, { title: "HORIZON", kana: "ホライズン" }).mount("#app");
```

## Svelte

```svelte
<script>
  import "@johnmorrisdotca/michroma-jp";

  let { title, kana } = $props();
</script>

<h1>{title}</h1>
<p>{kana}</p>

<style>
  h1,
  p {
    font-family: "Microma JP", sans-serif;
    font-synthesis: none;
  }

  h1 {
    font-weight: 700;
  }
</style>
```

```js no-check
import { mount } from "svelte";
import MicromaTitle from "./MicromaTitle.svelte";

mount(MicromaTitle, { target: document.getElementById("app"), props: { title: "HORIZON", kana: "ホライズン" } });
```

## Angular

Add the stylesheet to your global styles.

```css
@import "@johnmorrisdotca/michroma-jp/index.css";
```

Then name the family in a component.

```ts no-check
import "@angular/compiler";
import { Component } from "@angular/core";
import { bootstrapApplication } from "@angular/platform-browser";

@Component({
  selector: "app-title",
  template: `<h1>HORIZON</h1><p>ホライズン</p>`,
  styles: `
    h1, p { font-family: "Microma JP", sans-serif; font-synthesis: none; }
    h1 { font-weight: 700; }
  `,
})
class TitleComponent {}

bootstrapApplication(TitleComponent);
```

The test builds this Angular example with esbuild and Angular's in-browser compiler, not with the Angular CLI.
