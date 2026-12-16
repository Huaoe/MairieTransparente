import { rejects } from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { test } from "node:test";
import { requireSchema } from "../lib/schema.ts";

const expected = (await readFile(new URL("../../db/schema-version", import.meta.url), "utf8")).trim();

test("accepte uniquement la tête attendue", async () => {
  await requireSchema(async () => [expected]);
  for (const versions of [[], ["ancienne"], [expected, "autre"]]) {
    await rejects(() => requireSchema(async () => versions), /schéma incompatible/);
  }
});

test("ne divulgue pas les détails d’une connexion refusée", async () => {
  await rejects(
    () => requireSchema(async () => { throw new Error("info interne"); }),
    { message: "Révision de schéma indisponible." },
  );
});
