"use client";

import { useRouter } from "next/navigation";
import { type KeyboardEvent, useEffect, useId, useRef, useState } from "react";
import type { Commune } from "../lib/communes.ts";

type Results = { query: string; items: Commune[] | null };

export default function CommuneSearch() {
  const router = useRouter();
  const input = useRef<HTMLInputElement>(null);
  const id = useId();
  const listId = `${id}-communes`;
  const [value, setValue] = useState("");
  const [expanded, setExpanded] = useState(false);
  const [active, setActive] = useState(-1);
  const [results, setResults] = useState<Results>();
  const query = value.trim();
  const current = results?.query === query ? results : undefined;
  const items = current?.items ?? [];
  const open = expanded && items.length > 0;

  useEffect(() => {
    if (query.length < 2) return;
    const controller = new AbortController();
    const timer = setTimeout(async () => {
      try {
        const search = new URLSearchParams({ q: query });
        const response = await fetch(`/api/v1/communes/search?${search}`, {
          signal: controller.signal,
        });
        if (!response.ok) throw new Error();
        const data: { items: Commune[] } = await response.json();
        if (!controller.signal.aborted) setResults({ query, items: data.items });
      } catch {
        if (!controller.signal.aborted) setResults({ query, items: null });
      }
    }, 150);
    return () => {
      clearTimeout(timer);
      controller.abort();
    };
  }, [query]);

  useEffect(() => {
    function focusSearch(event: globalThis.KeyboardEvent) {
      if (
        event.key !== "/" || event.defaultPrevented || event.ctrlKey || event.metaKey ||
        event.altKey || event.isComposing
      ) return;
      if (event.target instanceof HTMLElement &&
        (event.target.isContentEditable || event.target.closest("input, textarea, select"))) return;
      event.preventDefault();
      input.current?.focus();
    }
    document.addEventListener("keydown", focusSearch);
    return () => document.removeEventListener("keydown", focusSearch);
  }, []);

  useEffect(() => {
    if (open && active >= 0) {
      document.getElementById(`${listId}-${active}`)?.scrollIntoView({ block: "nearest" });
    }
  }, [active, listId, open]);

  function dismiss() {
    setExpanded(false);
    setActive(-1);
  }

  function select(commune: Commune) {
    dismiss();
    router.push(`/commune/${encodeURIComponent(commune.code_insee)}`);
  }

  function handleKeys(event: KeyboardEvent<HTMLInputElement>) {
    if (event.nativeEvent.isComposing) return;
    if (event.key === "Escape" && expanded) {
      event.preventDefault();
      dismiss();
    } else if (event.key === "Enter" && open) {
      event.preventDefault();
      select(items[Math.max(0, active)]);
    } else if (items.length && (event.key === "ArrowDown" || event.key === "ArrowUp")) {
      event.preventDefault();
      const next = event.key === "ArrowDown"
        ? (active + 1) % items.length
        : active <= 0 ? items.length - 1 : active - 1;
      setExpanded(true);
      setActive(next);
    }
  }

  function changeValue(next: string) {
    if (next.trim() !== query) setResults(undefined);
    setValue(next);
    setActive(-1);
    setExpanded(true);
  }

  return (
    <section className="relative mt-8 max-w-xl" aria-label="Recherche de commune">
      <label htmlFor={id} className="mb-2 block text-sm font-semibold">
        Nom de la commune ou code postal
      </label>
      <div className="flex min-h-14 items-center gap-2 rounded-[10px] border border-(--color-line) bg-white px-3 focus-within:outline-2 focus-within:outline-offset-2 focus-within:outline-(--color-civic)">
        <svg aria-hidden="true" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.75" className="shrink-0 text-(--color-civic)">
          <circle cx="10.5" cy="10.5" r="6.2" />
          <path d="m15 15 5 5" strokeLinecap="round" />
        </svg>
        <input
          id={id}
          ref={input}
          role="combobox"
          aria-autocomplete="list"
          aria-expanded={open}
          aria-controls={open ? listId : undefined}
          aria-activedescendant={open && active >= 0 ? `${listId}-${active}` : undefined}
          value={value}
          autoComplete="off"
          maxLength={80}
          placeholder="Ex. Auray ou 56400"
          aria-describedby={`${id}-aide`}
          className="min-h-12 w-full flex-1 outline-none placeholder:text-(--color-muted-ink)"
          onChange={(event) => changeValue(event.target.value)}
          onFocus={() => setExpanded(true)}
          onClick={() => setExpanded(true)}
          onBlur={dismiss}
          onKeyDown={handleKeys}
        />
        {value && (
          <button
            type="button"
            className="min-h-11 rounded-md px-2 text-sm font-semibold text-(--color-civic) hover:bg-(--color-muted-surface) focus-visible:outline-2 focus-visible:outline-(--color-civic)"
            onClick={() => {
              changeValue("");
              input.current?.focus();
            }}
          >
            Effacer
          </button>
        )}
      </div>
      <p id={`${id}-aide`} className="mt-3 text-sm text-(--color-muted-ink)">
        Saisissez au moins deux caractères pour afficher les suggestions.
      </p>
      <div role="status" className="text-sm text-(--color-muted-ink)">
        {current?.items === null ? (
          <p className="mt-3 rounded-[10px] border border-(--color-line) bg-white p-4">
            La recherche est indisponible pour le moment. Réessayez plus tard.
          </p>
        ) : current?.items.length === 0 ? (
          <p className="mt-3 rounded-[10px] border border-(--color-line) bg-white p-4">
            Aucune commune ne correspond. Vérifiez l’orthographe ou le code postal.
          </p>
        ) : open ? (
          <span className="sr-only">{items.length} suggestion{items.length > 1 ? "s" : ""}.</span>
        ) : null}
      </div>
      {open && (
        <div
          role="listbox"
          aria-label="Communes proposées"
          id={listId}
          className="mt-3 max-h-[23rem] overflow-y-auto rounded-[10px] border border-(--color-line) bg-white shadow-sm"
        >
          {items.map((commune, index) => {
            const postal = commune.postal_codes.find((code) => code.startsWith(query)) ??
              commune.postal_codes[0];
            return (
              <button
                type="button"
                key={commune.code_insee}
                id={`${listId}-${index}`}
                role="option"
                tabIndex={-1}
                aria-selected={active === index}
                className="flex w-full cursor-pointer flex-wrap items-baseline justify-between gap-x-4 border-b border-(--color-line) px-4 py-3 text-left last:border-b-0 hover:bg-(--color-muted-surface) aria-selected:bg-(--color-muted-surface)"
                onPointerDown={(event) => event.preventDefault()}
                onClick={() => select(commune)}
              >
                <span className="font-semibold text-(--color-civic)">{commune.name}</span>
                <span className="text-sm text-(--color-muted-ink)">
                  {postal ? `${postal} · ` : ""}Département {commune.department_code}
                </span>
              </button>
            );
          })}
        </div>
      )}
    </section>
  );
}
