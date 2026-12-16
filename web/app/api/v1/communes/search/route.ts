import { searchCommunes } from "../../../../../lib/communes.ts";

export const dynamic = "force-dynamic";

export function GET(request: Request) {
  return searchCommunes(request);
}
