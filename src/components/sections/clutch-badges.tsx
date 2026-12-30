import Image from "next/image";
import { ArrowUpRight } from "lucide-react";
import { Reveal } from "@/components/ui/reveal";
import { clutchBadges, clutchProfile } from "@/content/testimonials";
import { cn } from "@/lib/utils";

/** The company's Clutch badges, with a link to the profile they come from. */
export function ClutchBadges({ className }: { className?: string }) {
  return (
    <Reveal className={cn("border-t border-line pt-12 text-center", className)}>
      <h3 className="text-xl font-semibold">Top 15 on Clutch in our US home region</h3>
      <p className="mx-auto mt-3 max-w-xl text-muted">
        Clutch ranked CodeBaxh in the top 15 of these four 2026 lists for Missouri and Kansas City.
      </p>
      <ul className="mx-auto mt-8 grid max-w-3xl grid-cols-2 justify-items-center gap-6 sm:grid-cols-4">
        {clutchBadges.map((b) => (
          <li key={b.src}>
            <Image src={b.src} alt={b.alt} width={800} height={864} sizes="144px" className="h-auto w-32 sm:w-36" />
          </li>
        ))}
      </ul>
      <a
        href={clutchProfile.url}
        target="_blank"
        rel="noopener noreferrer"
        className="mt-6 inline-flex min-h-11 items-center gap-1.5 font-medium text-accent-text hover:underline"
      >
        See our Clutch profile <ArrowUpRight aria-hidden className="size-4" />
        <span className="sr-only">(opens in a new tab)</span>
      </a>
    </Reveal>
  );
}
