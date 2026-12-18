#!/usr/bin/env python3
"""Genera las páginas de cleaninvisiblechars.com. Uso: python build.py
Para añadir una herramienta: añade un dict a PAGES y vuelve a ejecutar."""
import html
import json
import os

SITE = "https://cleaninvisiblechars.com"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "clean-invisible-chars")
UPDATED = "2026-12-18"

NAV = [
    ("/", "Invisible characters"),
    ("/remove-em-dashes/", "Em dashes & smart quotes"),
    ("/remove-emojis/", "Remove emojis"),
    ("/unicode-inspector/", "Unicode inspector"),
]
EXTERNAL = [("https://pdftextcleaner.com/", "Fix broken PDF line breaks")]

CLEAN_UI = """
<div class="tool">
  <div class="opts">
    <label><input type="checkbox" id="o-emoji" checked> Keep emoji sequences intact (👨‍👩‍👧)</label>
    <label><input type="checkbox" id="o-script" checked> Keep joiners in Persian, Arabic and Indic words</label>
    <label><input type="checkbox" id="o-space" checked> Turn non-breaking and odd spaces into normal spaces</label>
  </div>
  <div class="cols">
    <div><label for="in">Your text</label><textarea id="in" spellcheck="false" placeholder="Paste text or code here. Try the example below."></textarea></div>
    <div><label for="out">Cleaned text</label><textarea id="out" readonly spellcheck="false"></textarea></div>
  </div>
  <div class="row"><button id="copy" class="btn">Copy cleaned text</button><button id="example" class="btn ghost">Load an example</button></div>
  <p id="status" class="status" role="status"></p>
  <div id="found" class="found"></div>
</div>
<script>
(function(){
  var T=window.TextClean, inp=document.getElementById('in'), out=document.getElementById('out'),
      st=document.getElementById('status'), found=document.getElementById('found');
  function opts(){return{keepEmojiJoiners:document.getElementById('o-emoji').checked,
    keepScriptJoiners:document.getElementById('o-script').checked,normalizeSpaces:document.getElementById('o-space').checked};}
  function run(){
    var s=inp.value; if(!s){out.value='';st.textContent='';found.innerHTML='';return;}
    var r=T.clean(s,opts()), list=T.scan(s); out.value=r.text;
    var kept=list.length-r.removed-r.replaced;
    st.textContent = list.length ? ('Found '+list.length+' hidden or unusual character(s): '+r.removed+' removed, '+r.replaced+' replaced with a normal space'+(kept>0?(', '+kept+' kept to protect emojis or words that need them.'):'.')) : 'No hidden characters found. Your text is clean.';
    var counts={}; list.forEach(function(x){var k=x.code+' '+x.name;counts[k]=(counts[k]||0)+1;});
    var rows=Object.keys(counts).map(function(k){return '<tr><td><code>'+k.split(' ')[0]+'</code></td><td>'+k.slice(k.indexOf(' ')+1)+'</td><td>'+counts[k]+'</td></tr>';}).join('');
    found.innerHTML = rows ? '<table><thead><tr><th>Code</th><th>Character</th><th>Count</th></tr></thead><tbody>'+rows+'</tbody></table>' : '';
  }
  ['in'].forEach(function(id){document.getElementById(id).addEventListener('input',run);});
  ['o-emoji','o-script','o-space'].forEach(function(id){document.getElementById(id).addEventListener('change',run);});
  document.getElementById('example').addEventListener('click',function(){
    inp.value='Price:\\u00a010\\u200b€ \\ufeffSELECT * FROM users WHERE name = \\'Ana\\u200c\\';\\nFamily: \\ud83d\\udc68\\u200d\\ud83d\\udc69\\u200d\\ud83d\\udc67'; run();});
  document.getElementById('copy').addEventListener('click',function(){ if(!out.value)return;
    navigator.clipboard.writeText(out.value).then(function(){var b=document.getElementById('copy');b.textContent='Copied ✓';setTimeout(function(){b.textContent='Copy cleaned text';},1500);});});
})();
</script>
"""

DASH_UI = """
<div class="tool">
  <div class="opts">
    <label>Replace an em dash (—) with
      <select id="o-dash"><option value=", ">a comma</option><option value=" - ">a spaced hyphen</option><option value=". ">a full stop</option><option value=" ">a space</option></select>
    </label>
  </div>
  <div class="cols">
    <div><label for="in">Your text</label><textarea id="in" placeholder="Paste text with em dashes, curly quotes or ellipses."></textarea></div>
    <div><label for="out">Plain-punctuation text</label><textarea id="out" readonly></textarea></div>
  </div>
  <div class="row"><button id="copy" class="btn">Copy text</button><button id="example" class="btn ghost">Load an example</button></div>
  <p id="status" class="status" role="status"></p>
</div>
<script>
(function(){
  var T=window.TextClean, inp=document.getElementById('in'), out=document.getElementById('out'), st=document.getElementById('status'), sel=document.getElementById('o-dash');
  function run(){ var s=inp.value; if(!s){out.value='';st.textContent='';return;}
    var a=T.normalizePunctuation(s,{emDash:sel.value}), b=T.clean(a.text); out.value=b.text;
    st.textContent=(a.replaced+b.removed)?('Replaced '+a.replaced+' typographic mark(s) and removed '+b.removed+' hidden character(s).'):'Nothing to replace.'; }
  inp.addEventListener('input',run); sel.addEventListener('change',run);
  document.getElementById('example').addEventListener('click',function(){
    inp.value='It\\u2019s not just a tool \\u2014 it\\u2019s a \\u201cgame changer\\u201d\\u2026 Read pages 3\\u20135.'; run();});
  document.getElementById('copy').addEventListener('click',function(){ if(!out.value)return;
    navigator.clipboard.writeText(out.value).then(function(){var b=document.getElementById('copy');b.textContent='Copied ✓';setTimeout(function(){b.textContent='Copy text';},1500);});});
})();
</script>
"""

EMOJI_UI = """
<div class="tool">
  <div class="cols">
    <div><label for="in">Your text</label><textarea id="in" placeholder="Paste text with emojis."></textarea></div>
    <div><label for="out">Text without emojis</label><textarea id="out" readonly></textarea></div>
  </div>
  <div class="row"><button id="copy" class="btn">Copy text</button><button id="example" class="btn ghost">Load an example</button></div>
  <p id="status" class="status" role="status"></p>
</div>
<script>
(function(){
  var T=window.TextClean, inp=document.getElementById('in'), out=document.getElementById('out'), st=document.getElementById('status');
  function run(){ var s=inp.value; if(!s){out.value='';st.textContent='';return;}
    var r=T.removeEmojis(s); out.value=r.text; st.textContent=r.removed?('Removed '+r.removed+' emoji.'):'No emojis found.'; }
  inp.addEventListener('input',run);
  document.getElementById('example').addEventListener('click',function(){
    inp.value='\\ud83d\\ude80 Launch day! Thanks team \\ud83d\\udc4d\\ud83c\\udffd \\ud83c\\udf89\\n\\u2705 Fixed bugs\\n\\ud83d\\udd25 New features'; run();});
  document.getElementById('copy').addEventListener('click',function(){ if(!out.value)return;
    navigator.clipboard.writeText(out.value).then(function(){var b=document.getElementById('copy');b.textContent='Copied ✓';setTimeout(function(){b.textContent='Copy text';},1500);});});
})();
</script>
"""

INSPECT_UI = """
<div class="tool">
  <label for="in">Your text</label><textarea id="in" class="short" spellcheck="false" placeholder="Paste text to see every character, including invisible ones."></textarea>
  <div class="row"><button id="example" class="btn ghost">Load an example</button></div>
  <p id="status" class="status" role="status"></p>
  <div id="grid" class="chars"></div>
</div>
<script>
(function(){
  var T=window.TextClean, inp=document.getElementById('in'), grid=document.getElementById('grid'), st=document.getElementById('status');
  function esc(c){return c.replace(/&/g,'&amp;').replace(/</g,'&lt;');}
  function run(){ var rows=T.inspect(inp.value,2000), bad=rows.filter(function(r){return r.flag==='invisible'||r.flag==='control'||r.flag==='space';}).length;
    st.textContent=rows.length?(rows.length+' characters, '+bad+' hidden or unusual (highlighted).'):'';
    grid.innerHTML=rows.map(function(r){var shown=(r.flag==='invisible'||r.flag==='control')?'·':(r.char===' '?'␠':r.char==='\\n'?'↵':r.char==='\\t'?'⇥':esc(r.char));
      return '<div class="c '+r.flag+'" title="'+r.code+(r.name?' '+r.name:'')+'"><b>'+shown+'</b><small>'+r.code.slice(2)+'</small></div>';}).join(''); }
  inp.addEventListener('input',run);
  document.getElementById('example').addEventListener('click',function(){inp.value='Hi\\u200b there\\u00a0\\u2014 caf\\u00e9 \\ud83d\\udc4b\\ufeff'; run();});
})();
</script>
"""

PAGES = [
    {
        "path": "/",
        "title": "Remove Invisible Characters & Zero-Width Spaces Online",
        "desc": "Find and remove zero-width spaces, BOMs, soft hyphens and other hidden Unicode characters. Keeps emojis and non-Latin scripts intact. Free, runs in your browser.",
        "h1": "Remove invisible characters from text",
        "lead": "Paste your text to see every hidden character it contains and get a clean copy. Nothing is uploaded: the cleaning happens in your browser.",
        "ui": CLEAN_UI,
        "body": """
<h2>What are invisible characters?</h2>
<p>Unicode includes characters that take up no visible space: zero-width spaces, byte order marks, word joiners, soft hyphens and direction marks. They are legitimate in some contexts, but when they end up in code, spreadsheets, URLs or database values they cause problems that are hard to see: a search that does not match, a variable name the compiler rejects, a CSV column that will not sort.</p>
<p>They usually arrive by copy and paste: from web pages, PDFs, Word documents, chat apps and some AI tools.</p>
<h2>What this tool removes and what it keeps</h2>
<h3>Removed</h3>
<ul>
<li>Zero-width space (U+200B), word joiner (U+2060) and byte order mark (U+FEFF)</li>
<li>Zero-width joiner and non-joiner (U+200D, U+200C) when they are not part of an emoji or a word that needs them</li>
<li>Soft hyphen (U+00AD) and direction marks and overrides (U+200E, U+200F, U+202A–U+202E, U+2066–U+2069)</li>
<li>Invisible math operators, Hangul fillers, tag characters and control characters</li>
</ul>
<h3>Replaced with a normal space (optional)</h3>
<p>No-break space (U+00A0), narrow no-break space and other typographic spaces. They look like spaces but break exact matching.</p>
<h3>Kept</h3>
<ul>
<li>Tabs, line breaks and indentation, so code keeps its layout</li>
<li>Joiners inside emoji sequences such as 👨‍👩‍👧, which would otherwise split into separate emojis</li>
<li>Joiners inside Persian, Arabic and Indic words, where they are part of correct spelling</li>
</ul>
<p>You can switch off any of these protections with the options above the text boxes.</p>
<h2>How to check if your text has hidden characters</h2>
<p>Paste it into the box. The table under the tool lists each hidden character found, its code and how many times it appears. To see exactly where each one is, use the <a href="/unicode-inspector/">Unicode inspector</a>.</p>
""",
        "faq": [
            ("Why does code copied from a web page or chat fail with a strange error?",
             "Copied text can carry invisible characters such as zero-width spaces or non-breaking spaces. Editors don't show them, but compilers and interpreters read them as unexpected characters. Removing them usually fixes the error."),
            ("Will this break my emojis?",
             "No, by default. Emoji like 👨‍👩‍👧 are built with zero-width joiners, so the tool keeps a joiner when it sits between two emoji. You can turn that protection off."),
            ("Is it safe for Persian, Arabic, Hindi or other scripts?",
             "Yes, by default. In those scripts the zero-width non-joiner and joiner can be part of correct spelling, so the tool keeps them inside words written in those scripts."),
            ("Is my text sent to a server?",
             "No. The cleaning code runs in your browser, so the text you paste is not uploaded."),
            ("Does it change my spacing or line breaks?",
             "It keeps tabs, line breaks and indentation. If the option is on, it turns non-breaking and other unusual spaces into normal spaces."),
        ],
    },
    {
        "path": "/remove-em-dashes/",
        "title": "Remove Em Dashes & Smart Quotes from Text (AI Text Cleaner)",
        "desc": "Replace em dashes, curly quotes, ellipses and typographic bullets with plain punctuation. Useful for text written with ChatGPT or other AI tools. Free and private.",
        "h1": "Remove em dashes and smart quotes",
        "lead": "Turn typographic punctuation into plain keyboard characters: em dashes, curly quotes, the ellipsis character and bullets. It also removes hidden characters.",
        "ui": DASH_UI,
        "body": """
<h2>Why people remove em dashes from AI text</h2>
<p>Text generated with AI chat tools often uses em dashes (—), curly quotes and the single ellipsis character. Many people prefer plain punctuation for emails, forms, code comments and plain-text systems, and some simply want the text to match their own writing style.</p>
<h2>What gets replaced</h2>
<ul>
<li>Em dash (—): replaced with a comma, a spaced hyphen, a full stop or a space, as you choose</li>
<li>En dash (–): replaced with a hyphen, so ranges like 3–5 become 3-5</li>
<li>Curly quotes (‘ ’ “ ”): replaced with straight quotes (' and ")</li>
<li>Ellipsis character (…): replaced with three full stops</li>
<li>Typographic bullets (•): replaced with a hyphen</li>
</ul>
<p>Hidden characters such as zero-width spaces are removed at the same time. Read the result before using it: replacing an em dash with a comma is right most of the time, but not always.</p>
""",
        "faq": [
            ("Does removing em dashes make text undetectable as AI?",
             "No. Punctuation is a small style detail. This tool changes characters, not wording, and it does not claim to hide anything."),
            ("What is the difference between an em dash and an en dash?",
             "The em dash (—) is the long dash used to break a sentence. The en dash (–) is shorter and is used for ranges such as 2019–2024. The tool turns both into simpler characters."),
            ("Is my text uploaded?",
             "No. Everything runs in your browser."),
        ],
    },
    {
        "path": "/remove-emojis/",
        "title": "Remove Emojis from Text Online (Free, Private)",
        "desc": "Strip every emoji from your text, including skin tones, flags and combined emojis, and tidy the spaces they leave behind. Free, runs in your browser.",
        "h1": "Remove emojis from text",
        "lead": "Paste text and get it back without emojis. Skin-tone modifiers, flags and combined emojis are removed as a whole, and the extra spaces are tidied up.",
        "ui": EMOJI_UI,
        "body": """
<h2>When to remove emojis</h2>
<p>Emojis are fine in chat, but they cause trouble in formal documents, file names, databases that do not support 4-byte characters, SMS with character limits and some reporting tools. This tool removes them and leaves the rest of the text untouched.</p>
<h2>What counts as an emoji here</h2>
<ul>
<li>Pictographs and symbols such as 🚀 👍 🎉 ✅</li>
<li>Skin-tone modifiers (👍🏽) and the variation selector that turns a symbol into an emoji</li>
<li>Combined emojis joined with zero-width joiners (👨‍👩‍👧) and flags (🇪🇸)</li>
</ul>
<p>Accented letters and text in other alphabets are not touched.</p>
""",
        "faq": [
            ("Will it remove symbols like © or ™?",
             "No. Only emoji ranges are removed; common text symbols stay."),
            ("Why do some emojis leave a space behind in other tools?",
             "Because the emoji is removed but the spaces around it are not. This tool collapses double spaces and spaces before punctuation after removing emojis."),
            ("Is my text uploaded?",
             "No. Everything runs in your browser."),
        ],
    },
    {
        "path": "/unicode-inspector/",
        "title": "Unicode Inspector: See Hidden Characters and Code Points",
        "desc": "See every character in your text with its Unicode code point and name. Invisible characters, odd spaces and control characters are highlighted. Free, private.",
        "h1": "Unicode inspector: see every character",
        "lead": "Paste text to see it character by character, with each code point. Invisible and unusual characters are highlighted so you can find exactly where they are.",
        "ui": INSPECT_UI,
        "body": """
<h2>How to read the result</h2>
<ul>
<li><strong>Red</strong>: invisible characters, such as zero-width spaces or byte order marks</li>
<li><strong>Orange</strong>: unusual spaces, such as the non-breaking space</li>
<li><strong>Grey</strong>: control characters</li>
<li><strong>Blue</strong>: other non-ASCII characters, such as accented letters or emoji, which are usually fine</li>
</ul>
<p>Hover over a character to see its code and name. Once you know what is in your text, you can <a href="/">remove the invisible characters</a> in one click.</p>
<h2>Why two strings that look identical don't match</h2>
<p>If a search, a comparison or a spreadsheet lookup fails on text that looks the same, one of the strings almost always contains a character you cannot see: a no-break space instead of a space, a zero-width space, or a letter from another alphabet that looks like a Latin one. The inspector shows the difference.</p>
""",
        "faq": [
            ("How many characters can I inspect?",
             "Up to 2,000 at a time, so the page stays fast. For longer text, inspect the part that fails."),
            ("What is a code point?",
             "It is the number Unicode gives each character, written as U+ followed by hexadecimal digits. For example, U+200B is the zero-width space."),
            ("Is my text uploaded?",
             "No. Everything runs in your browser."),
        ],
    },
]

CSS = """:root{--p:#4f46e5;--ph:#4338ca;--bg:#f8fafc;--card:#fff;--t:#0f172a;--tl:#475569;--b:#e2e8f0}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:system-ui,-apple-system,'Segoe UI',Roboto,sans-serif;background:var(--bg);color:var(--t);line-height:1.6}
a{color:var(--p)}
.top{background:#fff;border-bottom:1px solid var(--b)}
.top .in{max-width:960px;margin:auto;padding:10px 16px;display:flex;flex-wrap:wrap;gap:6px 16px;align-items:center}
.top .brand{font-weight:800;color:var(--t);text-decoration:none;margin-right:auto}
.top a.nav{font-size:.92rem;text-decoration:none;color:var(--tl);padding:4px 0}
.top a.nav[aria-current]{color:var(--p);font-weight:600}
main{max-width:960px;margin:28px auto;padding:0 16px}
h1{font-size:2.1rem;line-height:1.2;margin-bottom:8px;letter-spacing:-.02em}
.lead{color:var(--tl);font-size:1.08rem;margin-bottom:20px}
.tool{background:var(--card);border:1px solid var(--b);border-radius:14px;padding:20px;margin-bottom:36px}
.opts{display:flex;flex-wrap:wrap;gap:8px 20px;margin-bottom:14px;font-size:.93rem;color:var(--tl)}
.cols{display:grid;gap:14px}@media(min-width:760px){.cols{grid-template-columns:1fr 1fr}}
label{font-weight:600;font-size:.92rem;color:var(--tl);display:block;margin-bottom:6px}
.opts label{font-weight:400;display:inline-flex;gap:6px;align-items:center;margin:0}
textarea{width:100%;height:230px;padding:12px;border:2px solid var(--b);border-radius:10px;font:15px/1.5 ui-monospace,Consolas,monospace;resize:vertical}
textarea.short{height:120px}
textarea:focus{outline:none;border-color:var(--p)}
.row{display:flex;flex-wrap:wrap;gap:10px;margin-top:14px}
.btn{background:var(--p);color:#fff;border:0;border-radius:8px;padding:11px 18px;font-weight:700;font-size:1rem;cursor:pointer}
.btn:hover{background:var(--ph)}.btn.ghost{background:#eef2ff;color:var(--p)}
.status{margin-top:12px;font-weight:600;color:#166534;min-height:1.4em}
table{border-collapse:collapse;width:100%;margin-top:8px;font-size:.93rem}th,td{text-align:left;padding:6px 8px;border-bottom:1px solid var(--b)}
.chars{display:flex;flex-wrap:wrap;gap:4px;margin-top:10px}
.c{min-width:44px;text-align:center;border:1px solid var(--b);border-radius:6px;padding:3px 4px;background:#fff}
.c b{display:block;font:16px ui-monospace,monospace}.c small{color:var(--tl);font-size:.7rem}
.c.invisible{background:#fee2e2;border-color:#fca5a5}.c.space{background:#ffedd5;border-color:#fdba74}
.c.control{background:#e5e7eb}.c.non-ascii{background:#eff6ff}
article h2{font-size:1.45rem;margin:28px 0 10px}article h3{font-size:1.12rem;margin:18px 0 6px}
article p,article li{color:var(--tl);margin-bottom:10px}article ul{margin:0 0 12px 22px}
details{border-bottom:1px solid var(--b);padding:12px 0}summary{font-weight:600;cursor:pointer}
details p{margin-top:8px}
.more{background:#fff;border:1px solid var(--b);border-radius:12px;padding:16px;margin:30px 0}
.more ul{list-style:none;margin:8px 0 0;display:grid;gap:6px}
footer{max-width:960px;margin:40px auto 30px;padding:0 16px;color:var(--tl);font-size:.88rem}
"""


def page(p):
    url = SITE + p["path"]
    nav = "".join(
        f'<a class="nav" href="{h}"{" aria-current=\"page\"" if h == p["path"] else ""}>{html.escape(t)}</a>'
        for h, t in NAV)
    others = [(h, t) for h, t in NAV if h != p["path"]] + EXTERNAL
    more = "".join(f'<li><a href="{h}">{html.escape(t)}</a></li>' for h, t in others)
    faq_html = "".join(f"<details><summary>{html.escape(q)}</summary><p>{html.escape(a)}</p></details>" for q, a in p["faq"])
    ld = [
        {"@context": "https://schema.org", "@type": "WebApplication", "name": p["h1"], "url": url,
         "applicationCategory": "UtilitiesApplication", "operatingSystem": "Any", "browserRequirements": "Requires JavaScript",
         "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}, "dateModified": UPDATED},
        {"@context": "https://schema.org", "@type": "FAQPage",
         "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in p["faq"]]},
    ]
    depth = "" if p["path"] == "/" else "/"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(p["title"])}</title>
<meta name="description" content="{html.escape(p["desc"])}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website"><meta property="og:url" content="{url}">
<meta property="og:title" content="{html.escape(p["title"])}"><meta property="og:description" content="{html.escape(p["desc"])}">
<link rel="icon" href="/favicon.ico">
<link rel="stylesheet" href="/assets/style.css">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
<header class="top"><div class="in"><a class="brand" href="/">CleanInvisibleChars</a>{nav}</div></header>
<main>
<h1>{html.escape(p["h1"])}</h1>
<p class="lead">{html.escape(p["lead"])}</p>
<script src="/assets/textclean.js"></script>
{p["ui"]}
<article>
{p["body"]}
<h2>Frequently asked questions</h2>
{faq_html}
</article>
<section class="more"><strong>More free text tools</strong><ul>{more}</ul></section>
</main>
<footer>Free text tools that run in your browser. Last updated {UPDATED}. Your text is never uploaded.</footer>
</body>
</html>
"""


def main():
    os.makedirs(os.path.join(OUT, "assets"), exist_ok=True)
    with open(os.path.join(OUT, "assets", "style.css"), "w", encoding="utf-8") as f:
        f.write(CSS)
    urls = []
    for p in PAGES:
        d = os.path.join(OUT, p["path"].strip("/"))
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "index.html"), "w", encoding="utf-8") as f:
            f.write(page(p))
        urls.append(SITE + p["path"])
    with open(os.path.join(OUT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
        for u in urls:
            f.write(f"  <url><loc>{u}</loc><lastmod>{UPDATED}</lastmod></url>\n")
        f.write("</urlset>\n")
    print(f"{len(PAGES)} páginas generadas en {OUT}")


if __name__ == "__main__":
    main()
