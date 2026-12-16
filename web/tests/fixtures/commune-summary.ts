import type { CommuneSummary, SummarySource } from "../../lib/summary-contract.ts";

function source(key: string, date: string, id: string): SummarySource {
  return {
    source_key: key,
    source_extracted_at: `${date}T12:00:00.000Z`,
    pipeline_run_id: `00000000-0000-4000-8000-00000000000${id}`,
  };
}

export const loadedSummary: CommuneSummary = {
  data: {
    code_insee: "56007",
    name: "Auray",
    total_officials: 33,
    officials_with_private_mandate: 4,
    linked_companies_count: 5,
    deduplicated_surface_m2: 2840,
  },
  meta: { sources: {
    rne: source("rne-test", "2026-11-15", "1"),
    inpi: source("inpi-test", "2026-11-20", "2"),
    dgfip: source("majic-test", "2026-10-05", "3"),
  } },
};

export const emptySummary: CommuneSummary = {
  ...loadedSummary,
  data: {
    ...loadedSummary.data,
    officials_with_private_mandate: 0,
    linked_companies_count: 0,
    deduplicated_surface_m2: 0,
  },
};

export const partialSummary: CommuneSummary = {
  data: {
    ...loadedSummary.data,
    officials_with_private_mandate: null,
    linked_companies_count: null,
    deduplicated_surface_m2: null,
  },
  meta: { sources: { rne: loadedSummary.meta.sources.rne, inpi: null, dgfip: null } },
};
