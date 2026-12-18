// Run: node tests/textclean.test.js
const assert = require("assert");
const T = require("../clean-invisible-chars/assets/textclean.js");
let n = 0;
function t(name, fn) { fn(); n++; console.log("ok -", name); }

t("removes ZWSP, BOM, word joiner, soft hyphen, bidi marks", () => {
  const r = T.clean("a\u200Bb\uFEFFc\u2060d\u00ADe\u200Ef\u202Eg");
  assert.strictEqual(r.text, "abcdefg");
  assert.strictEqual(r.removed, 6);
});
t("keeps ZWJ inside emoji sequences by default", () => {
  const family = "\u{1F468}\u200D\u{1F469}\u200D\u{1F467}";
  assert.strictEqual(T.clean("x " + family + " y").text, "x " + family + " y");
});
t("removes ZWJ between emoji when the option is off", () => {
  const r = T.clean("\u{1F468}\u200D\u{1F469}", { keepEmojiJoiners: false });
  assert.strictEqual(r.text, "\u{1F468}\u{1F469}");
});
t("keeps ZWNJ inside Persian words by default", () => {
  const w = "\u0645\u06CC\u200C\u062E\u0648\u0627\u0647\u0645"; // می‌خواهم
  assert.strictEqual(T.clean(w).text, w);
});
t("removes ZWNJ between Latin letters", () => {
  assert.strictEqual(T.clean("ab\u200Ccd").text, "abcd");
});
t("normalizes NBSP and narrow NBSP to a normal space", () => {
  const r = T.clean("10\u00A0kg and 5\u202Fm");
  assert.strictEqual(r.text, "10 kg and 5 m");
  assert.strictEqual(r.replaced, 2);
});
t("NBSP kept when normalizeSpaces is false", () => {
  assert.strictEqual(T.clean("a\u00A0b", { normalizeSpaces: false }).text, "a\u00A0b");
});
t("keeps tabs, newlines and indentation", () => {
  const code = "def f():\n\treturn 1\r\n    x = 2\n";
  assert.strictEqual(T.clean(code).text, code);
});
t("removes tag characters (used for hidden text)", () => {
  assert.strictEqual(T.clean("hi\u{E0068}\u{E0069}").text, "hi");
});
t("scan reports position, code and name", () => {
  const s = T.scan("a\u200Bb\u00A0c");
  assert.deepStrictEqual(s.map(x => [x.index, x.code, x.kind]), [[1, "U+200B", "invisible"], [3, "U+00A0", "space"]]);
});
t("punctuation: em dash, smart quotes, ellipsis, en dash", () => {
  const r = T.normalizePunctuation("It\u2019s \u201Cgreat\u201D \u2014 really\u2026 pages 3\u20135");
  assert.strictEqual(r.text, "It's \"great\", really... pages 3-5");
});
t("punctuation: em dash replacement configurable", () => {
  assert.strictEqual(T.normalizePunctuation("a\u2014b", { emDash: " - " }).text, "a - b");
});
t("punctuation: no dangling comma before period", () => {
  assert.strictEqual(T.normalizePunctuation("Done \u2014.").text, "Done.");
});
t("removeEmojis strips emoji, skin tones and joiners and tidies spaces", () => {
  const r = T.removeEmojis("Great job \u{1F44D}\u{1F3FD} team \u{1F468}\u200D\u{1F469}\u200D\u{1F467} !");
  assert.strictEqual(r.text, "Great job team!");
  assert.ok(r.removed >= 4);
});
t("removeEmojis leaves normal text and accents alone", () => {
  assert.strictEqual(T.removeEmojis("Caf\u00E9 \u00F1and\u00FA").text, "Caf\u00E9 \u00F1and\u00FA");
});
t("inspect gives code point and UTF-8 bytes", () => {
  const r = T.inspect("a\u200B\u00E9");
  assert.deepStrictEqual(r.map(x => [x.code, x.flag, x.utf8]), [["U+0061", "ascii", "61"], ["U+200B", "invisible", "E2 80 8B"], ["U+00E9", "non-ascii", "C3 A9"]]);
});
t("empty and null input are safe", () => {
  assert.strictEqual(T.clean("").text, "");
  assert.strictEqual(T.clean(null).text, "");
  assert.deepStrictEqual(T.scan(undefined), []);
});
console.log(`\n${n} tests passed`);
