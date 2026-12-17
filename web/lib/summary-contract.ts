export type SummarySource = {
  source_key: string;
  source_extracted_at: string;
  source_date?: string;
  pipeline_run_id: string;
};

export type CommuneSummary = {
  data: {
    code_insee: string;
    name: string;
    total_officials: number | null;
    officials_with_private_mandate: number | null;
    linked_companies_count: number | null;
    deduplicated_surface_m2: number | null;
  };
  meta: { sources: Record<"rne" | "inpi" | "dgfip", SummarySource | null> };
};
