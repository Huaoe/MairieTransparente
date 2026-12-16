import { getCommuneSummary } from "../../../../../../lib/commune-summary.ts";

export const dynamic = "force-dynamic";

export async function GET(_request: Request, { params }: {
  params: Promise<{ code_insee: string }>;
}) {
  const { code_insee } = await params;
  return getCommuneSummary(code_insee);
}
