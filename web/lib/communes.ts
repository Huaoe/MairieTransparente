import { database } from "./schema.ts";

export type Commune = {
  code_insee: string;
  name: string;
  postal_codes: string[];
  department_code: string;
};

const limit = 10;
const maxQueryLength = 80;

export function normalizeQuery(value: string) {
  return value.trim().toLowerCase().normalize("NFD")
    .replace(/\p{M}+/gu, "").replaceAll("’", "'");
}

async function findCommunes(query: string) {
  const sql = database();
  const prefix = `${query.replace(/[!%_]/g, "!$&")}%`;
  const numeric = /^[0-9]{2,5}$/.test(query);
  return sql<Commune[]>`
    SELECT code_insee, name, postal_codes, department_code
    FROM public.communes AS c
    WHERE ${numeric
      ? query.length === 5
        ? sql`c.postal_codes @> ARRAY[${query}]::text[]`
        : sql`EXISTS (
            SELECT 1 FROM unnest(c.postal_codes) AS pc(code)
            WHERE pc.code LIKE ${prefix} ESCAPE '!'
          )`
      : sql`c.search_name LIKE ${prefix} ESCAPE '!'`}
    ORDER BY (c.search_name = ${query}) DESC, c.population DESC NULLS LAST,
             c.search_name, c.code_insee
    LIMIT ${limit}
  `;
}

export async function searchCommunes(
  request: Request,
  find: (query: string) => Promise<Commune[]> = findCommunes,
) {
  const query = normalizeQuery(new URL(request.url).searchParams.get("q") ?? "");
  if (query.length > maxQueryLength) {
    return Response.json({
      error: { code: "INVALID_QUERY", message: "La recherche est trop longue." },
    }, { status: 400 });
  }
  try {
    const items = query.length < 2 ? [] : await find(query);
    return Response.json({ items, meta: { limit } }, {
      headers: { "Cache-Control": "public, max-age=0, s-maxage=30" },
    });
  } catch {
    return Response.json({
      error: { code: "SERVICE_UNAVAILABLE", message: "Recherche indisponible." },
    }, { status: 503, headers: { "Cache-Control": "no-store" } });
  }
}
