import { mount } from "svelte";
import MicromaTitle from "./MicromaTitle.svelte";

mount(MicromaTitle, { target: document.getElementById("app"), props: { title: "HORIZON", kana: "ホライズン" } });
