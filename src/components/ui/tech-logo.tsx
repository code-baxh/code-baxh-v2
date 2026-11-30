import Image from "next/image";
import type { StackLogo } from "@/content/stack-icons";
import { cn } from "@/lib/utils";

/**
 * A technology logo in its brand colour on a white disc, so dark logos stay visible on dark
 * panels. simple-icons glyphs load as static SVGs from /tool-icons/<slug>.svg (see
 * app/tool-icons/[icon]/route.ts); AWS gets a drawn mark and unbranded terms a monogram.
 */
export function TechLogo({ logo, title, className }: { logo: StackLogo | undefined; title: string; className?: string }) {
  return (
    <span
      title={title}
      className={cn("inline-flex size-9 shrink-0 items-center justify-center rounded-full bg-white shadow-sm", className)}
    >
      {!logo ? (
        <Monogram text={title.slice(0, 3)} />
      ) : "path" in logo ? (
        <Image src={`/tool-icons/${logo.slug}.svg`} alt="" width={18} height={18} unoptimized className="size-[48%]" />
      ) : "mark" in logo ? (
        <svg aria-hidden viewBox="0 0 24 24" className="size-[62%]">
          <text x="12" y="13" textAnchor="middle" fontFamily="Arial, sans-serif" fontWeight="700" fontSize="10" fill="#232F3E">
            aws
          </text>
          <path d="M4 16.5c4.5 2.6 11.5 2.6 16 0" stroke="#FF9900" strokeWidth="1.8" strokeLinecap="round" fill="none" />
        </svg>
      ) : (
        <Monogram text={logo.monogram} />
      )}
    </span>
  );
}

function Monogram({ text }: { text: string }) {
  return <span className="font-mono text-[0.6rem] font-bold tracking-tight text-[#0b1220]">{text}</span>;
}
