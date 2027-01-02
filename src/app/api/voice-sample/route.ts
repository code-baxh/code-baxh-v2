import { z } from "zod";
import { voiceNotePaths } from "@/content/voice-notes";
import { sendVoiceSample } from "@/lib/email";
import { rateLimit } from "@/lib/rate-limit";

/** Kept under the request size limit of the serverless host. */
const MAX_BYTES = 4 * 1024 * 1024;
const TYPES = /\.(opus|ogg|oga|m4a|mp3|wav|aac|amr|mp4)$/i;

const answer = (status: number, message: string) => Response.json({ ok: status === 200, message }, { status });

/** Free sample form on /voice-notes: emails one short recording to the team. Nothing is stored here. */
export async function POST(request: Request) {
  // Closed until the pages are launched.
  if (voiceNotePaths.length === 0) return answer(404, "This form is not open yet.");
  if (request.headers.get("sec-fetch-site") === "cross-site") return answer(403, "Please use the form on our website.");
  // Checked before the body is read, so an oversized upload is refused early.
  if (Number(request.headers.get("content-length") ?? 0) > MAX_BYTES + 20_000)
    return answer(413, "That file is over 4 MB. Please send a shorter recording.");

  const ip = request.headers.get("x-forwarded-for")?.split(",")[0]?.trim() || request.headers.get("x-real-ip") || "unknown";
  if (!rateLimit(`voice:${ip}`, 5)) return answer(429, "Too many requests from this network. Please try again in a few minutes.");

  let form: FormData;
  try {
    form = await request.formData();
  } catch {
    return answer(400, "We could not read the form. Please try again.");
  }
  // A filled honeypot is a bot: report success and send nothing.
  if (form.get("website")) return answer(200, "Thank you.");

  const email = z.email().max(200).safeParse(form.get("email"));
  if (!email.success) return answer(400, "Please check your email address.");
  if (form.get("allowed") !== "yes" || form.get("understood") !== "yes") return answer(400, "Please tick both boxes.");

  const audio = form.get("audio");
  if (!(audio instanceof File) || audio.size === 0) return answer(400, "Please choose an audio file.");
  if (audio.size > MAX_BYTES) return answer(413, "That file is over 4 MB. Please send a shorter recording.");
  const ext = audio.name.match(TYPES)?.[0].toLowerCase();
  if (!ext) return answer(400, "Please send an audio file, such as .opus, .m4a or .mp3.");

  // The original name often holds the date, so it is kept, without unusual characters.
  const stem = audio.name.slice(0, -ext.length).replace(/[^\p{L}\p{N} ._-]/gu, "").slice(-80).trim() || "voice-note";
  const details = String(form.get("details") ?? "").trim().slice(0, 300);

  try {
    await sendVoiceSample({
      email: email.data,
      filename: stem + ext,
      details,
      content: Buffer.from(await audio.arrayBuffer()),
    });
    return answer(200, "Thank you. We have your recording and will email you the sample.");
  } catch (err) {
    console.error("[voice-sample] sending failed:", err);
    return answer(502, "Your recording was not sent because of a problem on our side. Please try again later.");
  }
}
