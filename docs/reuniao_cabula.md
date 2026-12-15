# Reunião: o que fazer, passo a passo

## Antes (15 min antes)

**Terminal 1** (o que vais mostrar):
```bash
cd semantic-driven-harvester
git pull
source .venv/bin/activate
clear
```
Deixa-o pronto, sem correr nada. Vais correr os comandos na reunião.

**Terminal 2** (aquecer, não mostrar):
```bash
cd semantic-driven-harvester
source .venv/bin/activate
python scripts/consulta_sparql.py "Sporting Clube de Braga" 2013   # carrega o grafo (≈20 s)
python scripts/demo_artigo.py --corpus "" --grafo                  # confirma que corre
```
Se der erro: `pip install -e ".[sparql]"` e repete.

**Navegador, 3 separadores, por esta ordem:**
1. `output/prototipo_completo/index.html` (protótipo final, 200 101 notícias)
2. `output/prototipo/artigos/a814f4e9386e2ba9.html` (artigo do Yony, 3 capturas)
3. https://arquivo.pt/wayback/20191120040251/https://www.record.pt/futebol/futebol-nacional/liga-nos/benfica/detalhe/yony-gonzalez-e-reforco-para-o-benfica

**Editor (VS Code), separadores abertos mas escondidos.** Só os mostras se ele pedir:

| Se perguntar por… | Ficheiro | Onde |
|---|---|---|
| o que é notícia | `src/semantic_harvester/corpus_classification.py` | `classify`, l. 140 |
| início e fim da notícia | `src/semantic_harvester/article_body.py` | `MARKERS` l. 26, `extract_body` l. 81 |
| texto pelo HTML | `src/semantic_harvester/html_body.py` | `CONTAINERS` l. 35 |
| a filtragem | `src/semantic_harvester/boilerplate.py` | l. 46 |
| as entidades | `src/semantic_harvester/corpus_entities.py` | `count_mentions` l. 226 |
| a abordagem híbrida | `src/semantic_harvester/wikidata_candidates.py` | `decide` l. 229, mínimo de 10 na l. 263 |
| a ontologia | `ontology/semantic_harvester.ttl` | |
| o SPARQL | `queries/exemplos/entidade_num_ano.rq` | |

Para abrir um ficheiro depressa, carrega em Cmd+P (Ctrl+P no Windows) e escreve o nome. Para ir a uma linha, Ctrl+G.

## Durante (≈15 min)

1. **Separador 1, o protótipo final** (3 min): o total de notícias, o gráfico por ano (com 2010–2016) e a entidade Sporting Clube de Braga com o filtro de 2013.
   > "Isto é o resultado. Agora mostro como uma notícia chega até aqui."
2. **Separador 3, o Arquivo.pt** (1 min): a notícia original do Yony, como o Arquivo.pt a guarda.
3. **Terminal 1** (5 min):
   ```bash
   python scripts/demo_artigo.py --corpus "" --grafo
   ```
   Percorre as 6 etapas: é notícia → capturas → texto com menus e corpo limpo → temas → entidade Yony (Wikidata) → triplos no grafo.
4. **Separador 2, o artigo no primeiro protótipo** (2 min): as 3 capturas e quais eram redundantes.
5. **Terminal 1, a pergunta no grafo** (2 min):
   ```bash
   python scripts/consulta_sparql.py "Sporting Clube de Braga" 2013
   ```
   > "A mesma pergunta do protótipo, feita diretamente em SPARQL sobre o grafo."
6. Se ele pedir código, usa a tabela acima.

## Se algo falhar

- Um script dá erro: mostra o protótipo e diz que o grafo está gerado e validado (os 89 valores coincidem com o protótipo).
- `consulta_sparql.py` dá 0 notícias: troca para `"Braga"` ou outro ano.
