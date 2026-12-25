// Finds characters by themselves, by code, by name, by sound or by what they are called in Japanese. Nanori reads romaji and hears two
// spellings of one sound as the same; Ludishtein finds the nearest words to a slip. Jisho's words are looked up when the site is built.
import { matcher } from "@johnmorrisdotca/ludishtein";
import { isKana, normalizeWidth, toHiragana } from "@johnmorrisdotca/nanori/kana";
import { fromRomaji, romajiKey, toRomaji } from "@johnmorrisdotca/nanori/romaji";

const kanaOf = (text) => toHiragana(normalizeWidth(text));

/** characters: [codepoint, group, names, words][]. */
export function finder(characters) {
  const all = characters.map(([point, , names, words = []]) => {
    const text = String.fromCodePoint(point);
    const letter = isKana(kanaOf(text)) && /letter/.test(names[0]);
    const readings = letter ? [kanaOf(text)] : [...new Set(words.filter(isKana).map(kanaOf))];
    const romaji = readings.map((reading) => toRomaji(reading));
    // Unicode spells つ "tu"; people look for "tsu" too.
    const sound = letter ? [toRomaji(fromRomaji(names[0].split(" ").at(-1)) ?? "")].filter(Boolean) : [];
    return { point, text, letter, small: names[0].includes(" small "), names, said: [...names.flatMap((name) => name.split(/[\s-]+/)), ...sound], words, readings, romaji, keys: romaji.map(romajiKey) };
  });
  // The words to offer after a slip: the sounds of the kana, the English names, then what the signs are called in Japanese.
  const letters = all.filter(({ letter }) => letter).flatMap(({ keys }) => keys);
  const said = all.filter(({ letter }) => !letter).flatMap((one) => one.said.filter((word) => word.length > 2 && !/\d/.test(word)));
  const called = all.filter(({ letter }) => !letter).flatMap(({ keys }) => keys.slice(0, 3));
  const known = new Set([...letters, ...said, ...called]);
  const nearest = matcher([...known]);

  /** What was typed gives { ranks: Map of codepoint to rank (0 is closest), near: words to offer instead }. */
  return (typed) => {
    const exact = typed.trim().normalize("NFC");
    const query = exact.toLowerCase();
    if (query === "") return { ranks: new Map(all.map(({ point }) => [point, 0])), near: [] };
    const hex = /^(?:u\+)?([0-9a-f]{4,5})$/.exec(query)?.[1];
    const coded = hex && all.find(({ point }) => point === Number.parseInt(hex, 16));
    if (coded) return { ranks: new Map([[coded.point, 0]]), near: [] };

    const ranks = new Map();
    const add = (rank, fits) => {
      for (const one of all) if (!ranks.has(one.point) && fits(one)) ranks.set(one.point, rank);
    };
    const latin = /^[\p{Script=Latin}\s'-]+$/u.test(query);
    const key = latin ? romajiKey(query) : undefined;
    const spelled = latin ? fromRomaji(query) : isKana(query) ? kanaOf(query) : null;
    const asked = query.split(/\s+/);
    // Capitals and small letters are different letters in this font, so the one typed comes first.
    add(0, ({ text }) => text === exact);
    add(0.5, ({ text }) => text.toLowerCase() === query);
    add(1, ({ letter, small, keys, readings }) => letter && !small && (keys.includes(key) || readings[0] === spelled));
    // A sign's first word is the one it is best known by, so 5 comes before # for "go".
    for (let nth = 0; nth < 12; nth += 1) add(2 + nth / 100, ({ letter, keys, words, readings }) => !letter && ((key !== undefined && keys[nth] === key) || words[nth] === query || (spelled !== null && readings[nth] === spelled)));
    add(3, ({ letter, keys }) => letter && keys.includes(key));
    add(4, ({ names, said, keys }) => names.includes(query) || asked.every((word) => said.some((one) => one === word || (word.length > 2 && one.startsWith(word))) || (asked.length > 1 && latin && keys.includes(romajiKey(word)))));
    const met = ranks.size > 0;

    // The kana the word is made of, or of as much of its beginning as is a sound.
    let kana = spelled;
    for (let end = latin ? query.length - 1 : 0; end > 1 && kana === null; end -= 1) kana = fromRomaji(query.slice(0, end));
    if (!met || spelled !== null) for (const [order, one] of [...(kana ?? "")].entries()) add(5 + order, ({ letter, readings }) => letter && readings[0] === one);
    if (!met) add(99, ({ text }) => query.includes(text));

    // A spelling that is right as it stands ("kyuu", きゅう) is no slip.
    const right = known.has(query) || all.some(({ readings }) => spelled !== null && readings.includes(spelled));
    const near = right || query.length < 3 || !latin ? [] : nearest.search(query, 4, query.length > 4 ? 2 : 1).map(({ word }) => word);
    return { ranks, near };
  };
}
