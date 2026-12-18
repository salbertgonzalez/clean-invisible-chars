/* textclean.js — shared, dependency-free text cleaning functions.
   Runs in the browser (window.TextClean) and in Node (module.exports) so it can be tested. */
(function (root) {
  "use strict";

  // Invisible / formatting characters we detect, with a human name and whether removal is safe by default.
  var INVISIBLE = {
    0x200B: { name: "Zero-width space", short: "ZWSP" },
    0x200C: { name: "Zero-width non-joiner", short: "ZWNJ" },
    0x200D: { name: "Zero-width joiner", short: "ZWJ" },
    0x2060: { name: "Word joiner", short: "WJ" },
    0xFEFF: { name: "Byte order mark / zero-width no-break space", short: "BOM" },
    0x200E: { name: "Left-to-right mark", short: "LRM" },
    0x200F: { name: "Right-to-left mark", short: "RLM" },
    0x202A: { name: "Left-to-right embedding", short: "LRE" },
    0x202B: { name: "Right-to-left embedding", short: "RLE" },
    0x202C: { name: "Pop directional formatting", short: "PDF" },
    0x202D: { name: "Left-to-right override", short: "LRO" },
    0x202E: { name: "Right-to-left override", short: "RLO" },
    0x2066: { name: "Left-to-right isolate", short: "LRI" },
    0x2067: { name: "Right-to-left isolate", short: "RLI" },
    0x2068: { name: "First strong isolate", short: "FSI" },
    0x2069: { name: "Pop directional isolate", short: "PDI" },
    0x00AD: { name: "Soft hyphen", short: "SHY" },
    0x180E: { name: "Mongolian vowel separator", short: "MVS" },
    0x2061: { name: "Function application", short: "FA" },
    0x2062: { name: "Invisible times", short: "IT" },
    0x2063: { name: "Invisible separator", short: "IS" },
    0x2064: { name: "Invisible plus", short: "IP" },
    0x034F: { name: "Combining grapheme joiner", short: "CGJ" },
    0x115F: { name: "Hangul choseong filler", short: "HCF" },
    0x1160: { name: "Hangul jungseong filler", short: "HJF" },
    0x3164: { name: "Hangul filler", short: "HF" }
  };
  // Unusual spaces: visible as a gap but not a normal space (U+0020).
  var ODD_SPACES = {
    0x00A0: "No-break space (NBSP)", 0x202F: "Narrow no-break space", 0x2007: "Figure space",
    0x2000: "En quad", 0x2001: "Em quad", 0x2002: "En space", 0x2003: "Em space", 0x2004: "Three-per-em space",
    0x2005: "Four-per-em space", 0x2006: "Six-per-em space", 0x2008: "Punctuation space", 0x2009: "Thin space",
    0x200A: "Hair space", 0x205F: "Medium mathematical space", 0x3000: "Ideographic space"
  };

  function isEmoji(cp) {
    return (cp >= 0x1F000 && cp <= 0x1FAFF) || (cp >= 0x2600 && cp <= 0x27BF) || cp === 0xFE0F ||
      (cp >= 0x1F3FB && cp <= 0x1F3FF) || cp === 0x20E3 || (cp >= 0x2190 && cp <= 0x21FF) || cp === 0x2B50 ||
      cp === 0x2B55 || (cp >= 0x2934 && cp <= 0x2935) || (cp >= 0x3030 && cp <= 0x303D);
  }
  // Scripts where ZWNJ/ZWJ are part of correct spelling (Arabic/Persian, Indic, Sinhala, etc.).
  function isJoiningScript(cp) {
    return (cp >= 0x0600 && cp <= 0x06FF) || (cp >= 0x0750 && cp <= 0x077F) || (cp >= 0x08A0 && cp <= 0x08FF) ||
      (cp >= 0xFB50 && cp <= 0xFDFF) || (cp >= 0xFE70 && cp <= 0xFEFF && cp !== 0xFEFF) ||
      (cp >= 0x0900 && cp <= 0x0DFF) || (cp >= 0x1780 && cp <= 0x17FF);
  }

  function hex(cp) { return "U+" + cp.toString(16).toUpperCase().padStart(4, "0"); }

  /* Scan text and report every hidden or unusual character with its position (in code points). */
  function scan(text) {
    var found = [], chars = Array.from(text || "");
    for (var i = 0; i < chars.length; i++) {
      var cp = chars[i].codePointAt(0);
      if (INVISIBLE[cp]) found.push({ index: i, cp: cp, code: hex(cp), name: INVISIBLE[cp].name, kind: "invisible" });
      else if (ODD_SPACES[cp]) found.push({ index: i, cp: cp, code: hex(cp), name: ODD_SPACES[cp], kind: "space" });
      else if (cp >= 0xE0000 && cp <= 0xE007F) found.push({ index: i, cp: cp, code: hex(cp), name: "Tag character", kind: "invisible" });
      else if ((cp < 0x20 && cp !== 0x09 && cp !== 0x0A && cp !== 0x0D) || (cp >= 0x7F && cp <= 0x9F))
        found.push({ index: i, cp: cp, code: hex(cp), name: "Control character", kind: "control" });
    }
    return found;
  }

  /* Remove invisible characters.
     opts.keepEmojiJoiners (default true): keep ZWJ (U+200D) and VS16 when they sit between emoji (👨‍👩‍👧).
     opts.keepScriptJoiners (default true): keep ZWJ/ZWNJ inside Arabic/Persian/Indic words.
     opts.normalizeSpaces (default true): turn NBSP and other odd spaces into a normal space.
     opts.removeControls (default true): remove C0/C1 control characters except tab, LF, CR. */
  function clean(text, opts) {
    opts = opts || {};
    var keepEmoji = opts.keepEmojiJoiners !== false, keepScript = opts.keepScriptJoiners !== false;
    var normSpaces = opts.normalizeSpaces !== false, removeControls = opts.removeControls !== false;
    var chars = Array.from(text || ""), out = [], removed = 0, replaced = 0;
    for (var i = 0; i < chars.length; i++) {
      var cp = chars[i].codePointAt(0);
      var prev = i > 0 ? chars[i - 1].codePointAt(0) : 0, next = i + 1 < chars.length ? chars[i + 1].codePointAt(0) : 0;
      if (cp === 0x200D && keepEmoji && isEmoji(prev) && isEmoji(next)) { out.push(chars[i]); continue; }
      if ((cp === 0x200C || cp === 0x200D) && keepScript && isJoiningScript(prev) && isJoiningScript(next)) { out.push(chars[i]); continue; }
      if (INVISIBLE[cp] || (cp >= 0xE0000 && cp <= 0xE007F)) { removed++; continue; }
      if (ODD_SPACES[cp] && normSpaces) { out.push(" "); replaced++; continue; }
      if (removeControls && ((cp < 0x20 && cp !== 0x09 && cp !== 0x0A && cp !== 0x0D) || (cp >= 0x7F && cp <= 0x9F))) { removed++; continue; }
      out.push(chars[i]);
    }
    return { text: out.join(""), removed: removed, replaced: replaced };
  }

  /* Replace typographic punctuation typical of AI-generated text with plain ASCII. */
  function normalizePunctuation(text, opts) {
    opts = opts || {};
    var dash = opts.emDash === undefined ? ", " : opts.emDash; // what to put instead of an em dash
    var count = 0, s = text || "";
    function rep(re, by) { s = s.replace(re, function () { count++; return by; }); }
    rep(/\s*\u2014\s*/g, dash);         // em dash
    rep(/\u2013/g, "-");                // en dash
    rep(/[\u2018\u2019\u201A\u201B\u2032]/g, "'");
    rep(/[\u201C\u201D\u201E\u201F\u2033]/g, '"');
    rep(/\u2026/g, "...");
    rep(/[\u2022\u25CF\u25AA]\s?/g, "- "); // bullets
    if (dash === ", ") { s = s.replace(/, ([.,;:!?])/g, "$1").replace(/^, /gm, ""); }
    return { text: s, replaced: count };
  }

  /* Remove emoji (and their modifiers / joiners), then tidy double spaces left behind. */
  function removeEmojis(text) {
    var chars = Array.from(text || ""), out = [], removed = 0;
    for (var i = 0; i < chars.length; i++) {
      var cp = chars[i].codePointAt(0);
      var emojiPart = isEmoji(cp) || (cp >= 0x1F1E6 && cp <= 0x1F1FF) || (cp >= 0xE0020 && cp <= 0xE007F);
      var joinerInEmoji = (cp === 0x200D || cp === 0xFE0F) && i > 0 && isEmoji(chars[i - 1].codePointAt(0));
      if (emojiPart || joinerInEmoji) { if (cp !== 0x200D && cp !== 0xFE0F && !(cp >= 0x1F3FB && cp <= 0x1F3FF)) removed++; continue; }
      out.push(chars[i]);
    }
    var s = out.join("").replace(/[ \t]{2,}/g, " ").replace(/ +([.,;:!?])/g, "$1").replace(/^ +| +$/gm, "");
    return { text: s, removed: removed };
  }

  /* Describe every character: for the Unicode inspector. */
  function inspect(text, limit) {
    var chars = Array.from(text || "").slice(0, limit || 2000);
    return chars.map(function (c, i) {
      var cp = c.codePointAt(0);
      var name = INVISIBLE[cp] ? INVISIBLE[cp].name : ODD_SPACES[cp] ? ODD_SPACES[cp] :
        cp === 0x20 ? "Space" : cp === 0x09 ? "Tab" : cp === 0x0A ? "Line feed" : cp === 0x0D ? "Carriage return" :
        isEmoji(cp) ? "Emoji / symbol" : (cp < 0x20 || (cp >= 0x7F && cp <= 0x9F)) ? "Control character" : "";
      var flag = INVISIBLE[cp] || (cp >= 0xE0000 && cp <= 0xE007F) ? "invisible" : ODD_SPACES[cp] ? "space" :
        (cp < 0x20 && cp !== 0x09 && cp !== 0x0A && cp !== 0x0D) || (cp >= 0x7F && cp <= 0x9F) ? "control" :
        cp > 0x7E ? "non-ascii" : "ascii";
      var utf8 = Array.from(new TextEncoder().encode(c)).map(function (b) { return b.toString(16).toUpperCase().padStart(2, "0"); }).join(" ");
      return { index: i, char: c, code: hex(cp), name: name, flag: flag, utf8: utf8 };
    });
  }

  var api = { scan: scan, clean: clean, normalizePunctuation: normalizePunctuation, removeEmojis: removeEmojis,
              inspect: inspect, hex: hex, INVISIBLE: INVISIBLE, ODD_SPACES: ODD_SPACES };
  if (typeof module !== "undefined" && module.exports) module.exports = api; else root.TextClean = api;
})(typeof window !== "undefined" ? window : this);
