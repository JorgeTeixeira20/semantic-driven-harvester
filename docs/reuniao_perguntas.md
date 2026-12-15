# Perguntas prováveis: o que disseste e o que dizer

Cada pergunta tem a tua resposta do ensaio (✗ o que estava mal ou faltava) e a resposta a dar (✓).

**1. O que faz o sistema e o que não existia?**
✗ "Organiza através de RDF e ontologia e triplos RDF": repete a mesma ideia e não diz o que não existia.
✓ "O Arquivo.pt guarda páginas, não notícias. Não lhe consigo perguntar 'que notícias falam do Braga em 2013'. O meu sistema recolhe as notícias do Record, tira o texto, identifica os temas e as entidades (ligadas à Wikidata) e guarda tudo num grafo RDF descrito por uma ontologia. Com isso, essa pergunta já tem resposta, no protótipo ou em SPARQL."

**2. Onde decides se é notícia? E se os endereços mudarem?**
✗ Não sabias o caminho do ficheiro, e faltou a segunda parte.
✓ "Em `corpus_classification.py`, na função `classify`, pelo padrão do endereço, por exemplo `/detalhe/`. Se o Record mudar o formato, as notícias novas deixam de ser reconhecidas e é preciso juntar o padrão novo. Foi o que fiz para o `record.xl.pt`. É uma limitação."

**3. Porquê o HTML?**
✓ A tua resposta estava certa. Junta os números: "Em 1999–2009, o corpo veio do HTML em 36 856 de 48 357 notícias. Em 2010–2016, o HTML deu texto a 22 898 notícias que não tinham nenhum."

**4. Como sabe onde começa e acaba a notícia?**
✗ As "maiúsculas consecutivas" não são desta parte (são da identificação de entidades), e não há RSS.
✓ "Há dois caminhos. No texto extraído, procuro o título da notícia: o corpo começa aí e acaba no primeiro marcador de fim, como 'Mais notícias' ou 'Veja também'. Sem texto, vou ao HTML e procuro a caixa onde o sítio punha a notícia, que mudou de época para época. Se nada resultar, a notícia fica sem corpo, em vez de ficar com texto errado. No fim, filtro as frases repetidas em muitas notícias, os títulos de outras notícias e os créditos de fotografia."

**5. Para que serve a ontologia, na prática?**
✗ "Entra na parte final, só para organizar": desvaloriza o título da tese ("orientado por ontologias").
✓ "Não decide o que pesquisar, porque os termos de pesquisa vieram dos endereços do Record. Define o que cada etapa tem de produzir: o artigo, as capturas, os temas, as menções e as entidades. A extração e a identificação de entidades foram feitas para preencher essa estrutura. Pô-la a guiar também a pesquisa ficou como trabalho futuro." (Secção 5.5 da tese.)

**6. Como sabes que é aquele Yony da Wikidata?**
✗ "Privilegiou-se a entidade com mais referências": isso só acontece na abordagem híbrida, quando há vários resultados.
✓ "O Yony veio do vocabulário inicial, construído a partir da Wikidata: os jogadores que passaram por clubes portugueses. O identificador já é conhecido à partida, e o sistema só procura o nome no texto. Além disso, o clube da notícia (Benfica) bate com os clubes dele na Wikidata. O sistema não analisa o contexto: se houvesse dois Yony no vocabulário, a menção ficava com um identificador próprio, sem escolher nenhum. Os homónimos são uma das causas principais de erro."

**7. O que é a abordagem híbrida? Porquê 10?**
✗ "Menos de 10 artigos": é **pelo menos** 10. E as duas passagens são automáticas.
✓ "A primeira passagem usa um vocabulário fechado, tirado da Wikidata. Na segunda, procuro no texto nomes com maiúscula que não estão no vocabulário e vejo se existem na Wikidata. Só procurei os que aparecem em pelo menos 10 notícias: os nomes muito raros são muitas vezes ruído, e assim fiz menos consultas à Wikidata. Dos 16 175 candidatos, aceitei 4 272."

**8. A cobertura de 28,9 % não é baixa?**
✗ Faltaram os números, e não é a Wikidata que é "reduzida".
✓ "É baixa. Nas 30 notícias, dois terços das entidades que falharam (67,4 %) não estão no vocabulário: atletas estrangeiros, escalões de formação, competições internacionais. Outros 19,4 % são de notícias sem corpo. Contando só as entidades do vocabulário em notícias com corpo, o sistema encontra 75,5 %. Em 2010–2016, a cobertura é de 48,8 %. O limite está sobretudo no vocabulário."

**9. Porquê uma só captura por artigo?**
✗ "Assumi": não assumiste, mediste.
✓ "No corpus exploratório recolhi todas as capturas e comparei-as. Em 112 de 121 artigos, o texto da notícia era sempre o mesmo; o que mudava eram os menus. Por isso, no corpus grande fiquei com a captura mais antiga, a mais próxima da publicação. Cada captura extra são mais pedidos ao Arquivo.pt, e a recolha já tinha levado muitas horas."

**10. As notícias do Braga em 2013?**
✓ No protótipo: a entidade Sporting Clube de Braga, com o filtro de 2013. No grafo: `python scripts/consulta_sparql.py "Sporting Clube de Braga" 2013`, com a consulta em `queries/exemplos/entidade_num_ano.rq`. Junta: "Em 2013, as notícias vêm do `record.xl.pt`. O ano é o da captura mais antiga, uma aproximação da data de publicação."

**11. O que fizeste tu e o que fez a IA?**
✗ "Todo o código foi feito por IA", sem mais nada: soa a que não sabes o que lá está. E diz "cobertura", não "recall".
✓ "O código foi escrito com uma ferramenta de IA, a partir das minhas instruções, e isso está declarado na tese. As decisões foram minhas: o Record e o Arquivo.pt, ficar com a captura mais antiga, juntar o `record.xl.pt` para 2010–2016, o âmbito das entidades e que regras corrigir depois de ver os erros. Revi as amostras de avaliação à mão. A anotação feita com apoio da IA foi verificada, e parte foi repetida às cegas. A IA também me ajudou a escolher métodos, como os intervalos de Wilson, e a rever o texto."

**12. Com mais três meses?**
✓ A tua ideia estava certa. Torna-a concreta: "Primeiro, a desambiguação. Os erros que mais pesam são os homónimos e os nomes curtos: só a variante 'Costa' associa mal 2 397 artigos. O sistema já sabe se o clube da notícia bate com os do jogador, mas não usa isso para decidir. Usaria isso e a modalidade. Depois, alargaria o vocabulário a atletas estrangeiros e competições internacionais. Por fim, poria a ontologia a guiar também a pesquisa."

**Bónus: os intervalos de Wilson.**
✓ "As amostras são pequenas, por isso cada percentagem tem incerteza. O intervalo mostra que valores são compatíveis com a amostra, a 95 %. Usei o de Wilson porque, com amostras pequenas e valores perto de 100 %, a fórmula habitual pode dar mais de 100 %."
