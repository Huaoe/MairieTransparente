import assert from "node:assert/strict";
import { test } from "node:test";
import { searchCommunes } from "../lib/communes.ts";

const auray = {
  code_insee: "56007",
  name: "Auray",
  postal_codes: ["56400"],
  department_code: "56",
};

function request(q: string) {
  return new Request(`http://localhost/api/v1/communes/search?${new URLSearchParams({ q })}`);
}

test("n’interroge pas la base sous deux caractères", async () => {
  const response = await searchCommunes(request(" A "), async () => {
    assert.fail("requête SQL inattendue");
  });
  assert.equal(response.status, 200);
  assert.deepEqual(await response.json(), { items: [], meta: { limit: 10 } });
});

test("normalise les noms et transmet le code postal comme texte", async () => {
  for (const [input, query] of [[" Au ", "au"], ["56400", "56400"], ["AugÉ", "auge"]]) {
    const response = await searchCommunes(request(input), async (received) => {
      assert.equal(received, query);
      return [auray];
    });
    assert.equal(response.status, 200);
    assert.deepEqual(await response.json(), { items: [auray], meta: { limit: 10 } });
  }
});

test("distingue une réponse vide d’un service indisponible", async () => {
  const empty = await searchCommunes(request("Introuvable"), async () => []);
  assert.equal(empty.status, 200);
  assert.deepEqual(await empty.json(), { items: [], meta: { limit: 10 } });

  const failed = await searchCommunes(request("Au"), async () => {
    throw new Error("Détails internes");
  });
  assert.equal(failed.status, 503);
  assert.equal(failed.headers.get("Cache-Control"), "no-store");
  assert.deepEqual(await failed.json(), {
    error: { code: "SERVICE_UNAVAILABLE", message: "Recherche indisponible." },
  });
});

test("refuse une requête trop longue", async () => {
  const response = await searchCommunes(request("a".repeat(81)), async () => {
    assert.fail("requête SQL inattendue");
  });
  assert.equal(response.status, 400);
});
