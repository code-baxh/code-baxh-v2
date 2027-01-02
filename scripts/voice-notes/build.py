"""Builds public/voice-notes/*.html from content/*.md. Run: python3 scripts/voice-notes/build.py

While LIVE is False every page is hidden from search engines, says it is a draft,
stays out of the sitemap, and its form sends nothing.
"""
import glob, html, json, os, re, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
LIVE = True  # False hides every page again and closes the form
SPANISH_CHECKED = True  # checked for grammar and meaning on 2 January 2027; no native speaker has read it yet
TRANSCRIBER = "Cloudflare"  # the service that processes recordings, named in the privacy notice
SAMPLE_CHECKER = True  # the owner confirmed on 2 January 2027 that a Spanish speaker corrects each sample
if LIVE and not SAMPLE_CHECKER and "--test" not in sys.argv:
    sys.exit("A Spanish speaker must pass the practice check first: then set SAMPLE_CHECKER to True.")
ROOT, OUT, BASE = "../..", "../../public/voice-notes", "/voice-notes"
SITE = "https://codebaxh.com"
NAME = "CodeBaxh Voice Notes"
def url(slug): return BASE if slug == "index" else f"{BASE}/{slug}"
ROWS = [
 ("1","May 12, 2026","9:14 AM","Marta","Hola, don Luis. Este... le aviso que otra vez está goteando el techo de la cocina.","Hello, Mr. Luis. Um... I'm letting you know that the kitchen ceiling is leaking again.","","0:06"),
 ("2","May 12, 2026","9:31 AM","Luis","Sí, ya vi las fotos. Mañana le mando al plomero, sin falta.","Yes, I saw the photos already. I'll send you the plumber tomorrow, without fail.","","0:04"),
 ("3","May 13, 2026","6:02 PM","Marta","Nadie vino hoy. Ya van tres sem-, tres semanas con esto.","No one came today. It's been three we-, three weeks of this now.","","0:04"),
 ("4","May 13, 2026","6:20 PM","Luis","Mire, si no le gusta, se lo descuento de la renta de junio y ya.","Look, if you don't like it, I'll deduct it from the June rent and that's that.","Check: the message does not say what \"it\" is.","0:04"),
]
e = html.escape
def demo(lang):
    es = lang == "es"
    H = ("Fecha y voz","Español","Inglés (borrador)") if es else ("Date and speaker","Spanish, as spoken","English (draft)")
    tag = "Ejemplo inventado" if es else "Invented example"
    o = [f'<div class="rec"><span class="tag">{tag}</span><div class="sheet"><div class="r h"><div class="n"></div><div>{H[0]}</div><div>{H[1]}</div><div>{H[2]}</div></div>']
    for n,d,t,s,a,b,q,_ in ROWS:
        q = f'<span class="q">{e(q)}</span>' if q else ""
        o.append(f'<div class="r"><div class="n">{n}</div><div class="w"><b>{s}</b> {d[:-6]}, {t}</div><div class="s" lang="es"><span class="lab">{H[1]}</span>{e(a)}</div><div class="e" lang="en"><span class="lab">{H[2]}</span>{e(b)}{q}</div></div>')
    return "".join(o) + "</div></div>"
CTA = {"en":'<div class="cta"><p><strong>Have a Spanish voice note you need to understand?</strong> Send up to 2 minutes and get a draft PDF with the Spanish and English side by side.</p><a class="btn" href="/voice-notes#try-it-free">Get a free sample</a></div>',
       "es":'<div class="cta"><p><strong>¿Tiene un audio en español?</strong> Envíe hasta 2 minutos y reciba un borrador en PDF. El formulario está en inglés.</p><a class="btn" href="/voice-notes#try-it-free">Pedir una muestra gratis</a></div>'}
FORM = '''<form id="sample" method="post" action="/api/voice-sample" enctype="multipart/form-data"><label for="em">Your email</label><input id="em" name="email" maxlength="200" type="email" autocomplete="email" required>
<label for="au">Audio file, up to 2 minutes and 4 MB</label><input id="au" name="audio" type="file" accept="audio/*,.opus,.ogg,.m4a,.mp3,.wav" required>
<label for="dt">Who is speaking, and when was it sent? (optional)</label><input id="dt" name="details" maxlength="300" type="text" autocomplete="off">
<label class="ck"><input type="checkbox" name="allowed" value="yes" required><span>I am allowed to share this recording.</span></label>
<label class="ck"><input type="checkbox" name="understood" value="yes" required><span>I understand that Cloudflare, an outside service, will process the audio, that a Spanish speaker will listen to it, and that the English is a draft.</span></label>
<div hidden><label for="ws">Leave this empty</label><input id="ws" name="website" tabindex="-1" autocomplete="off"></div>
<button type="submit">Send my sample</button><p id="msg" role="status"></p>
<small>We use the recording only to make your sample. We delete the audio and the PDF from our systems within 7 days of sending it to you. Please do not send recordings of children or anything that could put someone in danger. Read the <a href="/voice-notes/privacy">privacy notice</a>.</small></form>'''
STMT = '''<div class="stmt"><p><strong>Translator's certification</strong></p>
<p>I, [full name], am fluent in Spanish and English. My qualifications are: [certificates, training or years of experience].</p>
<p>I [translated / reviewed and corrected] the attached document, titled [title], dated [date], with [number] pages.</p>
<p>I listened to these recordings in full: [list each audio file name].</p>
<p>The Spanish text is a complete and accurate record of the speech I could hear. Parts I could not hear are marked. The English text is a complete and accurate translation of the Spanish text.</p>
<p>I have no personal interest in this case. [Delete if this is not true, and explain.]</p>
<p>[Add the oath or declaration wording your court requires.]</p>
<p>Signature: ____________________&nbsp;&nbsp; Date: ______________</p><p>Name, address and phone or email: ____________________</p></div>'''
def local(h):
    if re.match(r"(https?|mailto):", h): return h
    if h.endswith(".pdf"): return f"{BASE}/{os.path.basename(h)}"
    slug, _, a = h.partition("#"); return url(slug.replace(".html","")) + ("#"+a if a else "")
def inline(s):
    s = e(s, quote=False)
    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", lambda m: f'<a href="{local(m[2])}">{m[1]}</a>', s)
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
slug = lambda s: re.sub(r"[^\w]+","-",s.lower()).strip("-")
def render(md, lang):
    out, L, i = [], md.strip().split("\n"), 0
    while i < len(L):
        s = L[i].strip()
        if not s: i += 1; continue
        m = re.match(r"(#+) (.*)", s)
        if m: out.append(f'<h{len(m[1])} id="{slug(m[2])}">{inline(m[2])}</h{len(m[1])}>')
        elif s == "<demo/>": out.append(demo(lang))
        elif s == "<cta/>": out.append(CTA[lang])
        elif s == "<form/>": out.append(FORM)
        elif s == "<statement/>": out.append(STMT)
        elif s[0] == "|":
            rows = []
            while i < len(L) and L[i].startswith("|"): rows.append([c.strip() for c in L[i].strip()[1:-1].split("|")]); i += 1
            b = "".join("<tr>"+"".join(f"<td>{inline(c) or '&nbsp;'}</td>" for c in r)+"</tr>" for r in rows[2:])
            out.append('<div class="tw" tabindex="0"><table><thead><tr>'+"".join(f"<th>{inline(c)}</th>" for c in rows[0])+f"</tr></thead><tbody>{b}</tbody></table></div>"); continue
        elif re.match(r"(- |\d+\. )", s):
            t = "ul" if s[0] == "-" else "ol"; items = []
            while i < len(L) and re.match(r"(- |\d+\. )", L[i].strip()): items.append("<li>"+inline(re.sub(r"^(- |\d+\. )","",L[i].strip()))+"</li>"); i += 1
            out.append(f"<{t}>{''.join(items)}</{t}>"); continue
        else: out.append(f"<p>{inline(s)}</p>")
        i += 1
    return "\n".join(out)
pages = []
for f in glob.glob("content/*.md"):
    _, fm, body = open(f).read().split("---\n", 2)
    p = dict(l.split(": ",1) for l in fm.strip().split("\n")); p["slug"] = os.path.basename(f)[:-3]
    if LIVE and p["lang"] == "es" and not SPANISH_CHECKED: continue
    p["body"] = render(body.replace("<transcriber/>", TRANSCRIBER), p["lang"]); pages.append(p)
pages.sort(key=lambda p: (p["slug"] != "index", p["slug"] == "privacy", p["lang"] != "en", p["slug"]))
links = "".join(f'<li><a href="{url(p["slug"])}">{e(p["h1"])}</a></li>' for p in pages)
BAR = "" if LIVE else '<div class="draft">Draft for review. The form does not send anything.</div>'
JS = '<script src="/voice-notes/form.js" defer></script>' if LIVE else '<script>document.addEventListener("submit",function(v){v.preventDefault();v.target.querySelector("#msg").textContent="This is a draft page. Nothing was sent."})</script>'
def shell(p):
    note = "Información general. No es asesoría legal." if p["lang"]=="es" else "General information, not legal advice. Rules differ by court, so check yours."
    return f'''{BAR}<header class="top"><div class="wrap"><a class="brand" href="/voice-notes">{NAME}</a><nav><a href="/voice-notes/sample-voice-note-record.pdf">Sample PDF</a><a href="/voice-notes#try-it-free">Free sample</a></nav></div></header>
<main class="wrap"><h1>{e(p["h1"])}</h1>{p["body"]}</main><footer><div class="wrap"><p>{note}</p><ul>{links}</ul><p>Made by <a href="/">CodeBaxh LLC</a>. Questions: <a href="mailto:support@codebaxh.com">support@codebaxh.com</a></p></div></footer>'''
for old in glob.glob(OUT + "/*.html"): os.remove(old)
robots = "" if LIVE else '<meta name="robots" content="noindex,nofollow">'
for p in pages:
    # The host serves the first page with a closing slash, so search engines are given that address.
    u, t, d = SITE + url(p["slug"]) + ("/" if p["slug"] == "index" else ""), e(p["title"]), e(p["desc"])
    open(f'{OUT}/{p["slug"]}.html',"w").write(f'''<!DOCTYPE html><html lang="{p["lang"]}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">{robots}<title>{t}</title><meta name="description" content="{d}"><link rel="canonical" href="{u}"><meta property="og:title" content="{t}"><meta property="og:description" content="{d}"><meta property="og:url" content="{u}"><meta property="og:type" content="website"><link rel="stylesheet" href="/voice-notes/style.css"></head><body>{shell(p)}{JS if p["slug"]=="index" else ""}</body></html>''')
open(OUT + "/style.css","w").write(open("style.css").read())
paths = [url(p["slug"]) + ("/" if p["slug"] == "index" else "") for p in pages] if LIVE else []
open(ROOT + "/src/content/voice-notes.ts","w").write("/** Written by scripts/voice-notes/build.py. Empty until the pages are launched. */\nexport const voiceNotePaths: string[] = " + json.dumps(paths, indent=2) + ";\n")
print(len(pages), "pages,", "LIVE" if LIVE else "draft")
