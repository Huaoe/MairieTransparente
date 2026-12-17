import { database } from "./schema.ts";
import type { CommuneSummary, SummarySource } from "./summary-contract.ts";

type SummaryRow = CommuneSummary["data"] & CommuneSummary["meta"]["sources"];

export function isCommuneCode(code: string) {
  return /^(?:[0-9]{5}|2[AB][0-9]{3})$/.test(code);
}

function publishedSource(source: SummarySource | null): SummarySource | null {
  return source && {
    source_key: source.source_key,
    source_extracted_at: source.source_extracted_at,
    ...(source.source_date ? { source_date: source.source_date } : {}),
    pipeline_run_id: source.pipeline_run_id,
  };
}

async function findSummary(code: string): Promise<CommuneSummary | undefined> {
  const [row] = await database()<SummaryRow[]>`
    SELECT code_insee, name, total_officials, officials_with_private_mandate,
           linked_companies_count, deduplicated_surface_m2, rne, inpi, dgfip
    FROM public.commune_summary WHERE code_insee = ${code}
  `;
  if (!row) return;
  const { rne, inpi, dgfip, ...data } = row;
  return { data, meta: { sources: {
    rne: publishedSource(rne),
    inpi: publishedSource(inpi),
    dgfip: publishedSource(dgfip),
  } } };
}

function errorResponse(status: number, code: string, message: string) {
  return Response.json({ error: { code, message } }, {
    status, headers: { "Cache-Control": "no-store" },
  });
}

export async function getCommuneSummary(code: string, find = findSummary) {
  if (!isCommuneCode(code)) return errorResponse(400, "INVALID_COMMUNE_CODE", "Code INSEE invalide.");
  try {
    const summary = await find(code);
    if (!summary) return errorResponse(404, "COMMUNE_NOT_FOUND", "Commune introuvable.");
    return Response.json(summary, {
      headers: { "Cache-Control": "public, max-age=0, s-maxage=30" },
    });
  } catch {
    return errorResponse(503, "SERVICE_UNAVAILABLE", "Synthèse indisponible.");
  }
}
