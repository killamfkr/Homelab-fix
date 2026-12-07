import type { APIRoute } from "astro";
import { getPartner, partnerIds, isPartnerLinkReady } from "../../data/partners";

export function getStaticPaths() {
  return partnerIds().map((partner) => ({ params: { partner } }));
}

export const prerender = true;

export const GET: APIRoute = ({ params }) => {
  const id = params.partner ?? "";
  const partner = getPartner(id);

  if (!partner || !isPartnerLinkReady(partner)) {
    return new Response("Partner link not configured.", {
      status: 404,
      headers: { "content-type": "text/plain; charset=utf-8" },
    });
  }

  return new Response(null, {
    status: 302,
    headers: {
      Location: partner.url,
      "Cache-Control": "no-store",
    },
  });
};