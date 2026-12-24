// Sets words as outlines and writes them as SVG, PNG or PDF. The demo and the builder share it, so a file is the same from both.
import { setLine } from "./shape.mjs";

const escape = (text) => text.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");

/** The words as outlines: every glyph placed, the box cut to the ink and the line boxes, with a margin of a quarter of the size. */
export function compose(data, state) {
  const scale = state.size / data.unitsPerEm;
  const font = data.weights[state.weight];
  const lines = state.text.split("\n").map((line) => setLine(data, state.weight, line, { spacing: state.spacing, wordSpacing: state.gap, kerning: state.kerning === "on" }));
  const widest = Math.max(0, ...lines.map((line) => line.width));
  const step = (state.lines / 100) * data.unitsPerEm;
  const share = { left: 0, center: 0.5, right: 1 }[state.align];
  const glyphs = [];
  let [left, right, top, bottom] = [0, widest, -data.unitsPerEm, data.unitsPerEm * 0.3];
  lines.forEach((line, index) => {
    const shift = (widest - line.width) * share;
    for (const { id, x, y } of line.glyphs) {
      const [, xMin, xMax, yMin, yMax, path] = font.glyphs[id];
      if (!path) continue;
      const place = { x: x + shift, y: y + index * step, path };
      glyphs.push(place);
      left = Math.min(left, place.x + xMin);
      right = Math.max(right, place.x + xMax);
      top = Math.min(top, place.y - yMax);
      bottom = Math.max(bottom, place.y - yMin);
    }
  });
  bottom = Math.max(bottom, (lines.length - 1) * step + data.unitsPerEm * 0.3);
  const margin = state.size / 4;
  const width = Math.ceil((right - left) * scale + margin * 2);
  const height = Math.ceil((bottom - top) * scale + margin * 2);
  return { glyphs, scale, width, height, x: margin - left * scale, y: margin - top * scale, ink: `#${state.color}`, paper: state.background === "none" ? null : `#${state.background}`, missing: [...new Set(lines.flatMap((line) => line.missing))] };
}

/** The drawing as an SVG with the words as its title. */
export function svg({ glyphs, scale, width, height, x, y, ink, paper }, words) {
  const round = (value) => Math.round(value * 100) / 100;
  const back = paper === null ? "" : `<rect width="100%" height="100%" fill="${paper}"/>`;
  const paths = glyphs.map((glyph) => `<path transform="translate(${round(glyph.x)} ${round(glyph.y)})" d="${glyph.path}"/>`).join("");
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${width}" height="${height}" viewBox="0 0 ${width} ${height}" role="img" aria-label="${escape(words.replace(/\n/g, " "))}"><title>${escape(words)}</title>${back}<g fill="${ink}" transform="translate(${round(x)} ${round(y)}) scale(${Math.round(scale * 100000) / 100000})">${paths}</g></svg>`;
}

/** The drawing as a PNG at two pixels to the CSS pixel, or null when it is past the size a browser can draw. */
export function png({ glyphs, scale, width, height, x, y, ink, paper }) {
  const canvas = Object.assign(document.createElement("canvas"), { width: width * 2, height: height * 2 });
  const context = canvas.getContext("2d");
  if (!context || Math.max(canvas.width, canvas.height) > 16384) return Promise.resolve(null);
  if (paper !== null) {
    context.fillStyle = paper;
    context.fillRect(0, 0, canvas.width, canvas.height);
  }
  context.fillStyle = ink;
  for (const glyph of glyphs) {
    context.setTransform(2 * scale, 0, 0, 2 * scale, 2 * (x + scale * glyph.x), 2 * (y + scale * glyph.y));
    context.fill(new Path2D(glyph.path));
  }
  return new Promise((done) => canvas.toBlob(done, "image/png"));
}

const numbers = (...values) => values.map((value) => Number(value.toFixed(6))).join(" ");

// PDF has no quadratic curve: each becomes the cubic that draws the same line.
function pdfPath(path) {
  const parts = path.match(/[MLHVQZ]|-?[\d.]+/g);
  const out = [];
  let [i, command, x, y, startX, startY] = [0, "", 0, 0, 0, 0];
  const next = () => Number(parts[i++]);
  while (i < parts.length) {
    if (/[A-Z]/.test(parts[i])) command = parts[i++];
    if (command === "Z") {
      out.push("h");
      [x, y] = [startX, startY];
    } else if (command === "Q") {
      const [cx, cy, endX, endY] = [next(), next(), next(), next()];
      out.push(`${numbers(x + ((cx - x) * 2) / 3, y + ((cy - y) * 2) / 3, endX + ((cx - endX) * 2) / 3, endY + ((cy - endY) * 2) / 3, endX, endY)} c`);
      [x, y] = [endX, endY];
    } else {
      if (command !== "V") x = next();
      if (command !== "H") y = next();
      out.push(`${numbers(x, y)} ${command === "M" ? "m" : "l"}`);
      if (command === "M") [startX, startY, command] = [x, y, "L"];
    }
  }
  return out.join("\n");
}

/** The drawing as a PDF of one page the size of the words, at 0.75 point to the CSS pixel, with the letters as outlines. */
export function pdf({ glyphs, scale, width, height, x, y, ink, paper }, words) {
  const colour = (hex) => `${numbers(...[1, 3, 5].map((at) => Number.parseInt(hex.slice(at, at + 2), 16) / 255))} rg`;
  const content = [
    `${numbers(0.75, 0, 0, -0.75, 0, height * 0.75)} cm`,
    ...(paper === null ? [] : [colour(paper), `${numbers(0, 0, width, height)} re f`]),
    colour(ink),
    ...glyphs.map((glyph) => `q ${numbers(scale, 0, 0, scale, x + scale * glyph.x, y + scale * glyph.y)} cm\n${pdfPath(glyph.path)}\nf Q`),
  ].join("\n");
  const title = Array.from({ length: words.length }, (_, at) => words.charCodeAt(at).toString(16).padStart(4, "0")).join("");
  const objects = [
    "<< /Type /Catalog /Pages 2 0 R >>",
    "<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
    `<< /Type /Page /Parent 2 0 R /MediaBox [0 0 ${numbers(width * 0.75, height * 0.75)}] /Resources << >> /Contents 4 0 R >>`,
    `<< /Length ${content.length} >>\nstream\n${content}\nendstream`,
    `<< /Title <FEFF${title}> >>`,
  ];
  let file = "%PDF-1.7\n";
  const table = objects.map((object, index) => {
    const at = String(file.length).padStart(10, "0");
    file += `${index + 1} 0 obj\n${object}\nendobj\n`;
    return `${at} 00000 n \n`;
  });
  const start = file.length;
  file += `xref\n0 ${objects.length + 1}\n0000000000 65535 f \n${table.join("")}trailer\n<< /Size ${objects.length + 1} /Root 1 0 R /Info 5 0 R >>\nstartxref\n${start}\n%%EOF\n`;
  return file;
}

/** Hands the drawing to the reader as a file. False when a PNG would be too large. */
export async function save(kind, drawing, weight, words) {
  const blob = kind === "png" ? await png(drawing) : kind === "pdf" ? new Blob([pdf(drawing, words)], { type: "application/pdf" }) : new Blob([svg(drawing, words)], { type: "image/svg+xml" });
  if (blob === null) return false;
  const ascii = words.normalize("NFD").replace(/\p{M}/gu, "").toLowerCase().replace(/[^a-z0-9]+/g, "-").slice(0, 60).replace(/^-|-$/g, "");
  const link = Object.assign(document.createElement("a"), { href: URL.createObjectURL(blob), download: `microma-jp-${weight === "700" ? "bold" : "regular"}-${ascii || "words"}.${kind}` });
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 1000);
  return true;
}
