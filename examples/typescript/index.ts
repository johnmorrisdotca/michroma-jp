import "@johnmorrisdotca/michroma-jp";
import metadata from "@johnmorrisdotca/michroma-jp/metadata.json" with { type: "json" };

export type Weight = 400 | 700;

/** The canvas or CSS `font` shorthand for Microma JP at a size in pixels. */
export const microma = (size: number, weight: Weight = 400): string => `${weight} ${size}px "${metadata.family}"`;
