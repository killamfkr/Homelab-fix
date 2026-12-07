export type PartnerNetwork = "referral" | "affiliate" | "pending";

export interface Partner {
  id: string;
  label: string;
  title: string;
  url: string;
  network: PartnerNetwork;
  defaultWhy: string;
  ctaLabel: string;
}

/** Curt's TorBox referral (public); override via PUBLIC_TORBOX_REFERRAL_URL at build if it changes. */
const DEFAULT_TORBOX_REFERRAL_URL =
  "https://torbox.app/subscription?referral=b5669185-0770-49af-8364-ebc118b7a90e";

function partnerUrl(keys: string[], fallback = "#"): string {
  const env = import.meta.env;
  for (const key of keys) {
    const value = env[key];
    if (typeof value === "string" && value.trim() !== "" && value.trim() !== "#") {
      return value.trim();
    }
  }
  return fallback;
}

/** Registry of homelab partners; override outbound URLs via env at build time. */
export const partners: Record<string, Partner> = {
  eweka: {
    id: "eweka",
    label: "Eweka",
    title: "Recommended Usenet provider",
    url: partnerUrl(["PUBLIC_EWEKA_PARTNER_URL", "EWEKA_PARTNER_URL"]),
    network: "pending",
    defaultWhy:
      "NZBDAV and similar usenet clients need an NNTP account. Eweka is a common pick for completion rates and retention on self-hosted stacks.",
    ctaLabel: "View Eweka plans",
  },
  torbox: {
    id: "torbox",
    label: "TorBox",
    title: "Recommended debrid provider",
    url: partnerUrl(
      ["PUBLIC_TORBOX_REFERRAL_URL", "TORBOX_REFERRAL_URL"],
      DEFAULT_TORBOX_REFERRAL_URL,
    ),
    network: "referral",
    defaultWhy:
      "Decypharr and other *arr bridges need a debrid account during onboarding. TorBox referral links can extend your subscription bonus days.",
    ctaLabel: "Try TorBox",
  },
};

export function getPartner(id: string): Partner | undefined {
  return partners[id];
}

export function partnerIds(): string[] {
  return Object.keys(partners);
}

export function partnerGoPath(id: string): string {
  return `/go/${id}/`;
}

export function isPartnerLinkReady(partner: Partner): boolean {
  return partner.url !== "#";
}