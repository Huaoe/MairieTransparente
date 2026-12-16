import Link from "next/link";

export const metadata = { title: "Méthodologie — MairieTransparente" };

export default function MethodologyPage() {
  return (
    <main className="commune-layout">
      <Link href="/" className="button-secondary">Rechercher une commune</Link>
      <h1 className="type-title">Méthodologie</h1>
      <aside className="warning-banner" aria-labelledby="perimetre">
        <h2 id="perimetre" className="type-body-strong">Périmètre des données</h2>
        <p>Les biens en nom propre et les biens détenus via une EURL ou une SASU ne sont pas couverts. Une absence de lien identifié ne signifie pas une absence de patrimoine.</p>
      </aside>
      <section className="methodology-section" aria-labelledby="elus">
        <h2 id="elus" className="type-section">Élus municipaux</h2>
        <p>Le total compte les personnes distinctes du Répertoire national des élus (RNE) pour la commune, et non le nombre de fonctions exercées.</p>
      </section>
      <section className="methodology-section" aria-labelledby="mandats">
        <h2 id="mandats" className="type-section">Élus ayant au moins un mandat privé</h2>
        <p>Un élu est compté une fois s’il est lié à au moins une société. Le rapprochement exige la concordance du nom, du prénom, du mois et de l’année de naissance. Les correspondances incertaines ne sont pas publiées.</p>
      </section>
      <section className="methodology-section" aria-labelledby="societes">
        <h2 id="societes" className="type-section">Sociétés liées</h2>
        <p>Chaque société identifiée dans le registre des entreprises compte une fois, par SIREN, même si plusieurs élus y exercent un mandat.</p>
      </section>
      <section className="methodology-section" aria-labelledby="surfaces">
        <h2 id="surfaces" className="type-section">Surface foncière identifiée</h2>
        <p>Les fichiers MAJIC de la DGFiP permettent de relier des droits cadastraux aux sociétés par SIREN. Un droit ne signifie pas toujours que la société est propriétaire. La contenance connue d’une parcelle compte une seule fois si une société liée détient un droit sur la parcelle elle-même. Un droit sur un local seul ne suffit pas, même si la contenance de la parcelle est connue. La surface des locaux n’est pas fournie et n’est pas estimée.</p>
      </section>
      <section className="methodology-section" aria-labelledby="dates">
        <h2 id="dates" className="type-section">Dates et disponibilité</h2>
        <p>La fiche indique la date d’extraction de chaque source publiée et le millésime DGFiP. « Non disponible » signifie que la donnée n’a pas été publiée ; ce n’est pas un zéro. Les jeux de test ne renseignent pas sur les mandats privés réels.</p>
      </section>
    </main>
  );
}
