// Run in a scratch directory with npm install --ignore-scripts @johnmorrisdotca/wakusei-planets@1.5.0
// Redirect stdout into examples/planets.js. The order matches the planet buttons in examples/fleet.js.
import { readFileSync } from "node:fs";

console.log(`/* Planet maps from Wakusei Planets 1.5.0, generated with scripts/planets.mjs. Not under the font's OFL licence.
Jupiter: This work is based on "Jupiter" (https://sketchfab.com/3d-models/jupiter-6380860bdb4247b98b30643615c3afab) by Nestaeric (https://sketchfab.com/Nestaeric) licensed under CC-BY-4.0 (http://creativecommons.org/licenses/by/4.0/)
Mars: NASA / Jet Propulsion Lab / USGS, public domain.
Neptune: Solar System Scope (https://www.solarsystemscope.com/textures/), CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/).
The maps are resized and, for Mars, colour graded. NOTICE.md in Wakusei Planets records the changes. */`);
console.log("const planets = [");
for (const body of ["jupiter", "mars", "neptune"]) {
  const map = readFileSync(`node_modules/@johnmorrisdotca/wakusei-planets/dist/textures/${body}-1024.webp`);
  console.log(`"data:image/webp;base64,${map.toString("base64")}",`);
}
console.log("];");
