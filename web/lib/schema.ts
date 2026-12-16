import { readFile } from "node:fs/promises";
import { resolve } from "node:path";
import postgres from "postgres";

const versionFile = resolve("../db/schema-version");
let sql: ReturnType<typeof postgres> | undefined;

export function database() {
  const url = process.env.WEB_DATABASE_URL;
  if (!url) throw new Error("WEB_DATABASE_URL est requise.");
  sql ??= postgres(url, {
    max: 5,
    connect_timeout: 5,
    connection: { statement_timeout: 5000 },
  });
  return sql;
}

export async function closeDatabase() {
  await sql?.end({ timeout: 1 });
  sql = undefined;
}

async function readVersions() {
  const rows = await database()<{
    version_num: string;
  }[]>`SELECT version_num FROM public.alembic_version`;
  return rows.map(({ version_num }) => version_num);
}

export async function requireSchema(
  loadVersions: () => Promise<string[]> = readVersions,
) {
  let expected: string;
  let versions: string[];
  try {
    expected = (await readFile(versionFile, "utf8")).trim();
    versions = await loadVersions();
  } catch {
    throw new Error("Révision de schéma indisponible.");
  }
  if (!expected || versions.length !== 1 || versions[0] !== expected) {
    throw new Error("Révision de schéma incompatible avec le web.");
  }
}
