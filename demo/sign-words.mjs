// What the signs and figures are called in Japanese, asked of Jisho and Hikidashi by their Unicode names when the site is built: 9 is 九, きゅう and く.
import { readJapaneseNumber, writeJapaneseNumber } from "@johnmorrisdotca/hikidashi/numerals";
import { findByMeaning } from "@johnmorrisdotca/jisho/words";

const plain = (gloss) => gloss.replace(/\s*\([^)]*\)/g, "").trim().toLowerCase();
async function wordsFor(name) {
  const found = await findByMeaning(name, { limit: 20 });
  return found.filter(({ senses }) => senses.some(({ glosses, marks }) => !marks.includes("arch") && glosses.some((gloss) => plain(gloss) === name))).slice(0, 4);
}

/** The words, written and read, for a character that is no letter. */
export async function signWords(character, names) {
  const bare = names.map((name) => name.replace(/ (sign|mark)$/, ""));
  const last = bare[0].split(/[\s-]/).at(-1);
  let words = (await Promise.all([...new Set([...names, ...bare])].map(wordsFor))).flat();
  if (words.length === 0 && last.length > 2) words = (await Promise.all([last, `${last}s`].map(wordsFor))).flat();
  const figure = Number(character.normalize("NFKC"));
  const number = character.trim() !== "" && Number.isInteger(figure) ? [writeJapaneseNumber(figure), readJapaneseNumber(figure)] : [];
  return [...new Set([...number, ...words.flatMap(({ written, reading }) => [written, reading])])];
}
