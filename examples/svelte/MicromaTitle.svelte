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
