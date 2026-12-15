"""Demonstração: o percurso de um artigo, do Arquivo.pt ao grafo.

Mostra, para um endereço de notícia, cada etapa do processo com o código que a
faz, a partir dos ficheiros já guardados (sem pedidos à rede):

1. classificação do endereço (`corpus_classification.classify`);
2. o texto extraído e o HTML guardados (`data/raw/texts`, `data/raw/original_html`);
3. o corpo pela variante c′ (`article_body.extract_body`) e pelo HTML
   (`html_body.extract_html_body`);
4. os temas obtidos do endereço (`corpus_entities.themes_from_url`);
5. as entidades identificadas no texto (`output/corpus_entities_<corpus>.csv`);
6. com `--grafo`, os triplos do artigo no grafo, por SPARQL (`sparql_corpus.open_store`).

Uso, na raiz do repositório:

    python scripts/demo_artigo.py
    python scripts/demo_artigo.py --url "https://www.record.pt/…/detalhe/…" --corpus completo --grafo
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import sys
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from semantic_harvester.article_body import extract_body  # noqa: E402
from semantic_harvester.corpus_classification import classify  # noqa: E402
from semantic_harvester.corpus_entities import themes_from_url  # noqa: E402
from semantic_harvester.html_body import extract_html_body  # noqa: E402
from semantic_harvester.url_identity import normalize_for_grouping  # noqa: E402

DEFAULT_URL = ("https://www.record.pt/futebol/futebol-nacional/liga-nos/benfica/"
               "detalhe/yony-gonzalez-e-reforco-para-o-benfica")
TEXT_DIR = ROOT / "data" / "raw" / "texts"
HTML_DIR = ROOT / "data" / "raw" / "original_html"
WAYBACK = "https://arquivo.pt/wayback/"
SDH = "urn:semantic-driven-harvester:prototype:"


def title(step: str) -> None:
    print(f"\n=== {step} " + "=" * max(0, 70 - len(step)))


def short(text: str, width: int = 600) -> str:
    text = " ".join(text.split())
    return textwrap.fill(text[:width] + (" […]" if len(text) > width else ""), 100)


def url_variants(url: str) -> list[str]:
    """As formas em que o mesmo endereço pode ter vindo da API (esquema, www, barra final)."""

    rest = url.split("://", 1)[-1]
    hosts = [rest, rest[4:] if rest.startswith("www.") else "www." + rest]
    forms = []
    for host_form in hosts:
        for scheme in ("https://", "http://"):
            for tail in ("", "/"):
                forms.append(scheme + host_form.rstrip("/") + tail)
    return list(dict.fromkeys(forms))


def url_hash16(url: str) -> str:
    return hashlib.sha256(url.encode("utf-8")).hexdigest()[:16]


def find_captures(url: str) -> list[tuple[str, Path]]:
    """(tstamp, ficheiro de texto) guardados para qualquer forma do endereço, do mais antigo."""

    found = []
    for form in url_variants(url):
        for path in TEXT_DIR.glob(f"*_{url_hash16(form)}.txt"):
            found.append((path.name.split("_", 1)[0], path))
    return sorted(set(found))


def html_for(text_path: Path) -> Path:
    return HTML_DIR / (text_path.stem + ".html")


def entity_rows(url: str, label: str) -> list[dict[str, str]]:
    path = ROOT / "output" / (f"corpus_entities_{label}.csv" if label else "corpus_entities.csv")
    if not path.is_file():
        print(f"(sem {path.relative_to(ROOT)})")
        return []
    key = normalize_for_grouping(url)
    with path.open(encoding="utf-8", newline="") as handle:
        return [row for row in csv.DictReader(handle) if normalize_for_grouping(row["artigo"]) == key]


def graph_triples(url: str, label: str) -> None:
    if label:
        from semantic_harvester.sparql_corpus import open_store

        store, info = open_store(ROOT, label)
        print(f"store com {info.triples} triplos ({'reutilizado' if info.reused else 'carregado agora'})")
    else:  # corpus exploratório (125 artigos): os dois Turtle, carregados em memória
        import pyoxigraph as ox

        store = ox.Store()
        for path in (ROOT / "output" / "corpus_articles.ttl", ROOT / "output" / "corpus_entities.ttl"):
            store.bulk_load(path=str(path), format=ox.RdfFormat.TURTLE)
        print(f"grafo do corpus exploratório: {len(store)} triplos")
    forms = " ".join(f'"{form}"' for form in url_variants(url))
    found = list(store.query(f"""
        PREFIX sdh: <{SDH}>
        SELECT ?artigo ?recurso WHERE {{
          VALUES ?url {{ {forms} }}
          ?recurso sdh:originalURL ?u . FILTER(str(?u) = ?url)
          ?artigo sdh:temRecursoWeb ?recurso .
        }}"""))
    if not found:
        print("(o artigo não está no grafo deste corpus)")
        return
    artigo, recurso = found[0]["artigo"], found[0]["recurso"]
    subjects = [artigo, recurso]
    for prop, node in (("temCaptura", recurso), ("temMencao", artigo)):
        subjects += [row["x"] for row in store.query(
            f"SELECT ?x WHERE {{ <{node.value}> <{SDH}{prop}> ?x }}")]
    for subject in subjects:
        print(f"\n  {subject.value.replace(SDH, 'sdh:')}")
        for row in store.query(f"SELECT ?p ?o WHERE {{ <{subject.value}> ?p ?o }}"):
            print(f"      {row['p'].value.replace(SDH, 'sdh:'):<45} {row['o'].value.replace(SDH, 'sdh:')}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--url", default=DEFAULT_URL, help="endereço original da notícia")
    parser.add_argument("--corpus", default="completo", help='completo (por omissão), por_ano, ou "" para o corpus exploratório de 125 artigos')
    parser.add_argument("--grafo", action="store_true", help="mostrar os triplos do artigo (requer .[sparql])")
    args = parser.parse_args(argv)
    url = args.url

    title("1. Endereço e classificação (corpus_classification.classify)")
    result = classify(url, None)
    print(f"endereço:   {url}")
    print(f"agrupado:   {normalize_for_grouping(url)}  (url_identity.normalize_for_grouping)")
    print(f"é artigo:   {result.is_artigo}  (motivo: {result.reason})")

    title("2. Capturas guardadas (ArquivoClient → data/raw)")
    captures = find_captures(url)
    if not captures:
        print("(nenhum texto guardado para este endereço em data/raw/texts)")
    for tstamp, path in captures:
        html = html_for(path)
        print(f"{tstamp}  texto: {path.relative_to(ROOT)}  html: {'sim' if html.is_file() else 'não'}")
    tstamp, text_path = captures[0] if captures else (None, None)
    if tstamp:
        print(f"\ncaptura mais antiga (a usada): {tstamp}")
        print(f"no Arquivo.pt: {WAYBACK}{tstamp}/{url}")

    if text_path:
        raw = text_path.read_text(encoding="utf-8", errors="replace")
        title("3a. Texto extraído pelo Arquivo.pt (início, com menus)")
        print(short(raw, 500))
        title("3b. Corpo pela variante c′ (article_body.extract_body)")
        body = extract_body(raw)
        print(f"encontrado: {body.found}  marcador final: {body.end_marker}")
        print(short(body.text) if body.found else "(sem corpo pela c′)")
        html = html_for(text_path)
        title("3c. Corpo pelo HTML (html_body.extract_html_body)")
        if html.is_file():
            hbody = extract_html_body(html.read_bytes())
            print(f"contentor: {hbody.container}  premium: {hbody.premium}")
            print(short(hbody.text) if hbody.found else "(sem corpo pelo HTML)")
        else:
            print("(sem HTML guardado)")

    title("4. Temas a partir do endereço (corpus_entities.themes_from_url)")
    for categoria, valor in themes_from_url(url):
        print(f"  {categoria:<11} {valor}")

    title("5. Entidades identificadas no texto (corpus_entities)")
    rows = [r for r in entity_rows(url, args.corpus) if r["tipo"] != "tema"]
    if not rows:
        print("(nenhuma entidade para este artigo)")
    for row in rows:
        print(f"  {row['rotulo']:<40} {row['categoria']:<12} ocorrências: {row['ocorrencias'] or '-'}  "
              f"clube coerente: {row['clube_coerente'] or '-'}")

    if args.grafo:
        title("6. O artigo no grafo RDF (consulta SPARQL)")
        try:
            graph_triples(url, args.corpus)
        except Exception as error:  # demonstração: mostrar a razão e seguir
            print(f"(não foi possível consultar o grafo: {error})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
