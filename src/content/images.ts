/**
 * Photography used across the site. The first group was supplied by the company
 * (confirm you hold a licence for each before launch); the second group is from
 * Unsplash under the Unsplash License (free for commercial use, no attribution).
 * `alt` is used wherever the photo carries meaning; decorative uses pass alt="".
 */
export const images = {
  // Supplied by the company
  laptopCode: { src: "/images/laptop-code.jpg", alt: "Hands typing on a laptop that shows colourful code, with warm lights behind" },
  keyboardCode: { src: "/images/keyboard-code.jpg", alt: "A hand on a laptop keyboard with HTML code reflected across it" },
  monitorsCode: { src: "/images/monitors-code.jpg", alt: "Two monitors showing source code in a dimly lit room" },
  phpCode: { src: "/images/php-code.jpg", alt: "Close-up of server-side code on a dark screen" },
  jsCode: { src: "/images/js-code.jpg", alt: "Close-up of JavaScript code on a screen" },
  codeBokeh: { src: "/images/code-bokeh.jpg", alt: "Source code on a screen with soft lights in the background" },
  ide: { src: "/images/ide-monitor.jpg", alt: "A monitor showing a code editor on a desk" },
  // Unsplash
  dashboard: { src: "/images/analytics-dashboard.jpg", alt: "A laptop showing an analytics dashboard with charts" },
  phone: { src: "/images/smartphone.jpg", alt: "A smartphone showing a home screen of apps" },
  aiChip: { src: "/images/ai-chip.jpg", alt: "A processor labelled AI on a circuit board" },
  robot: { src: "/images/humanoid-robot.jpg", alt: "Profile of a white humanoid robot" },
  neural: { src: "/images/neural-network.jpg", alt: "A glowing network of connected nodes" },
  circuit: { src: "/images/circuit-board.jpg", alt: "Macro view of a dark circuit board with microchips" },
  servers: { src: "/images/server-rack.jpg", alt: "A server rack with rows of status lights" },
  mobile: { src: "/images/mobile-app.jpg", alt: "A hand holding a phone that shows an app dashboard" },
  chipGlow: { src: "/images/chip-glow.jpg", alt: "A processor lit by a ring of light" },
} as const;

export type ImageKey = keyof typeof images;

/** Photo used for each service on cards and detail pages. */
export const serviceImage: Record<string, ImageKey> = {
  "saas-development": "dashboard",
  "mvp-development": "laptopCode",
  "web-development": "codeBokeh",
  "nextjs-development": "jsCode",
  "mobile-app-development": "mobile",
  "api-backend-development": "phpCode",
  "cloud-devops": "servers",
  "payment-gateway-integration": "keyboardCode",
  "custom-software-development": "laptopCode",
  "enterprise-software-development": "dashboard",
  "qa-testing": "jsCode",
  "requirements-documentation": "keyboardCode",
  "support-hypercare": "ide",
  "ai-strategy-consulting": "neural",
  "ai-integration": "monitorsCode",
  "rag-knowledge-assistants": "ide",
  "ai-chatbot-development": "codeBokeh",
  "ai-agent-development": "aiChip",
  "voice-call-ai": "phone",
  "llm-evaluation-guardrails": "chipGlow",
  "llm-cost-optimisation": "circuit",
};

/**
 * Real screenshots of live client products, taken in November 2026, for case studies whose
 * client agreed to be named. Client logos are blurred and no URL is shown anywhere, by
 * Bilal's rule. Case studies without one get a generated architecture visual built from
 * their tech stack (components/art/project-visual.tsx), never a stock photo.
 */
export const projectScreenshots: Partial<Record<string, { src: string; alt: string }>> = {
  "omnichannel-messaging-saas": {
    src: "/images/work/omnichannel-messaging-saas.jpg",
    alt: "Home page of the live product, with chat messages around a live conversation view",
  },
  "ai-call-analysis": {
    src: "/images/work/ai-call-analysis.jpg",
    alt: "Home page of the live product, asking whether you want more calls to convert into appointments",
  },
  "transit-rewards-app": {
    src: "/images/work/transit-rewards-app.jpg",
    alt: "Home page of the live product, showing the rider app's rewards dashboard on a phone",
  },
};

/** Preferred cover photos per blog category. Covers are assigned in src/lib/blog.ts so a page never repeats one. */
export const blogPools: Record<string, ImageKey[]> = {
  AI: ["aiChip", "chipGlow", "neural", "robot", "circuit"],
  SaaS: ["dashboard", "servers", "monitorsCode", "ide"],
  Web: ["laptopCode", "jsCode", "phpCode", "codeBokeh", "ide", "keyboardCode"],
  Mobile: ["mobile", "phone"],
  Business: ["dashboard", "keyboardCode", "laptopCode", "codeBokeh"],
};
