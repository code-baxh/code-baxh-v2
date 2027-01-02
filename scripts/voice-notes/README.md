# Voice note pages

- `content/*.md` holds the page text. Run `python3 scripts/voice-notes/build.py` after a change.
- The pages stay hidden drafts until `LIVE` is set to `True` in `build.py`. The checks above it say what must be ready first.

## Making a free sample

1. Save the recording from the email into a new folder outside this project.
2. `python3 scripts/voice-notes/sample-tool/make_sample.py FOLDER`
3. Send `result/check.html` to the Spanish speaker. They open it in a browser, listen, correct and save. Put their `draft-checked.json` into `result/`. Testing showed mistakes that reverse who does what, so the tool refuses to go on without it. Ask them to delete both files afterwards.
4. `python3 scripts/voice-notes/sample-tool/make_sample.py FOLDER --pdf`
5. Read the PDF, then email it.
6. Within 7 days, delete the folder, the email with the recording, and the sent email with the PDF. Empty the bin too.

The tool uses your own `npx wrangler login`. It shares Cloudflare's free daily allowance with the Tracepeek server.
