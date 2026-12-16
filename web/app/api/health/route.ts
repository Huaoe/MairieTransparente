import { health } from "../../../lib/health.ts";
import { requireSchema } from "../../../lib/schema.ts";

export const dynamic = "force-dynamic";

export function GET() {
  return health(requireSchema);
}
