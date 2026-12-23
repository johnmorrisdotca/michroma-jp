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
