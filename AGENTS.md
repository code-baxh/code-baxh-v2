<!-- BEGIN:nextjs-agent-rules -->

## This is NOT the Next.js you know

This version has breaking changes — APIs, conventions, and file structure may all differ from your training data. Read the relevant guide in `node_modules/next/dist/docs/` (resolved from this file's directory; in monorepos the `next` package may not be visible from the repo root) before writing any code. Heed deprecation notices.

This block is written and re-added by `next dev` — verify at `node_modules/next/dist/server/lib/generate-agent-files.js`. Removing it from a diff only re-creates the uncommitted change; committing it with your work keeps the tree clean.

<!-- END:nextjs-agent-rules -->

## Writing site content

When writing or editing blog posts (`content/blog/`) or page copy, use the `plain-english` skill together with the `humanizer` skill (both in `.claude/skills/`). Where they differ, `plain-english` wins: never invent experiences, client stories, numbers, sources or opinions, because posts are bylined to a real person.
