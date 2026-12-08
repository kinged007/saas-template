import assert from "node:assert/strict";
import { test } from "node:test";

import { pseudoCatalog, pseudoLocalize } from "./pseudo.ts";

test("pseudo text is accented, bracketed and longer than the source", () => {
  const out = pseudoLocalize("Page not found");
  assert.match(out, /^\[Þáĝé ñöţ ƒöûñð~+\]$/);
  assert.ok(out.length >= "Page not found".length * 1.3);
  assert.doesNotMatch(out.slice(1, -1).replace(/~/g, ""), /[A-Za-z]{2}/);
});

test("interpolations, nesting and component tags are kept intact", () => {
  const out = pseudoLocalize("Hi {{name}}, see $t(common.x) and <0>docs</0>");
  assert.ok(out.includes("{{name}}"));
  assert.ok(out.includes("$t(common.x)"));
  assert.ok(out.includes("<0>") && out.includes("</0>"));
});

test("a nested catalog keeps its shape", () => {
  const out = pseudoCatalog({ a: { b: "Save" }, c: "Go" });
  assert.deepEqual(Object.keys(out), ["a", "c"]);
  assert.equal(typeof (out.a as Record<string, unknown>).b, "string");
  assert.notEqual((out.a as Record<string, string>).b, "Save");
});
