# Guia da demonstração

Para mostrar o trabalho ao orientador (ou ao júri): onde está cada coisa no código,
que comandos correr e um artigo de exemplo seguido do Arquivo.pt até ao grafo.
Todos os comandos correm na raiz do repositório, sem rede.

## 1. Antes da reunião (10 minutos)

```bash
git pull
source .venv/bin/activate          # ou: python3 -m venv .venv && .venv/bin/pip install -e ".[sparql]"
python scripts/demo_artigo.py --corpus "" --grafo     # o exemplo, no corpus exploratório
python scripts/demo_artigo.py --grafo                 # o mesmo, no corpus alargado (se lá estiver)
```

Deixar abertos no navegador:

- `output/prototipo/index.html`: primeiro protótipo (125 artigos, páginas geradas por SPARQL);
- `output/prototipo/artigos/a814f4e9386e2ba9.html`: a página do artigo de exemplo, com o histórico de capturas;
- `output/prototipo_completo/index.html`: o protótipo final (200 101 notícias);
- a captura no Arquivo.pt:
  <https://arquivo.pt/wayback/20191120040251/https://www.record.pt/futebol/futebol-nacional/liga-nos/benfica/detalhe/yony-gonzalez-e-reforco-para-o-benfica>

E no editor: `ontology/semantic_harvester.ttl` e `queries/painel/artigos.rq`.

## 2. Roteiro (cerca de 15 minutos)

1. **O protótipo final** (`output/prototipo_completo/index.html`): o total de notícias, o
   gráfico por ano, um filtro por modalidade e a ficha de uma entidade (por exemplo,
   Sporting Clube de Braga). É o resultado; o resto explica como se chega lá.
2. **O artigo de exemplo**, com `python scripts/demo_artigo.py --corpus "" --grafo`.
   O script mostra, por ordem, cada etapa e o código que a faz:
   1. o endereço é classificado como notícia (`corpus_classification.classify`);
   2. as capturas guardadas em `data/raw/texts` e `data/raw/original_html`, e o link do Arquivo.pt;
   3. o texto extraído pelo Arquivo.pt, com os menus, e o corpo limpo pela variante c′ e pelo HTML;
   4. os temas tirados do endereço (secção, modalidade, competição, clube);
   5. a entidade identificada no texto (Yony González, Q19968627, 10 ocorrências, clube coerente);
   6. os triplos do artigo no grafo: Artigo → RecursoWeb → 3 capturas → TextoExtraido, os temas e a menção.
3. **A mesma captura no Arquivo.pt** (o link acima): comparar o que se vê na página com o corpo
   que o processo extraiu.
4. **A página do artigo no primeiro protótipo** (`output/prototipo/artigos/a814f4e9386e2ba9.html`):
   as três capturas e quais foram consideradas redundantes. É aqui que se vê a proveniência.
5. **A ontologia** (`ontology/semantic_harvester.ttl`) e uma consulta (`queries/painel/artigos.rq`):
   o protótipo final é gerado por estas consultas.
6. **Se pedir para ir ao código:** a tabela da secção 3.

## 3. Mapa do código: etapa → ficheiro e função

Todos em `src/semantic_harvester/`.

| Etapa | Ficheiro e função | O que faz |
| --- | --- | --- |
| Cliente da API | `arquivo_client.py`: `ArquivoClient.search` (l. 153), `download_extracted_text` (l. 279), `download_original_html` (l. 421) | Pedidos à TextSearch; descarrega o texto e o HTML de cada captura; repete pedidos em erros 429/503 e renova a sessão |
| Pesquisa ano a ano | `corpus_phase1.py`: `MODALIDADES`, `CLUBES`, `ATLETAS`, `COMPETICOES` (l. 82–126), `collect_term_year` (l. 169) | Os 108 termos; para cada termo e ano, até 6 páginas de 50 resultados; para numa página vazia |
| Normalização dos endereços | `url_identity.py`: `normalize_for_grouping` (l. 72) | Junta http/https, www, barras e parâmetros `ref`/`utm_*` |
| Classificação notícia / não notícia | `corpus_classification.py`: `ARTICLE_URL_SCHEMES` (l. 77), `classify` (l. 140) | Padrões `/detalhe/`, `noticia.asp?id=`, `interior.aspx?content_id=`…; exclui `/sabermais/`, «Object moved» e, em record.xl.pt, vídeos e fotogalerias |
| Corpus alargado | `corpus_completo.py`: `build` (l. 144) | Junta record.pt e record.xl.pt sem duplicados; fica a captura mais antiga |
| Corpo pela variante c′ | `article_body.py`: `MARKERS` (l. 26), `extract_body` (l. 81) | Começa no título da notícia e acaba no primeiro marcador («Mais notícias», «Últimas Notícias»…) |
| Corpo pelo HTML | `html_body.py`: `CONTAINERS` (l. 35), `extract_html_body` (l. 248) | Procura o contentor de cada geração do sítio (`readerBody`, `text_container`, `bodybox`, `<aux>`, `newsBody`, `texto`…); deteta Premium |
| Escolha c′ ou HTML | `corpus_redundancy.py`: `load_corpus` (l. 379), `to_body_corpus` (l. 446), `html_file_for` (l. 371) | c′ primeiro; HTML quando a c′ falha ou não há texto extraído |
| Filtragem do texto | `boilerplate.py`: `MIN_ARTICLES`, `MIN_MONTHS`, `MIN_ARTICLES_ANY_TIME` (l. 46–48), `Boilerplate.split` (l. 149), `build` (l. 166) | Retira frases repetidas, títulos de outras notícias e créditos de imagem antes de procurar entidades |
| Temas a partir do endereço | `corpus_entities.py`: `themes_from_url` (l. 378) | Secção, modalidade, competição e clube a partir dos segmentos do endereço |
| Vocabulário da Wikidata | `wikidata_vocabulary_alargado.py` (docstring no topo) | Consultas SPARQL à Wikidata: clubes, jogadores e atletas de 1999 a 2024 → `data/processed/caminho_b_vocabulario_wikidata_alargado.csv` |
| Identificação de entidades | `corpus_entities.py`: `load_vocabulary` (l. 117), `count_mentions` (l. 226), `analyse_article` (l. 406) | Procura as designações no corpo; regras dos nomes de pessoas (maiúscula, nomes partilhados, nomes truncados); a correspondência mais longa ganha |
| Candidatos novos | `corpus_candidate_entities.py`: `capitalized_candidates` (l. 84), `unseen_candidates` (l. 117) | Sequências com maiúscula fora do vocabulário (passagem 1 da abordagem híbrida) |
| Confirmação na Wikidata | `wikidata_candidates.py`: `candidate_query` (l. 90), `decide` (l. 229), `build_hybrid_vocabulary` (l. 266) | Nome exato e depois pesquisa; aceita só tipos previstos; desempate pela proeminência (`PROMINENCE_RATIO = 2`) |
| Grafo dos artigos | `corpus_rdf.py`: `build_one_article_graph` (l. 263); identificadores em `rdf_mapper.py` (`resource_uri`, `capture_uri`, l. 41–55) | Artigo, RecursoWeb, CapturaArquivada, TextoExtraido; identificadores por SHA-256 do endereço |
| Grafo das entidades | `corpus_entities_rdf.py`: `build_graph` (l. 112) | Tema, EntidadeMencionada (endereço da Wikidata) e Mencao com os indicadores |
| Ontologia | `ontology/semantic_harvester.ttl` | As 12 classes e as propriedades |
| Consultas e validação | `sparql_corpus.py`: `open_store` (l. 88), `run_query` (l. 142); consultas em `queries/corpus/*.rq` | Carrega o grafo no pyoxigraph e corre as 5 consultas de validação |
| Protótipo final | `navigation_corpus.py`: `read_sources_sparql` (l. 226), `build_data` (l. 302); página em `navigation_corpus_page.py`; consultas em `queries/painel/*.rq` | Prepara o `data.js` por SPARQL e escreve a página |
| Primeiro protótipo | `navigation_prototype.py` | Páginas HTML estáticas do corpus exploratório, geradas por SPARQL |

Os números de linha são de 15 de dezembro de 2026; se mudarem, procurar pelo nome da função.

## 4. Onde estão os dados

| Pasta | Conteúdo |
| --- | --- |
| `data/raw/searches/`, `data/raw/corpus_queries/` | Respostas da API em JSON, tal como vieram |
| `data/raw/texts/` | Texto extraído de cada captura: `<tstamp>_<hash16 do endereço>.txt` |
| `data/raw/original_html/` | HTML de cada captura, com o mesmo nome e `.html` |
| `data/raw/wikidata/` | Respostas da Wikidata guardadas (por isso a segunda execução leva segundos) |
| `data/processed/` | Vocabulários, tabela de clubes dos endereços, amostras e anotações da avaliação, grafo N-Triples dos artigos |
| `output/` | Resultados: CSV das entidades, grafos Turtle, protótipos, relatórios |

Só `data/processed/` (em parte) e alguns ficheiros de `output/` estão no Git; o resto está no
computador onde a recolha foi feita, e o corpus alargado está na release `v1.0-tese`.

## 5. Comandos úteis durante a reunião

```bash
python scripts/demo_artigo.py --url "<endereço de uma notícia>" --grafo   # outro artigo
python -m semantic_harvester.html_body data/raw/original_html/<ficheiro>.html  # corpo de um HTML
python -m unittest discover -s tests                                  # os 408 testes, sem rede
```

**"Que notícias falam do Braga em 2013?", direto no grafo** (sem o protótipo):

```bash
python scripts/consulta_sparql.py "Sporting Clube de Braga" 2013
```

A consulta está em `queries/exemplos/entidade_num_ano.rq` (abre-a para mostrar o SPARQL).
O nome pode ser só uma parte ("Yony"), sem distinguir maiúsculas; a coluna entre
parênteses retos mostra que entidade foi encontrada. O ano é o da captura mais
antiga, como no protótipo. Na primeira vez carrega o grafo (cerca de 20 s).
