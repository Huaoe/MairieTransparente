import { closeDatabase, requireSchema } from "./lib/schema.ts";

try {
  await requireSchema();
} catch (error) {
  console.error(error instanceof Error ? error.message : "Révision de schéma indisponible.");
  process.exitCode = 1;
} finally {
  await closeDatabase();
}
