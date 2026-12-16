import Link from "next/link";
import { notFound } from "next/navigation";
import { isCommuneCode } from "../../../lib/commune-summary.ts";
import { database } from "../../../lib/schema.ts";
import { CommuneSummaryPanel } from "./summary-panel.tsx";

export const dynamic = "force-dynamic";

export default async function CommunePage({
  params,
}: {
  params: Promise<{ code_insee: string }>;
}) {
  const { code_insee } = await params;
  if (!isCommuneCode(code_insee)) notFound();
  const [commune] = await database()<{ name: string }[]>`
    SELECT name FROM public.communes WHERE code_insee = ${code_insee}
  `;
  if (!commune) notFound();
  return (
    <main className="commune-layout">
      <nav aria-label="Navigation de la fiche">
        <Link href="/" className="button-secondary">Revenir à la recherche</Link>
      </nav>
      <header className="commune-heading">
        <p className="type-meta">Code INSEE {code_insee}</p>
        <h1 className="type-title">{commune.name}</h1>
      </header>
      <aside className="warning-banner" aria-labelledby="perimetre">
        <h2 id="perimetre" className="type-body-strong">Périmètre des données</h2>
        <p>La fiche couvre les liens identifiés dans les sources publiques. Les biens en nom propre et les biens détenus via une EURL ou une SASU ne sont pas couverts.</p>
        <Link href="/methodologie" className="source-link">Lire la méthodologie</Link>
      </aside>
      <CommuneSummaryPanel key={code_insee} code={code_insee} />
    </main>
  );
}
