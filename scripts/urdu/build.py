"""Builds public/urdu/*.html. Run: python3 scripts/urdu/build.py

While LIVE is False every page is hidden from search engines, says it is a draft,
stays out of the sitemap, and the sign-up form sends nothing.
"""
import html, json, os, shutil, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
LIVE = True  # False hides every page again and closes the form
NAME = "Parho"  # working name: a web search on 2 January 2027 found no app with it; no trademark search done
BASE, SITE, OUT = "/urdu", "https://codebaxh.com", "../../public/urdu"
url = lambda slug: BASE + ("/" if slug == "index" else "/" + slug)
U = lambda s: f'<span class="ur" lang="ur">{s}</span>'
WORDS = [("اب","ab","now"),("آپ","aap","you (polite)"),("باپ","baap","father"),("بات","baat","talk, a matter"),("بابا","baba","dad, or an old man"),
         ("پاپا","papa","dad"),("پتا","pata","address, or knowing something"),("تب","tab","then"),("آپا","aapa","older sister")]
ALPHABET = [("ا","alif","a, aa"),("ب","be","b"),("پ","pe","p"),("ت","te","soft t"),("ٹ","ṭe","hard t"),("ث","se","s"),("ج","jeem","j"),("چ","che","ch"),("ح","baṛi he","h"),("خ","khe","kh"),
 ("د","daal","soft d"),("ڈ","ḍaal","hard d"),("ذ","zaal","z"),("ر","re","r"),("ڑ","ṛe","hard r"),("ز","ze","z"),("ژ","zhe","zh"),("س","seen","s"),("ش","sheen","sh"),("ص","suad","s"),
 ("ض","zuad","z"),("ط","toe","soft t"),("ظ","zoe","z"),("ع","ain","a vowel sound"),("غ","ghain","gh"),("ف","fe","f"),("ق","qaaf","q"),("ک","kaaf","k"),("گ","gaaf","g"),("ل","laam","l"),
 ("م","meem","m"),("ن","noon","n"),("ں","noon ghunna","nasal n"),("و","vao","v, o, oo"),("ہ","chhoti he","h"),("ھ","do chashmi he","breath after a letter"),("ء","hamza","a break between vowels"),("ی","chhoti ye","y, ee"),("ے","baṛi ye","e, ai")]
FORM = '''<form id="join" method="post" action="/api/urdu-signup"><label for="em">Your email</label><input id="em" name="email" maxlength="200" type="email" autocomplete="email" required>
<div hidden><label for="ws">Leave this empty</label><input id="ws" name="website" tabindex="-1" autocomplete="off"></div>
<button type="submit" style="margin-top:14px">Tell me when lessons open</button><p id="msg" role="status"></p></form>'''
PAGES = {}
PAGES["index"] = dict(title="Learn to read Urdu when you already understand it", desc="A reading course for people who grew up hearing Urdu but never learned the script. Try the first lesson free and read nine words you already know.", h1="You understand Urdu. Now read it.", body=f'''
<p>Many people who grew up outside Pakistan and India can follow Urdu at home but cannot read a single line. {NAME} is a reading course for them. It starts from words you already know.</p>
<div class="card"><span class="ur big" lang="ur">بات</span><p style="text-align:center;margin:0">You say this word every day. After the first lesson you can read it.</p></div>
<p><a class="btn" href="/urdu/lesson">Try the first lesson</a></p>
<h2>How it works</h2>
<ul><li>Each lesson adds a few letters, then builds real words from them.</li><li>You read in Nastaliq, the flowing style used in Urdu books, newspapers and signs.</li><li>Short lessons, about ten minutes each.</li></ul>
<h2>Who it is for</h2>
<ul><li>Adults who understand spoken Urdu but cannot read it.</li><li>Parents abroad who want their children to read Urdu.</li><li>People who type Urdu in English letters and want to move to the script.</li></ul>
<h2>What is ready today</h2>
<p>Only the first lesson is ready. We are testing whether people want this course before we build the rest, so you cannot buy it yet. The planned price is <strong>$39.99 a year</strong>.</p>
<h2 id="join-us">Hear when more lessons open</h2>
<p>Leave your email and we will write once, when the next lessons are ready.</p>{FORM}
<small>We use your email only for that message. Read the <a href="/urdu/privacy">privacy notice</a>.</small>''')
PAGES["lesson"] = dict(title="First Urdu reading lesson: four letters, nine words", desc="A free first lesson in reading Urdu script. Learn alif, be, pe and te, then read nine everyday Urdu words.", h1="Lesson 1: four letters, nine words", body='''
<div id="bar" aria-hidden="true"><i></i></div><div id="stage" class="card" aria-live="polite"></div>
<noscript><p>This lesson needs JavaScript.</p></noscript>''')
rows = "".join(f'<tr><td class="ur" lang="ur">{l}</td><td>{html.escape(n)}</td><td>{html.escape(s)}</td></tr>' for l, n, s in ALPHABET)
PAGES["urdu-alphabet-chart"] = dict(title="Urdu alphabet chart with letter names and sounds", desc="All the letters of the Urdu alphabet in Nastaliq, with the name of each letter and the sound it makes, plus three rules for reading them.", h1="Urdu alphabet chart with names and sounds", body=f'''
<p>This chart shows {len(ALPHABET)} letters and signs used to write Urdu. Books count them in slightly different ways, so you may see other totals. Urdu is read from right to left.</p>
<div class="tw"><table><thead><tr><th>Letter</th><th>Name</th><th>Sound</th></tr></thead><tbody>{rows}</tbody></table></div>
<h2>Three things the chart does not show</h2>
<ol><li><strong>Letters change shape.</strong> Most letters join to the next one, and look different at the start, middle and end of a word. For example, {U("ب")} becomes {U("بـ")} at the start of a word.</li>
<li><strong>Some letters never join forward.</strong> {U("ا")}, {U("د")}, {U("ڈ")}, {U("ذ")}, {U("ر")}, {U("ڑ")}, {U("ز")}, {U("ژ")} and {U("و")} do not join to the letter after them.</li>
<li><strong>Short vowels are usually not written.</strong> {U("تب")} is only t and b. You read it as "tab" because you know the word.</li></ol>
<h2>Several letters, one sound</h2>
<p>Urdu has four letters for the z sound and three for s. They come from Arabic words, and you learn them word by word.</p>
<p><a class="btn" href="/urdu/lesson">Read your first words</a></p>''')
PAGES["understand-urdu-cannot-read"] = dict(title="I understand Urdu but cannot read it: where to start", desc="If you can follow spoken Urdu but not the script, you already have the hard part. Here is a simple order for learning to read Urdu.", h1="I understand Urdu but I cannot read it. Where do I start?", body=f'''
<p>Start with the letters inside words you already know. You do not need vocabulary lists or grammar first, because you already have the words.</p>
<h2>A simple order</h2>
<ol><li><strong>Learn a few letters at a time.</strong> Four letters are enough to read words such as {U("بات")} (baat) and {U("آپ")} (aap).</li>
<li><strong>Read real words straight away.</strong> A word you know confirms that you read it correctly.</li>
<li><strong>Learn how letters join.</strong> Each letter has a shape for the start, middle and end of a word.</li>
<li><strong>Read in Nastaliq early.</strong> It is the style used in Urdu books and newspapers. Many apps teach a plainer style, and printed Urdu then looks unfamiliar.</li>
<li><strong>Leave the rare letters for later.</strong> Letters such as {U("ژ")} appear in few words.</li></ol>
<h2>What makes Urdu reading hard</h2>
<ul><li>Short vowels are not written, so you guess from the word.</li><li>Several letters share one sound.</li><li>Nastaliq stacks letters on a slope, so words look different from typed letters.</li></ul>
<p>Knowing the spoken language helps with all three, because you can recognise the word once you have most of its letters.</p>
<p><a class="btn" href="/urdu/lesson">Try the first lesson</a></p>''')
PAGES["roman-urdu-to-urdu-script"] = dict(title="From Roman Urdu to Urdu script: how the letters match", desc="If you type Urdu in English letters, see how common Roman Urdu words look in Urdu script, and why the script is not a letter-for-letter swap.", h1="From Roman Urdu to Urdu script", body=f'''
<p>Roman Urdu is Urdu typed in English letters, as in "aap kaise hain". Moving to the script is mostly learning which letter carries each sound, and which vowels are left out.</p>
<div class="tw"><table><thead><tr><th>Roman Urdu</th><th>Urdu script</th><th>Meaning</th></tr></thead><tbody>{"".join(f'<tr><td>{r}</td><td class="ur" lang="ur">{w}</td><td>{m}</td></tr>' for w, r, m in WORDS)}</tbody></table></div>
<h2>Why it is not a letter-for-letter swap</h2>
<ul><li><strong>Short vowels drop out.</strong> "tab" has three letters in Roman Urdu and two in script: {U("تب")}.</li>
<li><strong>One Roman letter can be several Urdu letters.</strong> "t" may be {U("ت")} or {U("ٹ")}, and "z" may be one of four letters.</li>
<li><strong>Roman spelling is not fixed.</strong> People write "kaise", "kese" and "kaisay". The script has one spelling.</li></ul>
<p><a class="btn" href="/urdu/lesson">Read these words in script</a></p>''')
PAGES["privacy"] = dict(title="Privacy notice for the Urdu reading course", desc="What we collect when you leave your email for news about the Urdu reading course, who handles it, and how to have it removed.", h1="Privacy notice", body='''
<p>CodeBaxh LLC, a company registered in Missouri, United States, runs these pages. Last changed: January 2, 2027.</p>
<h2>What we collect</h2>
<p>If you leave your email address, we keep it to send you one message when more lessons are ready. We do not sell it or use it for advertising. We also use your internet address for a few minutes to stop misuse of the form.</p>
<p>The lesson runs in your browser. It does not send us your answers.</p>
<h2>Who else handles it</h2>
<p>The company that hosts this website, the service that sends its email, and Google, because our inbox is a Gmail account. They may process your email address in the United States and other countries.</p>
<h2>How long we keep it</h2>
<p>Until we have sent that message, and for no longer than 12 months.</p>
<h2>Your choices</h2>
<p>To have your email address removed, or to ask what we hold, write to <a href="mailto:support@codebaxh.com">support@codebaxh.com</a>. Depending on where you live, you may have other rights, and you can complain to your local privacy authority.</p>''')
LESSON_JS = "const WORDS=" + json.dumps(WORDS, ensure_ascii=False) + ";\n" + open("lesson.js").read()
links = "".join(f'<li><a href="{url(k)}">{html.escape(p["h1"])}</a></li>' for k, p in PAGES.items())
SEND = """<script>document.getElementById("join").addEventListener("submit",async function(e){e.preventDefault();var f=e.target,m=f.querySelector("#msg"),b=f.querySelector("button");b.disabled=true;try{var r=await fetch(f.action,{method:"POST",body:new FormData(f)});var o=await r.json();m.textContent=o.message;if(o.ok)f.reset()}catch{m.textContent="Your email was not sent. Check your connection and try again."}finally{b.disabled=false}})</script>"""
DRAFT = '<script>document.addEventListener("submit",function(e){e.preventDefault();e.target.querySelector("#msg").textContent="This is a draft page. Nothing was sent."})</script>'
BAR = "" if LIVE else '<div class="draft">Draft for review. Nothing is sent.</div>'
ROBOTS = "" if LIVE else '<meta name="robots" content="noindex,nofollow">'
for old in os.listdir(OUT):
    if old.endswith(".html"): os.remove(f"{OUT}/{old}")
for slug, p in PAGES.items():
    js = f"<script>{LESSON_JS}</script>" if slug == "lesson" else (SEND if LIVE else DRAFT) if slug == "index" else ""
    t, d, u = html.escape(p["title"]), html.escape(p["desc"]), SITE + url(slug)
    open(f"{OUT}/{slug}.html", "w").write(f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">{ROBOTS}<title>{t}</title><meta name="description" content="{d}"><link rel="canonical" href="{u}"><meta property="og:title" content="{t}"><meta property="og:description" content="{d}"><meta property="og:url" content="{u}"><meta property="og:type" content="website"><link rel="stylesheet" href="/urdu/style.css"></head><body>
{BAR}<header class="top"><div class="wrap"><a class="brand" href="/urdu/">{NAME}</a><nav><a href="/urdu/lesson">First lesson</a><a href="/urdu/urdu-alphabet-chart">Alphabet</a></nav></div></header>
<main class="wrap"><h1>{html.escape(p["h1"])}</h1>{p["body"]}</main><footer><div class="wrap"><ul>{links}</ul><p>Made by <a href="/">CodeBaxh LLC</a>. Questions: <a href="mailto:support@codebaxh.com">support@codebaxh.com</a></p></div></footer>{js}</body></html>''')
open(OUT + "/style.css", "w").write(open("style.css").read())
os.makedirs(OUT + "/fonts", exist_ok=True)
for f in os.listdir("fonts"): shutil.copyfile("fonts/" + f, f"{OUT}/fonts/{f}")
paths = [url(k) for k in PAGES] if LIVE else []
open("../../src/content/urdu.ts", "w").write("/** Written by scripts/urdu/build.py. Empty until the pages are launched. */\nexport const urduPaths: string[] = " + json.dumps(paths, indent=2) + ";\n")
print(len(PAGES), "pages,", "LIVE" if LIVE else "draft")
