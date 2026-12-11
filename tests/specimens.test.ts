import { describe, expect, it } from "vitest";
import { codepoint, displayGlyph, groups, initialText, samples } from "../demo/specimens";
import data from "../font-data.json";

describe("specimen grid", () => {
  it("uses Unicode scalar labels for kana, spaces and supplementary characters", () => {
    expect(codepoint("ぁ")).toBe("U+3041");
    expect(codepoint("　")).toBe("U+3000");
    expect(codepoint("𠀀")).toBe("U+20000");
    expect(codepoint("A")).toBe("U+0041");
    expect(() => codepoint("")).toThrow(RangeError);
  });

  it("gives combining marks a cell and leaves spacing kana unchanged", () => {
    expect(displayGlyph("\u3099")).toBe("\u3000\u3099");
    expect(displayGlyph("\u309A")).toBe("\u3000\u309A");
    expect(displayGlyph("゛")).toBe("゛");
    expect(displayGlyph("ぱ")).toBe("ぱ");
  });

  it("assigns every listed character to exactly one displayed group", () => {
    const chars = groups.flatMap(({ id }) => [...data[id]]);
    expect(new Set(chars).size).toBe(chars.length);
    expect(chars).toHaveLength(302);
    expect(data.hiragana).toContain("ゟ");
    expect(data.katakana).toContain("ヿ");
    expect(data.punctuation).toContain("‥");
  });

  it("uses the packaged repertory for all non-ASCII specimens", () => {
    const chars = new Set(groups.flatMap(({ id }) => [...data[id]]));
    for (const { text } of [...samples, { text: initialText }]) {
      for (const char of text) {
        if ((char.codePointAt(0) ?? 0) > 127) {
          expect(chars.has(char), char).toBe(true);
        }
      }
    }
  });
});
