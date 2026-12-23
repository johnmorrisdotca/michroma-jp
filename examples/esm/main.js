import "@johnmorrisdotca/michroma-jp";

// Wait for the font before measuring text or drawing on a canvas.
await document.fonts.load('400 32px "Microma JP"', "MARS かせい");
await document.fonts.load('700 32px "Microma JP"', "HORIZON ホライズン");

const canvas = document.querySelector("canvas");
const context = canvas.getContext("2d");
context.font = '700 40px "Microma JP"';
context.fillText("HORIZON ホライズン", 0, 56);
context.font = '400 32px "Microma JP"';
context.fillText("MARS かせい", 0, 104);
