import metadata from "@johnmorrisdotca/michroma-jp/metadata.json" with { type: "json" };
import unicode from "@johnmorrisdotca/michroma-jp/unicode.json" with { type: "json" };

console.log(metadata.family, metadata.weights.join("/"), metadata.characters);
console.log(metadata.files[700].woff2.path);
console.log(unicode.all.split(",")[0]);
