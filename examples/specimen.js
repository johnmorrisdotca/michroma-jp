const byId = id => document.getElementById(id);
const missions = [
  ["AKATSUKI", "あかつき", "Venus climate orbiter", "#ffe3a4", "#fc8150", "#a03022"],
  ["KAGUYA", "かぐや", "Lunar orbiter", "#ffffef", "#afc2d0", "#485f77"],
  ["HAYABUSA", "はやぶさ", "Asteroid explorer", "#c0ffe9", "#48b2a0", "#155568"],
];
let slide = 0;
function move(step) {
  slide = (slide + step + missions.length) % missions.length;
  const [name, kana, mission, sun, lit, dusk] = missions[slide];
  byId("name").textContent = name;
  byId("kana").textContent = kana;
  byId("mission").textContent = mission;
  byId("counter").textContent = "0" + (slide + 1) + " / 03";
  const sky = byId("sky").style;
  sky.setProperty("--sun", sun);
  sky.setProperty("--lit", lit);
  sky.setProperty("--dusk", dusk);
}
byId("prev").onclick = () => move(-1);
byId("next").onclick = () => move(1);
for (let i = 1; i <= 125; i++) {
  const star = document.createElementNS("http://www.w3.org/2000/svg", "circle");
  star.setAttribute("cx", (Math.sin(i * 12.7) * 0.5 + 0.5) * 740);
  star.setAttribute("cy", (Math.cos(i * 37.1) * 0.5 + 0.5) * 600);
  star.setAttribute("r", i % 5 === 0 ? 1.3 : 0.8);
  star.setAttribute("opacity", (i % 7 + 1) * 0.09);
  byId("stars").append(star);
}

const preview = byId("preview");
const sample = byId("sample");
const custom = byId("custom");
const size = byId("size");
const tracking = byId("tracking");
function render() {
  const px = size.value + "px";
  const em = tracking.value / 100 + "em";
  preview.style.setProperty("--size", px);
  preview.style.setProperty("--spacing", em);
  document.querySelector('output[for="size"]').value = px;
  document.querySelector('output[for="tracking"]').value = em;
  for (const line of preview.querySelectorAll("p")) line.textContent = custom.value || sample.value;
}
function reset() {
  sample.selectedIndex = 0;
  custom.value = sample.value;
  size.value = window.innerWidth < 680 ? 26 : 54;
  tracking.value = 0;
  preview.classList.remove("dark");
  byId("contrast").setAttribute("aria-pressed", "false");
  render();
}
sample.onchange = () => { custom.value = sample.value; render(); };
custom.oninput = size.oninput = tracking.oninput = render;
byId("contrast").onclick = () => {
  byId("contrast").setAttribute("aria-pressed", preview.classList.toggle("dark"));
};
byId("reset").onclick = reset;
reset();

const jst = new Intl.DateTimeFormat("en-GB", {timeZone: "Asia/Tokyo", timeStyle: "medium"});
function tick() { byId("time").textContent = jst.format(new Date()); }
tick();
setInterval(tick, 1000);
for (const button of document.querySelectorAll(".snippet button")) {
  button.onclick = async () => {
    const code = button.nextElementSibling;
    try {
      await navigator.clipboard.writeText(code.textContent);
      button.textContent = "Copied";
    } catch {
      const selection = window.getSelection();
      selection.selectAllChildren(code);
      button.textContent = "Selected";
    }
    setTimeout(() => { button.textContent = "Copy"; }, 1800);
  };
}
