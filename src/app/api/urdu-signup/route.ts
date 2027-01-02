import { z } from "zod";
import { urduPaths } from "@/content/urdu";
import { sendUrduSignup } from "@/lib/email";
import { rateLimit } from "@/lib/rate-limit";

const answer = (status: number, message: string) => Response.json({ ok: status === 200, message }, { status });

/** Sign-up form on /urdu: emails the address to the team inbox. Nothing is stored here. */
export async function POST(request: Request) {
  // Closed until the pages are launched.
  if (urduPaths.length === 0) return answer(404, "This form is not open yet.");
  if (request.headers.get("sec-fetch-site") === "cross-site") return answer(403, "Please use the form on our website.");

  const ip = request.headers.get("x-forwarded-for")?.split(",")[0]?.trim() || request.headers.get("x-real-ip") || "unknown";
  if (!rateLimit(`urdu:${ip}`, 5)) return answer(429, "Too many requests from this network. Please try again in a few minutes.");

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

  try {
    await sendUrduSignup(email.data);
    return answer(200, "Thank you. We will write to you when more lessons open.");
  } catch (err) {
    console.error("[urdu-signup] sending failed:", err);
    return answer(502, "Your email was not saved because of a problem on our side. Please try again later.");
  }
}
