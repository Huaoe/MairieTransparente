import assert from "node:assert/strict";
import { test } from "node:test";
import { getCommuneSummary } from "../lib/commune-summary.ts";
import { loadSummary, presentSummary } from "../lib/summary-presentation.ts";
import { emptySummary, loadedSummary, partialSummary } from "./fixtures/commune-summary.ts";

test("publie les indicateurs, la lignée des trois sources et un cache court", async () => {
  const response = await getCommuneSummary("56007", async (code) => {
    assert.equal(code, "56007");
    return loadedSummary;
  });
  assert.equal(response.status, 200);
  assert.equal(response.headers.get("Cache-Control"), "public, max-age=0, s-maxage=30");
  assert.deepEqual(await response.json(), loadedSummary);
  const view = presentSummary(loadedSummary);
  assert.deepEqual(view.indicators.map(({ value }) => value), ["33", "4", "5", "2\u202f840 m²"]);
  assert.deepEqual(view.sources.map(({ dateLabel }) => dateLabel), [
    "15 novembre 2026", "20 novembre 2026", "5 octobre 2026",
  ]);
  assert.equal(view.empty, false);
});

test("distingue publication sans lien et publication incomplète", async () => {
  for (const [fixture, empty, values] of [
    [emptySummary, true, ["33", "0", "0", "0 m²"]],
    [partialSummary, false, ["33", "Non disponible", "Non disponible", "Non disponible"]],
  ] as const) {
    const response = await getCommuneSummary("56007", async () => fixture);
    assert.equal(response.status, 200);
    assert.deepEqual(await response.json(), fixture);
    const view = presentSummary(fixture);
    assert.equal(view.empty, empty);
    assert.deepEqual(view.indicators.map(({ value }) => value), values);
  }
  assert.deepEqual(presentSummary(partialSummary).sources.map(({ dateLabel }) => dateLabel), [
    "15 novembre 2026", "Non disponible", "Non disponible",
  ]);
});

test("distingue le millésime DGFiP de l’extraction et signale les jeux de test", () => {
  const { inpi, dgfip } = loadedSummary.meta.sources;
  assert.ok(inpi && dgfip);
  const view = presentSummary({
    ...loadedSummary,
    meta: { sources: {
      ...loadedSummary.meta.sources,
      inpi: { ...inpi, source_key: "fixture_inpi_auray" },
      dgfip: { ...dgfip, source_date: "2026-01-01" },
    } },
  });
  assert.match(view.sources[1].label, /jeu de test/);
  assert.equal(view.sources[2].dateLabel, "5 octobre 2026");
  assert.equal(view.sources[2].sourceDateLabel, "1 janvier 2026");
});

test("refuse les codes invalides et répond proprement aux absences et pannes", async () => {
  const [invalid, missing, failed] = await Promise.all([
    getCommuneSummary("56-007", async () => assert.fail("lecture inattendue")),
    getCommuneSummary("2A004", async () => undefined),
    getCommuneSummary("56007", async () => { throw new Error("Détails internes"); }),
  ]);
  for (const [response, status, code, message] of [
    [invalid, 400, "INVALID_COMMUNE_CODE", "Code INSEE invalide."],
    [missing, 404, "COMMUNE_NOT_FOUND", "Commune introuvable."],
    [failed, 503, "SERVICE_UNAVAILABLE", "Synthèse indisponible."],
  ] as const) {
    assert.equal(response.status, status);
    assert.equal(response.headers.get("Cache-Control"), "no-store");
    assert.deepEqual(await response.json(), { error: { code, message } });
  }
});

test("une nouvelle requête restaure la synthèse après une erreur", async () => {
  const signal = new AbortController().signal;
  let calls = 0;
  const request = async (input: RequestInfo | URL, init?: RequestInit) => {
    assert.equal(input, "/api/v1/communes/56007/summary");
    assert.equal(init?.signal, signal);
    return ++calls === 1 ? Response.error() : Response.json(loadedSummary);
  };
  assert.deepEqual(await loadSummary("56007", signal, request), { status: "error" });
  assert.deepEqual(await loadSummary("56007", signal, request), {
    status: "ready", summary: loadedSummary,
  });
  assert.equal(calls, 2);
});
