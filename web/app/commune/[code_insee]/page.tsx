import Link from "next/link";
import { notFound } from "next/navigation";
import { database } from "../../../lib/schema.ts";

export const dynamic = "force-dynamic";

export default async function CommunePage({
  params,
}: {
  params: Promise<{ code_insee: string }>;
}) {
  const { code_insee } = await params;
  if (!/^(?:[0-9]{5}|2[AB][0-9]{3})$/.test(code_insee)) notFound();
  const [commune] = await database()<{ name: string }[]>`
    SELECT name FROM public.communes WHERE code_insee = ${code_insee}
  `;
  if (!commune) notFound();
  return (
    <main className="mx-auto max-w-5xl px-4 py-12 sm:px-8 sm:py-20">
      <Link href="/" className="text-(--color-civic) underline">Revenir à la recherche</Link>
      <p className="mt-8 text-sm text-(--color-muted-ink)">Code INSEE {code_insee}</p>
      <h1 className="mt-2 text-3xl font-[650]">{commune.name}</h1>
      <p className="mt-4 text-(--color-muted-ink)">La fiche de cette commune sera disponible prochainement.</p>
    </main>
  );
}
