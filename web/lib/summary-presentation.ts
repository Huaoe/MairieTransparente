import type { CommuneSummary } from "./summary-contract.ts";

export const indicators = [
  { key: "total_officials", label: "Élus municipaux", anchor: "elus" },
  { key: "officials_with_private_mandate", label: "Élus ayant au moins un mandat privé", anchor: "mandats" },
  { key: "linked_companies_count", label: "Sociétés liées", anchor: "societes" },
  { key: "deduplicated_surface_m2", label: "Surface foncière identifiée", anchor: "surfaces", unit: "m²" },
] as const;

export const sources = [
  { key: "rne", label: "RNE · Élus municipaux", url: "https://www.data.gouv.fr/datasets/repertoire-national-des-elus-1/" },
  { key: "inpi", label: "INPI · Registre national des entreprises", url: "https://www.inpi.fr/ressources/formalites-dentreprises/registre-national-entreprises" },
  { key: "dgfip", label: "DGFiP · MAJIC", url: "https://www.data.gouv.fr/datasets/fichiers-des-locaux-et-des-parcelles-des-personnes-morales/" },
] as const;

export type SummaryState =
  | { status: "loading" }
  | { status: "error" }
  | { status: "ready"; summary: CommuneSummary };

export const emptySummaryMessage = "Aucun lien élu–société–parcelle n’a été identifié dans les sources actuelles. Cela ne signifie pas absence de patrimoine.";

const number = new Intl.NumberFormat("fr-FR");
const date = new Intl.DateTimeFormat("fr-FR", { dateStyle: "long", timeZone: "UTC" });

export function presentSummary(summary: CommuneSummary) {
  return {
    indicators: indicators.map((indicator) => {
      const value = summary.data[indicator.key];
      return {
        ...indicator,
        value: value === null ? "Non disponible"
          : number.format(value) + ("unit" in indicator ? ` ${indicator.unit}` : ""),
      };
    }),
    sources: sources.map((source) => {
      const metadata = summary.meta.sources[source.key];
      const extractedAt = metadata?.source_extracted_at;
      const sourceDate = metadata?.source_date;
      return {
        ...source,
        label: metadata?.source_key.startsWith("fixture_") ? `${source.label} (jeu de test)` : source.label,
        extractedAt,
        dateLabel: extractedAt ? date.format(new Date(extractedAt)) : "Non disponible",
        sourceDate,
        sourceDateLabel: sourceDate ? date.format(new Date(sourceDate)) : undefined,
      };
    }),
    empty: summary.data.linked_companies_count === 0,
  };
}

export async function loadSummary(
  code: string,
  signal: AbortSignal,
  request = fetch,
): Promise<SummaryState> {
  try {
    const response = await request(`/api/v1/communes/${encodeURIComponent(code)}/summary`, { signal });
    if (!response.ok) return { status: "error" };
    return { status: "ready", summary: await response.json() };
  } catch {
    return { status: "error" };
  }
}
