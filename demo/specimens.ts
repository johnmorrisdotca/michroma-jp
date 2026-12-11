export const groups = [
  { id: "hiragana", en: "Hiragana", ja: "ひらがな" },
  { id: "katakana", en: "Katakana", ja: "カタカナ" },
  { id: "punctuation", en: "Punctuation and fullwidth forms", ja: "約物と全角文字" },
] as const;

export const samples = [
  { text: "スペースプログラム", lang: "ja" },
  { text: "SPACE PROGRAM X", lang: "en" },
  { text: "ひらがな", lang: "ja" },
  { text: "カタカナ", lang: "ja" },
  { text: "ロケット", lang: "ja" },
  { text: "うちゅうせん", lang: "ja" },
  { text: "まんげつ", lang: "ja" },
  { text: "MOON 03 / まんげつ", lang: "ja" },
  { text: "Orbit 07 ・ うちゅうせん", lang: "ja" },
] as const;

export const initialText = "SPACE PROGRAM X\nスペースプログラム";

export function codepoint(character: string): string {
  const code = character.codePointAt(0);
  if (code === undefined) {
    throw new RangeError("A character is required");
  }
  return `U+${code.toString(16).toUpperCase().padStart(4, "0")}`;
}

export function displayGlyph(character: string): string {
  return character === "\u3099" || character === "\u309A" ? `\u3000${character}` : character;
}
