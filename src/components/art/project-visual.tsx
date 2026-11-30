import { Fragment } from "react";
import Image from "next/image";
import { TechLogo } from "@/components/ui/tech-logo";
import { projectScreenshots } from "@/content/images";
import { layerTitles, stackLayers, stackLogos, type StackLayer } from "@/content/stack-icons";
import type { CaseStudy } from "@/content/types";
import { cn } from "@/lib/utils";

type Variant = "card" | "page";

/**
 * The picture for a case study: a real screenshot of the live product in a browser frame
 * when we have one, otherwise an architecture diagram drawn from the project's actual
 * stack. Both sit on the same dark blueprint panel, so the work grid looks consistent.
 */
export function ProjectVisual({ study, variant, priority }: { study: CaseStudy; variant: Variant; priority?: boolean }) {
  const shot = projectScreenshots[study.slug];
  return (
    <div className={cn("blueprint relative h-full w-full overflow-hidden bg-[#070a11]", variant === "page" && "rounded-[var(--radius-card)] border border-line")}>
      <div aria-hidden className="absolute inset-0 bg-[radial-gradient(55%_65%_at_80%_10%,rgb(250_184_30/0.14),transparent)]" />
      {shot ? (
        <BrowserShot src={shot.src} alt={variant === "page" ? shot.alt : ""} variant={variant} priority={priority} />
      ) : (
        <StackDiagram stack={study.stack} variant={variant} />
      )}
    </div>
  );
}

/** Browser frame with an empty address bar: client URLs are never shown. */
function BrowserShot({ src, alt, variant, priority }: { src: string; alt: string; variant: Variant; priority?: boolean }) {
  return (
    <div className={cn("absolute inset-0", variant === "card" ? "px-4 pt-4" : "px-4 pt-5 sm:px-12 sm:pt-10")}>
      <div className="relative flex h-full flex-col overflow-hidden rounded-t-lg border border-b-0 border-white/15 bg-white shadow-[0_20px_60px_-20px_rgb(0_0_0/0.8)]">
        <div className="flex h-7 shrink-0 items-center gap-1.5 border-b border-black/10 bg-[#eceef2] px-3">
          <span className="size-2 rounded-full bg-[#ff5f57]" />
          <span className="size-2 rounded-full bg-[#febc2e]" />
          <span className="size-2 rounded-full bg-[#28c840]" />
          <span aria-hidden className="ml-2 h-3.5 w-2/5 max-w-56 rounded bg-white" />
        </div>
        <div className="relative flex-1">
          <Image
            src={src}
            alt={alt}
            fill
            sizes={variant === "card" ? "(min-width: 1024px) 30vw, (min-width: 640px) 50vw, 100vw" : "(min-width: 1024px) 70vw, 100vw"}
            {...(priority ? { loading: "eager" as const, fetchPriority: "high" as const } : {})}
            className="object-cover object-top"
          />
        </div>
      </div>
    </div>
  );
}

const order: StackLayer[] = ["app", "api", "ai", "data"];

function StackDiagram({ stack, variant }: { stack: string[]; variant: Variant }) {
  const columns = order
    .map((layer) => ({ layer, items: stack.filter((t) => stackLayers[t] === layer) }))
    .filter((c) => c.items.length);
  const card = variant === "card";

  // Two grid rows (layer labels, then logos) filled column by column, so labels share a baseline
  // and the connectors line up with the first logo of each layer. On phones the page version
  // stacks the layers instead.
  return (
    <div
      role={card ? undefined : "img"}
      aria-label={card ? undefined : `Architecture: ${columns.map((c) => `${layerTitles[c.layer]}: ${c.items.join(", ")}`).join("; ")}`}
      aria-hidden={card || undefined}
      className={cn(
        "relative flex h-full justify-center",
        card ? "items-start px-5 pb-10 pt-6" : "items-center px-6 py-10 sm:px-10 sm:py-14",
      )}
    >
      <div
        className={cn(
          card
            ? "grid grid-flow-col grid-rows-[auto_auto] items-start justify-center gap-x-2 gap-y-2.5 sm:gap-x-3"
            : "flex flex-col items-center gap-6 sm:grid sm:grid-flow-col sm:grid-rows-[auto_auto] sm:items-start sm:gap-x-0 sm:gap-y-4",
        )}
      >
        {columns.map((c, i) => (
          <Fragment key={c.layer}>
            {i > 0 ? (
              <>
                <span aria-hidden className={card ? "" : "hidden sm:block"} />
                <span
                  aria-hidden
                  className={cn(
                    "h-px bg-gradient-to-r from-[#fab81e]/10 via-[#fab81e]/70 to-[#fab81e]/10",
                    card ? "mt-[1.125rem] w-4 sm:w-6" : "hidden sm:mt-[1.4rem] sm:block sm:w-12",
                  )}
                />
              </>
            ) : null}
            <p
              className={cn(
                "text-center font-mono uppercase tracking-[0.16em] text-white/55",
                card ? "text-[0.5625rem]" : "text-[0.6875rem]",
              )}
            >
              {layerTitles[c.layer]}
            </p>
            <ul className={cn("flex items-center", card ? "flex-col gap-1.5" : "-mt-3 flex-row flex-wrap justify-center gap-2 sm:mt-0 sm:flex-col")}>
              {(card ? c.items.slice(0, 3) : c.items).map((t) =>
                card ? (
                  <li key={t}>
                    <TechLogo logo={stackLogos[t]} title={t} />
                  </li>
                ) : (
                  <li
                    key={t}
                    className="inline-flex items-center gap-2.5 rounded-full border border-white/12 bg-white/[0.05] py-1.5 pl-1.5 pr-4 text-sm text-white"
                  >
                    <TechLogo logo={stackLogos[t]} title={t} />
                    {t}
                  </li>
                ),
              )}
            </ul>
          </Fragment>
        ))}
      </div>
    </div>
  );
}
