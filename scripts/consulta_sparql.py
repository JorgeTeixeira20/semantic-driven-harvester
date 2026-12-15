"""Corre o exemplo queries/exemplos/entidade_num_ano.rq sobre o grafo.

    python scripts/consulta_sparql.py "Sporting Clube de Braga" 2013
    python scripts/consulta_sparql.py "Sporting Clube de Braga" 2013 --corpus ""   # exploratório

Por omissão usa o grafo do corpus alargado (`completo`), o mesmo do protótipo final.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

QUERY = ROOT / "queries" / "exemplos" / "entidade_num_ano.rq"


def open_graph(label: str):
    import pyoxigraph as ox

    if label:
        from semantic_harvester.sparql_corpus import open_store

        return open_store(ROOT, label)[0]
    store = ox.Store()
    for name in ("corpus_articles.ttl", "corpus_entities.ttl"):
        store.bulk_load(path=str(ROOT / "output" / name), format=ox.RdfFormat.TURTLE)
    return store


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("nome", help='nome ou parte do nome da entidade (ex.: "Sporting Clube de Braga" ou "Yony")')
    parser.add_argument("ano", help="ano, ex.: 2013")
    parser.add_argument("--corpus", default="completo", help='etiqueta do grafo ("" = exploratório)')
    parser.add_argument("--max", type=int, default=20, help="linhas a mostrar")
    args = parser.parse_args(argv)

    store = open_graph(args.corpus)
    print(f"Consulta: {QUERY.relative_to(ROOT)}\n")
    start = time.perf_counter()
    text = re.sub(r"VALUES \(\?nome \?ano\) \{.*\}",
                  lambda _: f"VALUES (?nome ?ano) {{ ({json.dumps(args.nome)} {json.dumps(args.ano)}) }}",
                  QUERY.read_text(encoding="utf-8"), count=1)
    rows = list(store.query(text))
    seconds = time.perf_counter() - start
    for row in rows[: args.max]:
        titulo = row["titulo"].value if row["titulo"] is not None else "(sem título)"
        print(f"{row['primeira'].value}  [{row['entidadeNome'].value}]  {titulo}\n"
              f"                {row['url'].value}")
    print(f"\n{len(rows)} notícias que mencionam \"{args.nome}\" em {args.ano} ({seconds:.1f} s)")
    if not rows:
        print("Nenhuma: confirma o nome exato no protótipo (lista de entidades).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
