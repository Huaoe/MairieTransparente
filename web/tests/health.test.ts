import { deepEqual, equal } from "node:assert/strict";
import { test } from "node:test";
import { health } from "../lib/health.ts";

test("renvoie OK sans cache lorsque la base est compatible", async () => {
  const response = await health(async () => {});
  equal(response.status, 200);
  equal(response.headers.get("cache-control"), "no-store");
  deepEqual(await response.json(), { status: "ok" });
});

test("renvoie 503 sans détails internes si la base devient incompatible", async () => {
  const response = await health(async () => { throw new Error("info interne"); });
  equal(response.status, 503);
  equal(response.headers.get("cache-control"), "no-store");
  deepEqual(await response.json(), {
    error: { code: "SERVICE_UNAVAILABLE", message: "Service indisponible." },
  });
});
