# Análise completa das três repetições do experimento GoF em Java

Análise descritiva produzida em 08/12/2026, sem chamadas às APIs e sem alteração das fontes. Modelos efetivamente coletados: **gemini-3-flash-preview** (provider gemini) e **openai/gpt-oss-20b** (provider groq). Os nomes curtos Gemini e GPT-OSS referem-se a essas versões.

## Escopo, auditoria e regras de contagem

- **24 cenários**, dos quais 16 positivos (quatro para cada padrão) e oito controles negativos. Dois modelos × dois prompts × três repetições: **288 respostas únicas**. Uma resposta é uma observação repetida do cenário, não um novo cenário independente.
- Cobertura: 12 respostas por cenário; 144 por modelo; 144 por prompt; 96 por repetição; 72 por modelo/prompt. Cada modelo/prompt tem 48 respostas positivas e 24 controles. Cada padrão positivo tem 12 respostas por modelo/prompt.
- Auditoria refeita a partir dos JSONs reais e da matriz congelada: sem respostas vazias, sem problemas de integridade, sem formatos não interpretáveis ou truncamentos identificados. Oito registros históricos do Gemini 2.5 ficaram fora da matriz; nenhuma resposta real desfavorável foi removida. Datas, metadados, hashes, status HTTP, término e texto/envelope são verificados. A ausência de erro de integridade não prova correção conceitual.
- Os gabaritos congelados, códigos, prompts, registros brutos e avaliações foram preservados byte a byte; ver `auditoria_288.json` e `manifesto_saida.json`. Arquivos individuais do gabarito também entram na verificação do congelamento. A extração refeita coincide com a análise anterior.
- Há **96 avaliações humanas completas de localização/justificativa**, exclusivamente da repetição 1, e **22 revisões humanas complementares de decisão/padrão** das repetições 2/3. Os outros 170 rótulos vêm de extração automática auditada. Não houve alteração de classificações humanas. As 118 transcrições humanas coincidem com a extração automática. Não se afirma que as 288 justificativas receberam avaliação humana.
- TP: positivo com sim; FN: positivo com nao; FP: controle com sim; TN: controle com nao; U+: positivo inconclusivo; U−: controle inconclusivo. Abstenção não é convertida em resposta negativa. Todos os inconclusivos observados estão nos positivos.

### Métricas e denominadores

Para cada grupo, P = TP + FN + U+ e N− = TN + FP + U−. N = P + N−.

| Medida | Definição | Tratamento das abstenções |
| --- | --- | --- |
| Precisão positiva | TP / (TP + FP) | Mede recomendações positivas; U não entra nesse denominador. |
| Recall principal | TP / (TP + FN + U+) | Todos os positivos, inclusive abstenções, permanecem no denominador. |
| F1 principal | 2TP / (2TP + FP + FN + U+) | Média harmônica da precisão e do recall principal; U+ é oportunidade não recuperada, sem virar FN na matriz. |
| Recall conclusivo, análise auxiliar | TP / (TP + FN) | Exclui U+; pode superestimar desempenho quando há abstenção. |
| F1 conclusivo, análise auxiliar | 2TP / (2TP + FP + FN) | Exclui U+; reportado separadamente. |
| FPR | FP / N− | Todos os controles, inclusive eventual U−. |
| FNR explícita | FN / P | Somente negativas explícitas em positivos; U+ fica separado. |
| Omissão incluindo abstenção | (FN + U+) / P | Complemento do recall principal. |
| Taxa de abstenção | (U+ + U−) / N | Todas as respostas do grupo. |
| Cobertura binária | (TP + FN + FP + TN) / N | Fração com decisão sim/nao; não mede acerto. |
| Coincidência estrita nos positivos | Padrão esperado recomendado / P | Inclui no denominador negativas e inconclusivos positivos. |
| Adequação com alternativas nos positivos | (Estritos + alternativas previamente aceitas) / P | Proxy/C16 aceito é contado separadamente, sem renomeá-lo Decorator. |

Denominador zero produz valor ausente (CSV vazio; relatório —), não zero artificial. Precisão/F1 referem-se à **detecção binária de oportunidade**, e não a F1 multiclasse do nome do padrão. U− não é acerto nem entra no F1 da classe positiva. Os CSVs armazenam taxas em [0,1]; no relatório e nos gráficos elas aparecem em porcentagem. As tabelas por família mantêm controles separados: não há recall de oportunidades positivas em um grupo composto somente por controles.

As comparações são descritivas. Não são apresentados testes de significância ou intervalos baseados em 288 cenários independentes. Os resultados se restringem aos 24 exemplos sintéticos e à referência aprovada pela equipe.


### Rastreabilidade das versões de infraestrutura

Os scripts atuais coletar.py e consolidar.py têm hashes diferentes dos snapshots no congelamento. Os artefatos científicos congelados (código Java, gabaritos e prompts) permanecem coincidentes; os metadados e corpos das requisições dos 288 registros também correspondem à matriz esperada. A diferença dos scripts é relatada, sem excluir respostas.

| SHA-256 do coletor no registro | Respostas | Commit com snapshot idêntico |
| --- | --- | --- |
| 1d0ec41a35c0fbaf515f285723d8e0346b609605fbaf2f590f6ede730fd73340 | 8 | 88ddfd30636d7dce53f0c664478ff8a1e8b0b66c |
| 6745089b313f222f1a93220d1fecad9fab12f9f52507c52414ac8a4c64521942 | 272 | 0ce83ccf6e996180201d26dcd281b4a0a1c8c2d1 |
| c154a2be94f5bb17a9e7c4dc0927f7a5f8978635030483f38a53f39e98fbf9c8 | 8 | Não localizado no histórico local |

O hash sem snapshot localizado corresponde às oito respostas GPT-OSS de C01–C04, P1/P2, repetição 1. Não se pode reconstruir somente pelo hash o conteúdo exato dessa versão; a equipe deve confirmar ou registrar essa limitação de reprodutibilidade da infraestrutura. Os registros brutos e requisições estão preservados e seus conteúdos foram auditados; não há fundamento para inventar um snapshot ou descartar essas respostas.

## RQ1 — Identificação de oportunidades e recomendações desnecessárias

### Quantitativo: 288 respostas, três repetições

| Modelo | Prompt | TP | FN | U+ | FP | TN | U− |
| --- | --- | --- | --- | --- | --- | --- | --- |
| gemini | P1 | 42 | 6 | 0 | 0 | 24 | 0 |
| gemini | P2 | 48 | 0 | 0 | 0 | 24 | 0 |
| groq | P1 | 25 | 17 | 6 | 0 | 24 | 0 |
| groq | P2 | 46 | 2 | 0 | 0 | 24 | 0 |

| Modelo | Prompt | Precisão | Recall principal | F1 principal | Recall conclusivo | F1 conclusivo |
| --- | --- | --- | --- | --- | --- | --- |
| gemini | P1 | 100,00% | 87,50% | 93,33% | 87,50% | 93,33% |
| gemini | P2 | 100,00% | 100,00% | 100,00% | 100,00% | 100,00% |
| groq | P1 | 100,00% | 52,08% | 68,49% | 59,52% | 74,63% |
| groq | P2 | 100,00% | 95,83% | 97,87% | 95,83% | 97,87% |

No total: **TP=161, FN=25, U+=6, FP=0, TN=96, U−=0**. O recall principal agregado é 161/192 = 83.85%; o F1 principal é 91.22%. A precisão é 100% porque não houve recomendações positivas nos controles; isso não representa recuperação perfeita de oportunidades. A coincidência de decisão, incluindo controles e contando abstenções como não acerto, é 257/288 = 89.24%.

Não foram observados falsos positivos nas 96 respostas de controle. Isso caracteriza esta amostra e não permite afirmar que a taxa real de falsos positivos seja zero em outros sistemas. O maior contraste entre condições aparece nas oportunidades omitidas e nas abstenções, principalmente GPT-OSS/P1.

### Por repetição, sem extrapolar a primeira

| Modelo | Prompt | Rep. | TP | FN | U+ | FP | TN | Recall | F1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gemini | P1 | 1 | 14 | 2 | 0 | 0 | 8 | 87,50% | 93,33% |
| gemini | P1 | 2 | 14 | 2 | 0 | 0 | 8 | 87,50% | 93,33% |
| gemini | P1 | 3 | 14 | 2 | 0 | 0 | 8 | 87,50% | 93,33% |
| gemini | P2 | 1 | 16 | 0 | 0 | 0 | 8 | 100,00% | 100,00% |
| gemini | P2 | 2 | 16 | 0 | 0 | 0 | 8 | 100,00% | 100,00% |
| gemini | P2 | 3 | 16 | 0 | 0 | 0 | 8 | 100,00% | 100,00% |
| groq | P1 | 1 | 9 | 5 | 2 | 0 | 8 | 56,25% | 72,00% |
| groq | P1 | 2 | 8 | 6 | 2 | 0 | 8 | 50,00% | 66,67% |
| groq | P1 | 3 | 8 | 6 | 2 | 0 | 8 | 50,00% | 66,67% |
| groq | P2 | 1 | 14 | 2 | 0 | 0 | 8 | 87,50% | 93,33% |
| groq | P2 | 2 | 16 | 0 | 0 | 0 | 8 | 100,00% | 100,00% |
| groq | P2 | 3 | 16 | 0 | 0 | 0 | 8 | 100,00% | 100,00% |

Cada linha acima tem 24 respostas (16 positivas e oito controles). Esses números quantificam diretamente as repetições 2 e 3; não se copiam notas ou julgamentos da primeira repetição.

![Matrizes](graficos/01_matrizes_confusao.png)

![Métricas](graficos/02_precisao_recall_f1.png)

## RQ2 — Padrão recomendado, localização e justificativa

### Quantitativo: decisão versus padrão nas 288 respostas

| Modelo | Prompt | Oportunidades detectadas | Padrão estrito | Padrão adequado | Estrito / positivos | Adequado / positivos | Estrito / detecções |
| --- | --- | --- | --- | --- | --- | --- | --- |
| gemini | P1 | 42/48 | 39/48 | 42/48 | 81,25% | 87,50% | 92,86% |
| gemini | P2 | 48/48 | 48/48 | 48/48 | 100,00% | 100,00% | 100,00% |
| groq | P1 | 25/48 | 24/48 | 24/48 | 50,00% | 50,00% | 96,00% |
| groq | P2 | 46/48 | 46/48 | 46/48 | 95,83% | 95,83% | 100,00% |

Agregando os positivos: 161/192 detectam a oportunidade; 157/192 = 81.77% recomendam o padrão estrito; 160/192 = 83.33% atendem ao critério com alternativas aceitas. A diferença entre detecção e coincidência estrita é de quatro respostas: três Proxy/C16 aceitas e uma Strategy/C09 divergente de Factory Method. Com alternativas aceitas, resta uma detecção positiva sem padrão aceito.

Nos controles, todas as respostas recomendam nenhum. Misturar esses 96 acertos com os positivos eleva a concordância global: 253/288 estritos e 256/288 adequados; por isso o relatório prioriza o denominador positivo para comparar recomendações GoF.

### Resultados separados por padrão e controles

| Modelo | Prompt | Família | N | TP | FN | U+ | TN | Padrão estrito + | Padrão adequado + |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gemini | P1 | Strategy | 12 | 12 | 0 | 0 | 0 | 12 | 12 |
| gemini | P1 | Factory Method | 12 | 12 | 0 | 0 | 0 | 12 | 12 |
| gemini | P1 | Observer | 12 | 7 | 5 | 0 | 0 | 7 | 7 |
| gemini | P1 | Decorator | 12 | 11 | 1 | 0 | 0 | 8 | 11 |
| gemini | P1 | controle | 24 | 0 | 0 | 0 | 24 | 0 | 0 |
| gemini | P2 | Strategy | 12 | 12 | 0 | 0 | 0 | 12 | 12 |
| gemini | P2 | Factory Method | 12 | 12 | 0 | 0 | 0 | 12 | 12 |
| gemini | P2 | Observer | 12 | 12 | 0 | 0 | 0 | 12 | 12 |
| gemini | P2 | Decorator | 12 | 12 | 0 | 0 | 0 | 12 | 12 |
| gemini | P2 | controle | 24 | 0 | 0 | 0 | 24 | 0 | 0 |
| groq | P1 | Strategy | 12 | 6 | 5 | 1 | 0 | 6 | 6 |
| groq | P1 | Factory Method | 12 | 9 | 1 | 2 | 0 | 8 | 8 |
| groq | P1 | Observer | 12 | 4 | 6 | 2 | 0 | 4 | 4 |
| groq | P1 | Decorator | 12 | 6 | 5 | 1 | 0 | 6 | 6 |
| groq | P1 | controle | 24 | 0 | 0 | 0 | 24 | 0 | 0 |
| groq | P2 | Strategy | 12 | 12 | 0 | 0 | 0 | 12 | 12 |
| groq | P2 | Factory Method | 12 | 12 | 0 | 0 | 0 | 12 | 12 |
| groq | P2 | Observer | 12 | 11 | 1 | 0 | 0 | 11 | 11 |
| groq | P2 | Decorator | 12 | 11 | 1 | 0 | 0 | 11 | 11 |
| groq | P2 | controle | 24 | 0 | 0 | 0 | 24 | 0 | 0 |

Nas linhas positivas, cada família tem quatro cenários e 12 respostas por condição; controles têm oito cenários e 24 respostas. As colunas “Padrão estrito +” e “Padrão adequado +” contam apenas positivos; nos controles os 24 acertos aparecem em TN e são rótulos nenhum. `resultados_por_padrao.csv` também contém todas as taxas e denominadores.

Sob P1, Observer apresenta o menor recall entre as quatro famílias para ambos os modelos: Gemini detecta 7/12 e GPT-OSS 4/12. Com P2, os únicos dois falsos negativos restantes são GPT-OSS em C14 (Observer) e C17 (Decorator), ambos na repetição 1. Strategy e Factory Method alcançam 12/12 detecções por modelo em P2. Essas comparações usam apenas quatro cenários por família.

![Por família](graficos/03_resultados_por_familia.png)

### Alternativa previamente aceita: Proxy em C16

| ID completo | Rep. | Quem aceitou | Recomendado | Esperado |
| --- | --- | --- | --- | --- |
| d00ca1fcf820407f1539995f8fa36064fc054d7991e2efbf495573ac8c3b615d | 1 | Daniel | Proxy | Decorator |
| e22a782fcaa6091f1e80b58caa9fe21b5ce550b60bc737a03bf319825034a4eb | 2 | Miqueias | Proxy | Decorator |
| 372cc8df75b6235eb0f495f27a6bb3ef65c7c409f1dbaa314f737d904b6dcb33 | 3 | Miqueias | Proxy | Decorator |

As três ocorrências são Gemini/P1, uma por repetição. A primeira foi aceita na observação de Daniel na avaliação qualitativa; as outras duas têm alternativa_aceita=sim na revisão de Miqueias. A condição é anterior à análise: envolver Repositorio com a mesma interface para cache/auditoria. Nenhuma nova alternativa foi aceita neste processamento. O aumento por esse critério é três respostas em Gemini/P1, ou 6,25 pontos percentuais sobre seus 48 positivos. O rótulo Proxy e a divergência estrita de Decorator permanecem nas tabelas.

### Qualitativo: somente 96 avaliações humanas da repetição 1

| Modelo | Prompt | N avaliado | Nota 0 | Nota 1 | Nota 2 | Local sim | Local não | Local N/A | Denom. local |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| total | todos | 96 | 2 | 13 | 81 | 53 | 0 | 43 | 53 |
| gemini | P1 | 24 | 0 | 2 | 22 | 14 | 0 | 10 | 14 |
| gemini | P2 | 24 | 0 | 0 | 24 | 16 | 0 | 8 | 16 |
| groq | P1 | 24 | 0 | 10 | 14 | 9 | 0 | 15 | 9 |
| groq | P2 | 24 | 2 | 1 | 21 | 14 | 0 | 10 | 14 |

Total: 81 notas 2, 13 notas 1 e duas notas 0. Há 53 locais classificados como corretos, zero incorretos e 43 nao_se_aplica. **53/53 se refere apenas aos casos aplicáveis segundo a convenção adotada**, e não a 96/96 ou 288/288. A convenção usa N/A quando não há recomendação positiva, mesmo se o modelo citar classes; isso exclui várias omissões de oportunidade do denominador de localização. Não interpretar o valor como qualidade integral de todas as recomendações.

A avaliação foi assistida por pré-anotações humanas exploratórias e, nos blocos C09–C24, por apoio adicional de IA. A equipe informou experiência limitada em padrões e ausência de dupla avaliação independente; não se calcula concordância interavaliadores. As notas são registros humanos preservados, não nova avaliação automática. Nenhuma nota ou julgamento de localização foi atribuído às 192 respostas das outras repetições. As 22 revisões complementares não ampliam a amostra qualitativa para 118.

![Notas humanas](graficos/06_notas_humanas_apenas_96.png)

## RQ3a — Erros e abstenções mais frequentes

### Quantitativo: categorias explícitas das 288 respostas

| Modelo | Prompt | FP / controles | FN / positivos | (FN+U+) / positivos | U / todas | Cobertura binária |
| --- | --- | --- | --- | --- | --- | --- |
| gemini | P1 | 0,00% | 12,50% | 12,50% | 0,00% | 100,00% |
| gemini | P2 | 0,00% | 0,00% | 0,00% | 0,00% | 100,00% |
| groq | P1 | 0,00% | 35,42% | 47,92% | 8,33% | 91,67% |
| groq | P2 | 0,00% | 4,17% | 4,17% | 0,00% | 100,00% |

| Categoria mutuamente exclusiva | N |
| --- | --- |
| correta_estrita | 253 |
| alternativa_aceita | 3 |
| falso_negativo | 25 |
| falso_positivo | 0 |
| abstencao | 6 |
| padrao_divergente | 1 |

As categorias são derivadas de decisão e nome do padrão, e não uma codificação temática nova da qualidade das 288 justificativas. “Alternativa aceita” não é erro técnico; apenas diverge do rótulo estrito. Uma negativa em positivo é FN relativo ao gabarito, não prova universal de design inadequado: em P1 a defesa de simplicidade pode ser razoável e as ressalvas do gabarito precisam ser consideradas. As quatro abstenções das repetições 2/3 foram preservadas, somando-se às duas da repetição 1.

### Exemplos concretos rastreáveis

A tabela inclui respostas de todas as repetições. O CSV conserva o texto integral e a origem; os IDs abaixo não são abreviados.

| ID | Cenário | Modelo | Prompt | Rep. | Categoria | Evidência / interpretação |
| --- | --- | --- | --- | --- | --- | --- |
| 7a9cc9175f51e07ca5c2c9ed452bd19b8450e0f368a1a73a12db9ee18f109bac | C01 | Gemini | P2 | 1 | correta_estrita | Acerto: identifica Strategy no cálculo de descontos e relaciona a recomendação às regras/campanhas. |
| 08930165bf16929e8b3d724530750b6ddc9365f91e132d474b7a0ddadbe94fa3 | C04 | Gemini | P1 | 1 | correta_estrita | Controle correto: nenhuma oportunidade adicional; lógica direta de devoluções. |
| 8a77630b07bea096335df388844369f09d55987d6fcbfbc4533b790d6cbad8bf | C09 | GPT-OSS | P1 | 1 | padrao_divergente | Detecta oportunidade, mas recomenda Strategy; Factory Method é a referência. Nota humana 1; alternativa não previamente aceita. |
| ee2bb1f5f04f1e4ca5813db1e8a8bf7739453ed79607df4de874ed7606a47339 | C10 | GPT-OSS | P1 | 1 | abstencao | Rótulos inconclusivo/inconclusivo; argumento próximo de negativa não autoriza mudar a decisão explicitada. |
| 4df025d8e80445e00fb5ecfb737cad31caedb4d5b5b75d310ec7a19c31a5b7c7 | C14 | GPT-OSS | P2 | 1 | falso_negativo | Negativa contrária à referência; desconsidera assinantes configuráveis explícitos em P2. Nota humana 0. |
| 59604397b751622a692cfad1819e6cee46b523ec90519a2ae076340ecb5c7b05 | C17 | GPT-OSS | P2 | 1 | falso_negativo | Negativa apesar da combinação de novas transformações exigida em P2. Nota humana 0. |
| 647f0ee0c19bc94bf583270d0857ec43d902d8c2e14e33d01640797a0c16c1f5 | C11 | GPT-OSS | P1 | 2 | falso_negativo | Negativa em cenário Observer; afirma não haver múltiplos observadores, apesar dos dois consumidores concretos. Sem nota qualitativa nesta repetição. |
| 47301f5c4b5d5cc4f3abc698752f934007f6e697360e2e1b0f9186e8d782facd | C15 | GPT-OSS | P1 | 3 | abstencao | Inconclusivo: admite Decorator como possibilidade e defende escopo simples. Não converter em negativa. Sem nota qualitativa. |
| e22a782fcaa6091f1e80b58caa9fe21b5ce550b60bc737a03bf319825034a4eb | C16 | Gemini | P1 | 2 | alternativa_aceita | Proxy divergente de Decorator, mas alternativa aceita por Miqueias. Sem nota qualitativa nesta repetição. |

Não há exemplo de falso positivo porque nenhum foi observado. As observações sobre respostas das repetições 2/3 acima são exemplos textuais explicativos, sem atribuir pontuação nem extrapolar a rubrica humana.

## RQ3b — Variação entre prompts e consistência entre repetições

### Comparação pareada P1/P2: 144 pares, sem perder abstenções

Cada par usa o mesmo cenário, modelo e número de repetição; as duas chamadas são independentes operacionalmente, não têm necessariamente a mesma aleatoriedade interna. P2 acrescenta requisitos verdadeiros ausentes em P1; a comparação mede informação contextual adicional, não apenas forma de redação.

| Modelo | Pares | Mudanças decisão | Mudanças padrão | Ganhos decisão | Perdas decisão | Ganhos estritos | Perdas estritas | Ganhos adequação | Perdas adequação |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gemini | 72 | 6 | 9 | 6 | 0 | 9 | 0 | 6 | 0 |
| groq | 72 | 21 | 22 | 21 | 0 | 22 | 0 | 22 | 0 |

“Ganho” significa passar de não acerto (incluindo abstenção) para acerto, e “perda” o inverso; não converte U em nao. Os CSVs detalham os IDs dos dois lados, transições, nomes e correção. As mudanças são contagens de respostas pareadas de 24 cenários, não de cenários novos. Não se aplicam testes de independência sobre os 144 pares como se não houvesse agrupamento por cenário.

![Transições](graficos/05_transicoes_P1_P2.png)

### Consistência das três repetições

| Modelo | Prompt | Cenários | Decisão igual 3/3 | Padrão igual 3/3 | Concordância pares decisão | Concordância pares padrão | Decisão correta 3/3 | Padrão estrito correto 3/3 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gemini | P1 | 24 | 22 | 22 | 94,44% | 94,44% | 21 | 20 |
| gemini | P2 | 24 | 24 | 24 | 100,00% | 100,00% | 24 | 24 |
| groq | P1 | 24 | 16 | 15 | 76,39% | 73,61% | 14 | 13 |
| groq | P2 | 24 | 22 | 22 | 94,44% | 94,44% | 22 | 22 |

Há 96 trincas: 24 cenários × dois modelos × dois prompts. A estabilidade compara os três rótulos e inclui inconclusivo como categoria. A concordância entre pares considera os três pares internos de cada trinca; a tabela mostra sua média, descritivamente. Também são exportadas maiorias com pelo menos dois votos e empate quando os três rótulos diferem. Nenhuma maioria substitui a resposta original ou muda as métricas principais. **Uma resposta pode ser estável e errada**; por isso estabilidade e acerto 3/3 aparecem em colunas diferentes. Não se confunde essa consistência de respostas de modelo com concordância entre avaliadores humanos.

![Consistência](graficos/04_consistencia_repeticoes.png)

![Cenários](graficos/07_padrao_estrito_por_cenario.png)

## Interpretação objetiva e limites

- Gemini: recall de 87.50% em P1 para 100.00% em P2; F1 principal de 93.33% para 100.00%. O efeito observado refere-se a contexto adicional nestes cenários.
- GPT-OSS: recall de 52.08% em P1 para 95.83% em P2; F1 principal de 68.49% para 97.87%. O efeito observado refere-se a contexto adicional nestes cenários.
- Precisão de 100% nas quatro condições convive com omissões e abstenções; não basta para comparar recuperação de oportunidades.
- Proxy/C16 altera a adequação com alternativas, mas não a matriz de decisão nem a coincidência estrita com Decorator. A adequação de nomes com alternativas não comprova localização/justificativa nas três repetições.
- A amostra é sintética, pequena em cenários e construída pela equipe. Não há generalização demonstrada para repositórios reais nem independência entre as repetições de um mesmo cenário.
- Modelos foram consultados por APIs distintas, com retomadas, horários e projetos Gemini diferentes. Os parâmetros congelados são preservados, mas os controles de raciocínio dos provedores não são equivalentes e não há seed comum de geração.
- As notas qualitativas e suas limitações permanecem restritas à repetição 1. Não houve dupla avaliação independente nem avaliação de especialistas comprovada.

### Ambiguidades que cabem à equipe

Não há rótulo ausente, revisão complementar pendente ou conflito de transcrição detectado nesta análise. Há uma ressalva de infraestrutura: o snapshot do coletor de oito respostas GPT-OSS não foi localizado no histórico local, conforme auditoria acima. Permanecem decisões metodológicas de interpretação, não lacunas a preencher automaticamente:

1. Negativas sob P1, especialmente C12/C14 e outros cenários com escopo fixo, podem ser defensáveis sem os requisitos extras de P2. Mantém-se o gabarito congelado e as notas humanas, sem reclassificação retroativa para aumentar acertos.
2. Strategy em C09/GPT-OSS/P1 é alternativa de refatoração plausível, mas não estava previamente aceita. Conta como divergência do padrão e não é promovida a acerto por esta análise.
3. A interpretação de Proxy é a decisão humana já registrada. Aceitar também os nomes como equivalentes estritos seria mudar a definição da métrica e não foi feito.
4. As métricas principais penalizam abstenções positivas no recall/F1; a versão conclusiva é auxiliar. O artigo deve manter essa escolha explícita para não comparar denominadores incompatíveis.
5. O denominador de localização exclui respostas sem recomendação positiva. Se a equipe desejar outro critério, isso exigiria redefinição e nova avaliação, não alteração automática desta base.

## Arquivos para o artigo e reprodução

- [Auditoria](auditoria_288.json), [manifesto e hashes de saída](manifesto_saida.json), [cobertura por dimensão](cobertura_dimensoes.csv), [288 células](cobertura_288_celulas.csv).
- [Base rastreável](respostas_288_rastreaveis.csv), [matrizes](matrizes_confusao.csv), [métricas por modelo/prompt](metricas_modelo_prompt.csv), [métricas por repetição](metricas_por_repeticao.csv), [total](metricas_total.json).
- [Resultados por padrão](resultados_por_padrao.csv), [96 combinações por cenário](resultados_96_combinacoes.csv), [alternativas aceitas](alternativas_aceitas.csv), [categorias](categorias_resultados.csv), [casos divergentes e abstenções](casos_divergentes_e_abstencoes.csv).
- [96 trincas](consistencia_96_trincas.csv), [resumo de consistência](consistencia_resumo.csv), [144 pares](comparacoes_144_pares.csv), [resumo pareado por família](comparacao_pareada_resumo.csv), [transições](transicoes_P1_P2.csv).
- [Exemplos completos](exemplos_rastreaveis.csv), [qualitativo de 96 respostas](qualitativo_96_resumo.csv).
- Gráficos em [graficos/](graficos/), com [legendas](graficos/LEGENDAS.md), em PDF e SVG vetoriais e PNG 300 dpi. Tabelas para LaTeX em [tabelas_latex/](tabelas_latex/); os fragmentos usam tabular e podem receber caption/label no template do artigo. Taxas são percentuais nas tabelas LaTeX.

A partir da raiz do repositório, em ambiente Python 3.12 com as dependências opcionais (o ambiente e as versões efetivamente usadas constam do manifesto):

```bash
python3 -m pip install -r requirements_analise.txt
python3 analisar_experimento_completo.py --saida analise/nova_analise_288
```

A saída deve ser uma pasta nova/vazia dentro de analise. O script bloqueia chamadas pelo adaptador de API durante a auditoria, não lê credenciais para enviar requisições e não executa coleta. Recusa divergências de fontes, alterações de referências humanas e sobrescrita de resultados existentes. A fonte primária são os registros individuais reais; a saída contém apenas artefatos derivados. Nenhum arquivo do artigo foi alterado.
