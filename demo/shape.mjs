// Sets lines of text from the builder's data the way a browser sets them with this font: the joined kana, the fi and fl ligatures,
// the kerning pairs and the combining marks on their anchors. Positions are in font units, y downward, from the line's baseline.
const at = (map, a, b) => map[`${a} ${b}`];

function join(ids, map) {
  const out = [];
  for (const id of ids) {
    const previous = out[out.length - 1];
    const joined = typeof previous === "number" && typeof id === "number" ? at(map, previous, id) : undefined;
    if (joined === undefined) out.push(id);
    else out[out.length - 1] = joined;
  }
  return out;
}

/**
 * One line, set. `spacing` and `wordSpacing` are in thousandths of an em, as the controls hold them. Like a browser, letter
 * spacing turns the ligatures off. A character the font does not have is left out and listed in `missing`.
 */
export function setLine(data, weight, line, { spacing = 0, wordSpacing = 0, kerning = true } = {}) {
  const font = data.weights[weight];
  const em = data.unitsPerEm / 1000;
  const missing = [];
  let ids = [];
  for (const char of line.normalize("NFC")) {
    const id = data.cmap[char.codePointAt(0)];
    if (id === undefined) missing.push(char);
    else ids.push(id);
  }
  ids = join(ids, font.joins);
  if (spacing === 0) ids = join(ids, font.liga);
  const space = data.cmap[32];
  const placed = [];
  let x = 0;
  let base = null;
  for (const id of ids) {
    const glyph = font.glyphs[id];
    const mark = font.marks[id];
    const anchor = mark && base && font.bases[base.id]?.[mark[0]];
    if (anchor) {
      placed.push({ id, x: base.x + anchor[0] - mark[1], y: mark[2] - anchor[1] });
      continue;
    }
    if (kerning && base) {
      const kern = at(font.kern, base.id, id) ?? 0;
      x += kern;
    }
    base = { id, x };
    placed.push({ id, x, y: 0 });
    x += glyph[0] + spacing * em + (id === space ? wordSpacing * em : 0);
  }
  return { glyphs: placed, width: placed.length ? x - spacing * em : 0, missing };
}
