"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import {
  emptySummaryMessage, indicators, loadSummary, presentSummary, type SummaryState,
} from "../../../lib/summary-presentation.ts";

export function CommuneSummaryPanel({ code }: { code: string }) {
  const [state, setState] = useState<SummaryState>({ status: "loading" });

  useEffect(() => {
    if (state.status !== "loading") return;
    const controller = new AbortController();
    void loadSummary(code, controller.signal).then((result) => {
      if (!controller.signal.aborted) setState(result);
    });
    return () => controller.abort();
  }, [code, state.status]);

  const summary = state.status === "ready" ? presentSummary(state.summary) : null;

  return (
    <section aria-labelledby="synthese">
      <div className="summary-block">
        <h2 id="synthese" className="type-section">Synthèse communale</h2>
        <div aria-live="polite" className="sr-only">
          {state.status === "loading" ? "Chargement de la synthèse" :
            state.status === "ready" ? "Synthèse chargée" : "Synthèse indisponible"}
        </div>
        {state.status === "loading" && (
          <div className="summary-grid" aria-hidden="true">
            {indicators.map(({ key }) => <div className="card-synthesis summary-skeleton" key={key} />)}
          </div>
        )}
        {state.status === "error" && (
          <div className="summary-notice">
            <p>La synthèse est temporairement indisponible. La méthodologie reste consultable.</p>
            <button type="button" className="button-primary" onClick={() => setState({ status: "loading" })}>
              Réessayer
            </button>
          </div>
        )}
        {summary && (
          <>
            <dl className="summary-grid">
              {summary.indicators.map(({ key, label, value, anchor }) => (
                <div className="card-synthesis" key={key}>
                  <dt className="type-meta">{label}</dt>
                  <dd className="type-data">{value}</dd>
                  <dd><Link href={`/methodologie#${anchor}`} className="source-link type-meta"
                    aria-label={`Méthode : ${label}`}>Méthode</Link></dd>
                </div>
              ))}
            </dl>
            {summary.empty && (
              <div className="summary-notice">
                <p>{emptySummaryMessage}</p>
                <Link href="/methodologie" className="source-link">Comprendre le périmètre</Link>
              </div>
            )}
          </>
        )}
      </div>
      {summary && (
        <section className="summary-block" aria-labelledby="sources">
          <h2 id="sources" className="type-section">Sources et dates d’extraction</h2>
          <ul className="summary-sources">
            {summary.sources.map(({ key, label, url, extractedAt, dateLabel, sourceDate, sourceDateLabel }) => (
              <li className="card-synthesis" key={key}>
                <a className="source-link type-meta" href={url}>{label}</a>
                <span className="source-date type-meta">
                  {extractedAt ? <>Extrait le <time dateTime={extractedAt}>{dateLabel}</time></> : dateLabel}
                </span>
                {sourceDate && (
                  <span className="source-date type-meta">
                    Situation au <time dateTime={sourceDate}>{sourceDateLabel}</time>
                  </span>
                )}
              </li>
            ))}
          </ul>
        </section>
      )}
    </section>
  );
}
