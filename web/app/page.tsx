import CommuneSearch from "./commune-search";

export default function Home() {
  return (
    <>
      <header className="border-b border-(--color-line) bg-white">
        <div className="mx-auto max-w-5xl px-4 py-5 font-semibold text-(--color-civic) sm:px-8">
          MairieTransparente
        </div>
      </header>
      <main className="mx-auto max-w-5xl px-4 py-12 sm:px-8 sm:py-20">
        <p className="mb-3 text-sm font-semibold text-(--color-civic)">Transparence locale</p>
        <h1 className="text-[2rem] leading-tight font-[650] tracking-tight">
          Rechercher une commune
        </h1>
        <p className="mt-4 max-w-xl leading-relaxed text-(--color-muted-ink)">
          Explorez les liens documentés entre élus municipaux, sociétés et parcelles à partir de
          données publiques.
        </p>
        <CommuneSearch />
      </main>
    </>
  );
}
