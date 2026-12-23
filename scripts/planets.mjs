// Run in a scratch directory with npm install --ignore-scripts @johnmorrisdotca/wakusei-planets@1.5.0 wakusei-cassini@npm:@johnmorrisdotca/wakusei-planets@0.16.0
// 0.16.0 is the last release whose Jupiter is NASA's full cylindrical map.
// Redirect stdout into examples/planets.js. The order matches the planet buttons in examples/fleet.js.
import { readFileSync } from "node:fs";

console.log(`/* Planet maps from Wakusei Planets 1.5.0 (Jupiter from 0.16.0), generated with scripts/planets.mjs. Not under the font's OFL licence.
Jupiter: NASA/JPL/Space Science Institute, public domain (Cassini, PIA07782, https://commons.wikimedia.org/wiki/File:Jupiter_Cylindrical_Map_-_Dec_2000_PIA07782.jpg).
Mars: NASA / Jet Propulsion Lab / USGS, public domain.
Neptune: Solar System Scope (https://www.solarsystemscope.com/textures/), CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/).
The maps are resized and, for Mars, colour graded. NOTICE.md in Wakusei Planets records the changes. */`);
console.log("const planets = [");
for (const [from, body] of [["wakusei-cassini", "jupiter"], ["@johnmorrisdotca/wakusei-planets", "mars"], ["@johnmorrisdotca/wakusei-planets", "neptune"]]) {
  const map = readFileSync(`node_modules/${from}/dist/textures/${body}-1024.webp`);
  console.log(`"data:image/webp;base64,${map.toString("base64")}",`);
}
console.log("];");
