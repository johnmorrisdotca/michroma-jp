import "@johnmorrisdotca/kazoku-ui/page-frame/define";
import { readChoice } from "./embed-code.mjs";

const choice = readChoice(location.search);
const asked = new URLSearchParams(location.search).get("lang") ?? navigator.language;
document.documentElement.lang = asked.toLowerCase().startsWith("ja") ? "ja" : "en";
const words = document.getElementById("words");
words.textContent = choice.text;
words.style.fontWeight = choice.weight;
words.style.fontSize = `${choice.size}px`;
words.style.letterSpacing = `${choice.spacing / 1000}em`;
if (choice.ink !== "") document.documentElement.style.setProperty("--ink", `#${choice.ink}`);
if (choice.paper !== "") document.body.style.background = `#${choice.paper}`;
