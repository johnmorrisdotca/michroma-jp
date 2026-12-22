// Run in a scratch directory with npm install --ignore-scripts @johnmorrisdotca/uchusen-rockets@0.43.0
// Redirect stdout into examples/kaminari.js. Only the source kit is needed to regenerate the model.
import { conceptHull } from "@johnmorrisdotca/uchusen-rockets";
import { MATERIALS } from "./node_modules/@johnmorrisdotca/uchusen-rockets/dist/model/materials.js";
import { SHIP_02_SLOTS } from "./node_modules/@johnmorrisdotca/uchusen-rockets/dist/model/fleet/ship-02/index.js";
import { readFileSync } from "node:fs";
import assert from "node:assert/strict";

const tank = conceptHull("goldman")[0].pieces();
assert.deepEqual(tank,SHIP_02_SLOTS.find(s => s.slot === "tank-1").pieces());
const model = [];
for (const { slot, at, pieces } of SHIP_02_SLOTS) {
  if (slot === "reactor-inside") break;
  if (slot === "radiators-stowed") continue;
  const detail = slot === "tank-1";
  const items = [];
  for (const p of pieces()) {
    if (p.only === "svg" || p.kind === "lines") continue;
    const lathe = p.kind === "lathe";
    const d = lathe ? p.profile : p.outline;
    const span = i => Math.max(...d.map(v=>v[i]))-Math.min(...d.map(v=>v[i]));
    // When the whole 1,820 m ship is visible omit the smallest fittings.
    if (!detail && Math.max(span(0)*(lathe?2:1),span(1),p.thickness||0)<35) continue;
    const colour = MATERIALS[p.material].color;
    if (lathe) items.push([colour,detail?p.segs:Math.min(18,p.segs),p.at,d]);
    else {
      const {o,u,v,w} = p.frame;
      items.push([colour,0,o,u,v,w,p.thickness,d]);
    }
  }
  console.error(slot,items.length);
  model.push([slot,at,items]);
}
console.log("/* Uchusen Rockets 0.43.0, original Kaminari. Generated with scripts/kaminari.mjs.\n"+
  readFileSync("node_modules/@johnmorrisdotca/uchusen-rockets/LICENSE","utf8")+"*/");
console.log("const kaminari = [");
for (const slot of model) console.log(JSON.stringify(slot,(_,v)=>typeof v==="number" ? +v.toFixed(4) : v)+",");
console.log("];");
