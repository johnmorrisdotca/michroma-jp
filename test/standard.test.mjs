// The family's must-have list for a package (kazoku-ui docs/package-standard.md), as a check that fails when an item is missing.
// scripts/check-standard.mjs is kazoku-ui's templates/check-standard.mjs, copied unchanged and held to one recorded hash.
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { STANDARD_VERSION, standardProblems } from "../scripts/check-standard.mjs";

const RECORDED = { version: "2026-12-28", sha256: "92606382af40e00e2bc7066de3eea9b834cdf6882caa6e28d7f483fb122b8da4" };

test("the check is kazoku-ui's, byte for byte", () => {
  assert.equal(STANDARD_VERSION, RECORDED.version);
  assert.equal(createHash("sha256").update(readFileSync("scripts/check-standard.mjs")).digest("hex"), RECORDED.sha256);
});

test("this package has every item of the family's must-have list", () => {
  assert.deepEqual(standardProblems("."), []);
});
