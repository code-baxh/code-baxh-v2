#!/usr/bin/env python3
"""Turns Spanish voice notes into the draft PDF for the free sample.

  python3 make_sample.py FOLDER          writes FOLDER/result/check.html
  (a Spanish speaker opens check.html, listens, corrects and saves;
   put their draft-checked.json into FOLDER/result)
  python3 make_sample.py FOLDER --pdf    writes FOLDER/result/voice-note-record.pdf

The audio and text go to Cloudflare Workers AI through your own wrangler login.
Needs ffmpeg, Node and Google Chrome.
"""
import argparse, base64, datetime, hashlib, html, json, pathlib, re, signal, subprocess, sys, tempfile, time, urllib.error, urllib.request

HERE = pathlib.Path(__file__).resolve().parent
AUDIO = {".opus", ".ogg", ".oga", ".m4a", ".mp3", ".wav", ".aac", ".amr", ".mp4"}
PORT, WRANGLER = 8797, "wrangler@4.177.0"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
# Words whose meaning changes by country. The note is added even when both translations agree.
REGIONAL = {
    r"jef[ae]s?": '"jefe" or "jefa" is boss, and in Mexico it can also mean father or mother.',
    r"ahorita": '"ahorita" can mean right now, soon, or later, depending on the speaker.',
    r"guaguas?": '"guagua" is a bus in the Caribbean and a baby in parts of South America.',
    r"coge[rs]?|cogí|cogió|cogiste": '"coger" is to take or catch in some countries and a vulgar word for sex in others.',
}


def stop(msg):
    sys.exit(f"Stopped: {msg}")


def clock(sec):
    return f"{int(sec) // 60}:{int(sec) % 60:02d}"


def run(args):
    p = subprocess.run(args, capture_output=True)
    if p.returncode:
        stop(f"{args[0]} failed: {p.stderr.decode(errors='replace')[-300:]}")
    return p.stdout


def post(path, body):
    req = urllib.request.Request(f"http://127.0.0.1:{PORT}{path}", json.dumps(body).encode(), {"content-type": "application/json"})
    try:
        return json.load(urllib.request.urlopen(req, timeout=180))
    except urllib.error.HTTPError as e:
        stop(f"Cloudflare step failed: {e.read().decode(errors='replace')[:300]}")


def answers():
    try:
        return urllib.request.urlopen(f"http://127.0.0.1:{PORT}/", timeout=2).read() == b"ready"
    except OSError:
        return False


def start_helper(log):
    if answers():
        stop(f"port {PORT} is already in use. Close the other copy first.")
    p = subprocess.Popen(["npx", "--yes", WRANGLER, "dev", "--port", str(PORT), "--ip", "127.0.0.1"], cwd=HERE, stdout=log, stderr=log, stdin=subprocess.DEVNULL, start_new_session=True)
    for _ in range(90):
        if answers():
            return p
        if p.poll() is not None:
            break
        time.sleep(0.5)
    stop_helper(p)
    log.seek(0)
    stop("the Cloudflare helper did not start. Run 'npx wrangler login' and try again.\n" + log.read()[-500:])


def stop_helper(p):
    import os
    if p.poll() is None:
        os.killpg(p.pid, signal.SIGTERM)
        p.wait(15)


def pieces(segments):
    """Joins speech segments into rows of about 20 seconds, ending at the end of a sentence where possible."""
    rows, cur = [], None
    for s in segments:
        text = s["text"].strip()
        if not text:
            continue
        unsure = s.get("avg_logprob", 0) < -0.45 or s.get("no_speech_prob", 0) > 0.5 or s.get("compression_ratio", 1) > 2.4
        if cur and (cur["end"] - cur["start"] > 20 or (s["end"] - cur["start"] > 20 and re.search(r"[.?!]$", cur["text"])) or unsure != cur["unsure"]):
            rows.append(cur)
            cur = None
        if cur:
            cur["text"] += " " + text
            cur["end"] = s["end"]
        else:
            cur = {"start": s["start"], "end": s["end"], "text": text, "unsure": unsure}
    return rows + ([cur] if cur else [])


def make_draft(files, out):
    audio = []
    draft = {"checked_by_spanish_speaker": False, "people": "Not given", "source": "Audio files sent by email", "recordings": [], "rows": []}
    with tempfile.TemporaryFile("w+") as log:
        helper = start_helper(log)
        try:
            for i, f in enumerate(files, 1):
                sec = float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)]) or 0)
                if sec > 600:
                    stop(f"{f.name} is longer than 10 minutes.")
                with tempfile.TemporaryDirectory() as tmp:  # a real file, so the player shows the right length
                    small = pathlib.Path(tmp) / "a.mp3"
                    run(["ffmpeg", "-v", "error", "-i", str(f), "-vn", "-ac", "1", "-ar", "16000", "-b:a", "64k", str(small)])
                    mp3 = small.read_bytes()
                audio.append("data:audio/mpeg;base64," + base64.b64encode(mp3).decode())
                heard = post("/hear", {"audio": base64.b64encode(mp3).decode()})
                draft["recordings"].append({"file": f.name, "length": clock(round(sec)), "sha256": hashlib.sha256(f.read_bytes()).hexdigest()})
                found = pieces(heard.get("segments") or [])
                if not found:
                    found = [{"start": 0, "text": "[no speech found]", "unsure": True}]
                for p in found:
                    draft["rows"].append({"n": len(draft["rows"]) + 1, "recording": i, "at": clock(p["start"]), "date": "", "speaker": "", "spanish": p["text"], "english": "", "check": "", "unsure": p["unsure"]})
                print(f"Heard {f.name} ({clock(round(sec))})")
            speech = [r for r in draft["rows"] if r["spanish"] != "[no speech found]"]
            # Small groups keep each request short, and every row still sees its neighbours.
            for k in range(0, len(speech), 12):
                part = speech[k : k + 12]
                got = post("/translate", {"rows": [{"n": r["n"], "spanish": r["spanish"]} for r in part]})["rows"]
                for r, g in zip(part, got):
                    notes = [g["check"]] if g["check"] else []
                    notes += [n for w, n in REGIONAL.items() if re.search(rf"\b(?:{w})\b", r["spanish"], re.I)]
                    if r["unsure"]:
                        notes.append("The sound was unclear here.")
                    r.update(english=g["english"], check=" ".join(notes), other_translation=g["other"])
        finally:
            stop_helper(helper)
    for r in draft["rows"]:
        r.pop("unsure")
        if r["spanish"] == "[no speech found]":
            r.update(english="[no speech found]", check="The sound was unclear here.")
    out.mkdir(exist_ok=True)
    path = out / "draft.json"
    path.write_text(json.dumps(draft, indent=2, ensure_ascii=False))
    data = json.dumps({"draft": draft, "audio": audio}, ensure_ascii=False).replace("<", "\\u003c")
    (out / "check.html").write_text((HERE / "check.html").read_text().replace("__DATA__", data))
    (out / "draft-checked.json").unlink(missing_ok=True)
    print(f"\n{len(draft['rows'])} rows, {sum(bool(r['check']) for r in draft['rows'])} with notes.")
    print(f"Next: a Spanish speaker opens {out / 'check.html'}, corrects it and saves.")
    print(f"Put the saved draft-checked.json into {out}, then run this again with --pdf.")


CSS = """@page{size:Letter;margin:.8in .8in .85in;@bottom-left{content:"DRAFT. Not checked by a professional translator.";font:9pt Georgia;color:#4f5b70}@bottom-right{content:"Page " counter(page) " of " counter(pages);font:9pt Georgia;color:#4f5b70}}
body{font:11pt/1.45 Charter,Georgia,serif;color:#14213a;margin:0}h1{font-size:21pt;line-height:1.15;margin:0 0 6pt}h2{font-size:14pt;margin:22pt 0 6pt}
.tag{display:inline-block;background:#ffd84a;font-weight:bold;padding:3pt 9pt;margin-bottom:12pt}table{border-collapse:collapse;width:100%}th,td{text-align:left;vertical-align:top;padding:7pt 8pt;border-bottom:.6pt solid #b9c6da;overflow-wrap:anywhere}th{border-bottom:1.4pt solid #14213a}td{orphans:3;widows:3}h2{break-after:avoid}
.n{width:20pt;text-align:right;border-right:2.5pt double #c8505a}.q{border-left:3pt solid #ffd84a;padding-left:6pt;margin:5pt 0 0;font-size:10pt}.fp{font:8.5pt/1.4 Menlo,monospace}.brk{break-before:page}.sig p{margin:0 0 11pt}dl{display:grid;grid-template-columns:120pt 1fr;gap:4pt 10pt}dt{font-weight:bold}dd{margin:0}*{-webkit-print-color-adjust:exact}"""


def make_pdf(files, out):
    first, path = out / "draft.json", out / "draft-checked.json"
    if not first.exists():
        stop("there is no draft yet. Run the first step without --pdf.")
    if not path.exists():
        stop(f"put the Spanish speaker's draft-checked.json into {out} first.")
    d = json.loads(path.read_text())
    if d.get("checked_by_spanish_speaker") is not True:
        stop("the Spanish speaker has not ticked the box that says everything was checked.")
    if d["recordings"] != json.loads(first.read_text())["recordings"]:
        stop("draft-checked.json belongs to different recordings.")
    now = {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in files}
    for r in d["recordings"]:
        if now.get(r["file"]) != r["sha256"]:
            stop(f"{r['file']} is missing or has changed since the draft was made.")
    e = html.escape
    many = {r["recording"] for r in d["rows"] if r["at"] != "0:00"}
    rows = ""
    for i, r in enumerate(d["rows"], 1):
        where = f"Recording {r['recording']}" + (f"<br>at {e(r['at'])}" if r["recording"] in many else "")
        note = f"<p class=q>Check: {e(r['check'])}</p>" if r["check"] else ""
        rows += f"<tr><td class=n>{i}</td><td>{where}<br>{e(r['date']) or 'Date not given'}</td><td>{e(r['speaker']) or 'Not named'}</td><td lang=es>{e(r['spanish'])}</td><td>{e(r['english'])}{note}</td></tr>"
    recs = "".join(f"<tr><td class=n>{i}</td><td>{e(r['file'])}</td><td>{e(r['length'])}</td><td class=fp>{r['sha256'][:32]}<br>{r['sha256'][32:]}</td></tr>" for i, r in enumerate(d["recordings"], 1))
    sign = (HERE.parent / "build.py").read_text().split("STMT = '''")[1].split("'''")[0].replace('class="stmt"', "")
    today = datetime.date.today()
    page = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Voice note record</title><style>{CSS}</style></head><body>
<span class="tag">Draft</span><h1>Voice note record</h1><p>Spanish recordings, written out, with a draft English translation.</p>
<dl><dt>People</dt><dd>{e(d['people'])}</dd><dt>Source</dt><dd>{e(d['source'])}</dd><dt>Made on</dt><dd>{today:%B} {today.day}, {today.year}</dd><dt>Status</dt><dd><b>Draft.</b> Software wrote the Spanish and the English, and a Spanish speaker corrected them. No professional translator has checked either one, and there may be mistakes.</dd></dl>
<h2>Messages</h2><table><thead><tr><th class=n></th><th style="width:88pt">Recording, date</th><th style="width:64pt">Speaker</th><th style="width:33%">Spanish, as heard</th><th style="width:33%">English (draft)</th></tr></thead><tbody>{rows}</tbody></table>
<h2>Marks used</h2><p><b>Hyphen after part of a word</b>: the speaker stopped in the middle of the word.<br><b>...</b>: a pause.<br><b>[unintelligible]</b>: the words could not be heard.<br><b>Yellow line</b>: a point for the translator to check.</p>
<h2>Recordings</h2><p>Each file has a SHA-256 fingerprint. If a file changes, its fingerprint changes too. The fingerprint does not show who made the recording or when.</p><table><thead><tr><th class=n></th><th>File</th><th>Length</th><th>Fingerprint</th></tr></thead><tbody>{recs}</tbody></table>
<div class="brk sig">{sign}<p><b>Left blank on purpose.</b> Only a translator who has checked every line against the audio should complete this page.</p></div></body></html>"""
    pdf = out / "voice-note-record.pdf"
    with tempfile.TemporaryDirectory() as tmp:
        src = pathlib.Path(tmp) / "record.html"
        src.write_text(page)
        run([CHROME, "--headless=new", "--disable-gpu", f"--user-data-dir={tmp}/chrome", "--no-pdf-header-footer", f"--print-to-pdf={pdf}", src.as_uri()])
    print(f"{pdf}\nDelete this folder within 7 days of sending the sample: {files[0].parent}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder", type=pathlib.Path)
    ap.add_argument("--pdf", action="store_true", help="make the PDF from the corrected draft")
    ap.add_argument("--again", action="store_true", help="replace an existing draft")
    a = ap.parse_args()
    folder = a.folder.expanduser().resolve()
    if not folder.is_dir():
        stop("that folder does not exist.")
    if any((p / ".git").exists() for p in [folder, *folder.parents]):
        stop("keep recordings outside the website project, so they cannot be published by mistake.")
    files = sorted(f for f in folder.iterdir() if f.suffix.lower() in AUDIO)
    if not files:
        stop("there are no audio files in that folder.")
    out = folder / "result"
    if a.pdf:
        make_pdf(files, out)
    elif (out / "draft.json").exists() and not a.again:
        stop("a draft is already there. Add --again to replace it and lose your corrections.")
    else:
        make_draft(files, out)


if __name__ == "__main__":
    main()
