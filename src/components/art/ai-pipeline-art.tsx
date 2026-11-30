import { FileText, MessageSquareText, ShieldCheck } from "lucide-react";
import { TechLogo } from "@/components/ui/tech-logo";
import { stackLogos } from "@/content/stack-icons";
import { cn } from "@/lib/utils";

const stages = [
  {
    title: "Your data",
    note: "Documents, help centre, CRM and tickets",
    chips: ["Docs", "CRM", "Tickets"],
    icon: FileText,
  },
  {
    title: "Retrieval",
    note: "Indexed so every answer can cite its source",
    logos: ["PostgreSQL", "Qdrant"],
  },
  {
    title: "Model",
    note: "Chosen per task, swappable by configuration",
    logos: ["Claude", "Gemini", "OpenAI"],
  },
  {
    title: "Guardrails and evals",
    note: "Scored against real questions before launch",
    chips: ["Evals", "Citations", "Approvals"],
    icon: ShieldCheck,
  },
  {
    title: "Answer or action",
    note: "A cited answer, or an action a person approves",
    chips: ["Cited answer", "Approved action"],
    icon: MessageSquareText,
  },
] as const;

/**
 * How we build an AI feature, as a diagram: the same pipeline the AI services and guides
 * describe. Replaces a stock "AI" image with something specific to how the work is done.
 */
export function AiPipelineArt({ className }: { className?: string }) {
  return (
    <figure
      className={cn(
        "blueprint relative overflow-hidden rounded-[var(--radius-card)] border border-line bg-[#070a11] p-6 text-white sm:p-8",
        className,
      )}
    >
      <div aria-hidden className="absolute inset-0 bg-[radial-gradient(60%_50%_at_85%_0%,rgb(250_184_30/0.16),transparent)]" />
      <figcaption className="relative font-mono text-[0.6875rem] uppercase tracking-[0.16em] text-[#fab81e]">
        How we build an AI feature
      </figcaption>
      <ol className="relative mt-6">
        {stages.map((s, i) => (
          <li key={s.title} className="relative flex gap-4 pb-5 last:pb-0">
            {i < stages.length - 1 ? (
              <span aria-hidden className="absolute left-[1.125rem] top-10 bottom-0 w-px bg-gradient-to-b from-[#fab81e]/70 to-[#fab81e]/10" />
            ) : null}
            <span className="relative inline-flex size-9 shrink-0 items-center justify-center rounded-full border border-[#fab81e]/40 bg-[#fab81e]/10 font-mono text-xs text-[#fab81e]">
              {i + 1}
            </span>
            <div className="min-w-0 flex-1">
              <p className="font-medium">{s.title}</p>
              <p className="mt-0.5 text-sm text-white/60">{s.note}</p>
              <div className="mt-2.5 flex flex-wrap items-center gap-2">
                {"logos" in s
                  ? s.logos.map((t) => (
                      <span key={t} className="inline-flex items-center gap-2 rounded-full border border-white/12 bg-white/[0.05] py-1 pl-1 pr-3 text-xs">
                        <TechLogo logo={stackLogos[t]} title={t} className="size-7" />
                        {t}
                      </span>
                    ))
                  : s.chips.map((t) => (
                      <span key={t} className="inline-flex items-center gap-1.5 rounded-full border border-white/12 bg-white/[0.05] px-3 py-1 text-xs">
                        <s.icon aria-hidden className="size-3.5 text-[#fab81e]" />
                        {t}
                      </span>
                    ))}
              </div>
            </div>
          </li>
        ))}
      </ol>
    </figure>
  );
}
