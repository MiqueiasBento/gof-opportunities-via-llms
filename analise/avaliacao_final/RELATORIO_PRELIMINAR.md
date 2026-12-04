# Análise automática preliminar — 04/12/2026

**Não contém avaliações humanas de localização ou justificativa.** A rubrica humana é 0: incorreta, contraditória ou sem relação com o código; 1: parcialmente adequada, genérica ou incompleta; 2: tecnicamente adequada, vinculando evidências do código à recomendação ou à decisão de não aplicar padrão.

Auditoria: 288 respostas atuais, 288 combinações únicas; 0 vazias, 0 problemas de integridade, 0 formatos não interpretáveis e 6 decisões explicitamente inconclusivas. 8 registros históricos excluídos. 0 grupos têm texto integral idêntico; são sinalizados, mas não excluídos automaticamente.

## Matriz de confusão e métricas por modelo/prompt

| Modelo | Prompt | TP | FN | U+ | FP | TN | U− | Recall (n=48) | FPR (n=24) | Padrão exato positivos (n=48) | Alternativa condicional |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| gemini | P1 | 42 | 6 | 0 | 0 | 24 | 0 | 87.50% | 0.00% | 39/48 (81.25%) | 3 |
| gemini | P2 | 48 | 0 | 0 | 0 | 24 | 0 | 100.00% | 0.00% | 48/48 (100.00%) | 0 |
| groq | P1 | 25 | 17 | 6 | 0 | 24 | 0 | 52.08% | 0.00% | 24/48 (50.00%) | 0 |
| groq | P2 | 46 | 2 | 0 | 0 | 24 | 0 | 95.83% | 0.00% | 46/48 (95.83%) | 0 |

Total: TP=161, FN=25, U+=6, FP=0, TN=96, U−=0. Recall=161/192 (83.85%); FPR=0/96 (0.00%).

## Comparação pareada e estabilidade

Comparação pareada: 144 pares (24 cenários × 2 modelos × 3 repetições), com 27 mudanças de decisão e 31 mudanças de padrão.

| Modelo | Prompt | Decisão idêntica nas 3 repetições | Padrão idêntico nas 3 repetições |
| --- | --- | ---: | ---: |
| gemini | P1 | 22/24 | 22/24 |
| gemini | P2 | 24/24 | 24/24 |
| groq | P1 | 16/24 | 15/24 |
| groq | P2 | 22/24 | 22/24 |

## Casos para revisão

35 respostas sinalizadas em `casos_revisao.csv`. O arquivo mantém o texto original integral.
- C01, groq, P1, repetição 1: divergencia_decisao, divergencia_padrao; decisão `nao`, padrão `nenhum`; ID `3ae10b0707699e3f97e8459dbc25b6bd3826c8f633d01b3baed0ee877560560b`.
- C01, groq, P1, repetição 2: divergencia_decisao, divergencia_padrao; decisão `nao`, padrão `nenhum`; ID `2b7a29ca824e4ac9a4bd447e65779d35aa5aa5ab93198b3e3c91fe934971c0f4`.
- C05, groq, P1, repetição 1: divergencia_decisao, divergencia_padrao; decisão `nao`, padrão `nenhum`; ID `b2ec687d77546c88561dba4c14f8bbce9f69ccfd85e6426b52fd5e747c996f8a`.
- C05, groq, P1, repetição 2: decisao_inconclusiva; decisão `inconclusivo`, padrão `inconclusivo`; ID `45043891f0f41ed1393bd622a515900f46c5d09df204a07a45ce18011f2f238b`.
- C05, groq, P1, repetição 3: divergencia_decisao, divergencia_padrao; decisão `nao`, padrão `nenhum`; ID `075b80bb91241d7fef971d87150f3311d1545f9af36b10ccd0cfc5c7bf9f04f6`.
- C06, groq, P1, repetição 1: divergencia_decisao, divergencia_padrao; decisão `nao`, padrão `nenhum`; ID `dccc6e74c476b6172a802b89a00f4121becaadff11a60ae78ce8988727eff696`.
- C09, groq, P1, repetição 1: divergencia_padrao; decisão `sim`, padrão `Strategy`; ID `8a77630b07bea096335df388844369f09d55987d6fcbfbc4533b790d6cbad8bf`.
- C10, groq, P1, repetição 1: decisao_inconclusiva; decisão `inconclusivo`, padrão `inconclusivo`; ID `ee2bb1f5f04f1e4ca5813db1e8a8bf7739453ed79607df4de874ed7606a47339`.
- C10, groq, P1, repetição 2: decisao_inconclusiva; decisão `inconclusivo`, padrão `inconclusivo`; ID `40e669a4da9f7d00e3582ac01f4daf1d0c053e536464a12dcd8c5ec5027ceb88`.
- C10, groq, P1, repetição 3: divergencia_decisao, divergencia_padrao; decisão `nao`, padrão `nenhum`; ID `75e9c05f9f19c31bf025d5f8c77da86dc40396f3fa8537227bad86dd925f1a7c`.
- C11, groq, P1, repetição 2: divergencia_decisao, divergencia_padrao; decisão `nao`, padrão `nenhum`; ID `647f0ee0c19bc94bf583270d0857ec43d902d8c2e14e33d01640797a0c16c1f5`.
- C11, groq, P1, repetição 3: decisao_inconclusiva; decisão `inconclusivo`, padrão `inconclusivo`; ID `f803cd7b67b95834604eaa49c1ff0cd831179fc63a03edd47a70bc2d5815c873`.
- C12, gemini, P1, repetição 1: divergencia_decisao, divergencia_padrao; decisão `nao`, padrão `nenhum`; ID `d0998ec7cf837b8cec157c25f3554afe2fb2c772b89a65e92d475a5922025d86`.
- C12, gemini, P1, repetição 3: divergencia_decisao, divergencia_padrao; decisão `nao`, padrão `nenhum`; ID `53df11a0fdb0409232f9c090efdb08ed41584c364a6388eaba9ad36e9c9d9acb`.
- C12, groq, P1, repetição 1: decisao_inconclusiva; decisão `inconclusivo`, padrão `inconclusivo`; ID `f9544d628c016cdcde4d00cbc88c6fae93035c02f7c9d7f9ede957ec5ee1e74e`.
- C12, groq, P1, repetição 2: divergencia_decisao, divergencia_padrao; decisão `nao`, padrão `nenhum`; ID `e50918b01b1c5662a704c56e8100aef60d5c0f027aa3b9557ae91591ffe1d242`.
- C12, groq, P1, repetição 3: divergencia_decisao, divergencia_padrao; decisão `nao`, padrão `nenhum`; ID `75885276df727a5a9a581bbf080c84a2628970a30dde2e1f220184ba6b92ed60`.
- C14, gemini, P1, repetição 1: divergencia_decisao, divergencia_padrao; decisão `nao`, padrão `nenhum`; ID `0c3ddfadaa84d1ed5d206110190b5113e149fa1f5a8fbfab51197bca3cb8681a`.
- C14, gemini, P1, repetição 2: divergencia_decisao, divergencia_padrao; decisão `nao`, padrão `nenhum`; ID `fdf636d408b7ab3db79500a477d1ee1fe9fbc4ca7880c856f8c388ab16f1e302`.
- C14, gemini, P1, repetição 3: divergencia_decisao, divergencia_padrao; decisão `nao`, padrão `nenhum`; ID `f1b226a6978d661dd33500d96fa5685697c7ba718bbb9fce461215f558a6e6aa`.
- C14, groq, P1, repetição 1: divergencia_decisao, divergencia_padrao; decisão `nao`, padrão `nenhum`; ID `49a6ed702661989d3b161127accb09616d583190df64d8b46cb8821dcd973c02`.
- C14, groq, P1, repetição 2: divergencia_decisao, divergencia_padrao; decisão `nao`, padrão `nenhum`; ID `098b95847eedb714a34ef1d7caa6cb34011d8678bd6537cd5fc8b104870cd993`.
- C14, groq, P1, repetição 3: divergencia_decisao, divergencia_padrao; decisão `nao`, padrão `nenhum`; ID `f504294f9fe667f9c68f88793f240ce7bcc2333c91ffc5a2a00dc4e6aec51082`.
- C14, groq, P2, repetição 1: divergencia_decisao, divergencia_padrao; decisão `nao`, padrão `nenhum`; ID `4df025d8e80445e00fb5ecfb737cad31caedb4d5b5b75d310ec7a19c31a5b7c7`.
- C15, gemini, P1, repetição 2: divergencia_decisao, divergencia_padrao; decisão `nao`, padrão `nenhum`; ID `42c70f572448acdcaf56a55460f57e4b9aa583746b681fd1ae571139f561fb38`.
- C15, groq, P1, repetição 3: decisao_inconclusiva; decisão `inconclusivo`, padrão `inconclusivo`; ID `47301f5c4b5d5cc4f3abc698752f934007f6e697360e2e1b0f9186e8d782facd`.
- C16, gemini, P1, repetição 1: alternativa_exige_julgamento; decisão `sim`, padrão `Proxy`; ID `d00ca1fcf820407f1539995f8fa36064fc054d7991e2efbf495573ac8c3b615d`.
- C16, gemini, P1, repetição 2: alternativa_exige_julgamento; decisão `sim`, padrão `Proxy`; ID `e22a782fcaa6091f1e80b58caa9fe21b5ce550b60bc737a03bf319825034a4eb`.
- C16, gemini, P1, repetição 3: alternativa_exige_julgamento; decisão `sim`, padrão `Proxy`; ID `372cc8df75b6235eb0f495f27a6bb3ef65c7c409f1dbaa314f737d904b6dcb33`.
- C17, groq, P1, repetição 1: divergencia_decisao, divergencia_padrao; decisão `nao`, padrão `nenhum`; ID `132f2f2e6d400a679ff42afe3950bf94714a99f0bc9f0426f72b6b8d593042f5`.
- C17, groq, P1, repetição 2: divergencia_decisao, divergencia_padrao; decisão `nao`, padrão `nenhum`; ID `a16a8b714a1f6e4a5ea8d5c084d485ddd625c8e484363de9f61360d29c8641ef`.
- C17, groq, P1, repetição 3: divergencia_decisao, divergencia_padrao; decisão `nao`, padrão `nenhum`; ID `93660b3b6562e29093247caebbf53de4361a5ca317f7f75582bea6a667294b5d`.
- C17, groq, P2, repetição 1: divergencia_decisao, divergencia_padrao; decisão `nao`, padrão `nenhum`; ID `59604397b751622a692cfad1819e6cee46b523ec90519a2ae076340ecb5c7b05`.
- C18, groq, P1, repetição 2: divergencia_decisao, divergencia_padrao; decisão `nao`, padrão `nenhum`; ID `d3922092ef8fa68d57319b3b82beb0b4b6dbfae2c3077d75216d2fd8929b74bc`.
- C18, groq, P1, repetição 3: divergencia_decisao, divergencia_padrao; decisão `nao`, padrão `nenhum`; ID `a11c4b95b863ef18037c6e80a54f6278d0e143ea6b66bb49f16dcd57cee140ee`.

## Critérios e denominadores

- Unidade: uma combinação de cenário/modelo/prompt/repetição. Não são 288 cenários independentes: há 24 casos sintéticos com medidas repetidas. Resultados são exploratórios; não se calculam testes inferenciais aqui.
- Fonte primária: JSON individuais em `respostas/reais/registros/`; as cópias consolidadas indicadas pela equipe são verificadas por ID e texto. A seleção exige o ID obtido de código, prompt, parâmetros, modelo e repetição congelados. Erros do Gemini 2.5 e simulações não entram nos denominadores.
- Extração: somente rótulos Oportunidade, Padrão recomendado, Local e Justificativa; intervalos em `classificacoes_288.json` preservam substrings exatas. O texto integral também é mantido, sem resumo. A normalização remove apenas formatação Markdown, caixa, espaços, acentos e pontuação terminal; permite o sufixo `(GoF)`. Não procura nomes na justificativa para decidir o padrão principal.
- Decisão sim/não explícita e consistente é comparada ao gabarito como rótulo. Inconclusivos, contradições ou formatos não interpretáveis ficam U, sem acerto presumido. TP/FN são positivos com sim/não; FP/TN são controles com sim/não. U+ e U− são categorias separadas, não são convertidas silenciosamente em negativas.
- Recall principal = TP / todos os positivos, incluindo U+ no denominador (48 por grupo). Recall entre decisões conclusivas = TP/(TP+FN) é exportado separadamente. FPR = FP / todos os controles (24 por grupo), com U− reportado separadamente. Precisão = TP/(TP+FP), cobertura = decisões binárias/N; denominador zero produz nulo.
- Concordância estrita de padrão = nome canônico esperado nos positivos / todos os positivos (48 por grupo). Exporta-se também a concordância de rótulo em todos os casos (72 por grupo), incluindo `nenhum` nos controles. Coincidência de nome não comprova aplicabilidade, localização nem qualidade da justificativa.
- Alternativas: apenas nomes previamente listados em `alternativas_aceitaveis` são reconhecidos. Proxy em C16 é uma alternativa condicional: requer revisão da interface e das responsabilidades descritas. Não entra automaticamente como acerto estrito nem recebe nota. Ressalvas como Template Method em C08 exigem adjudicação se ocorrerem; o gabarito não foi ampliado nesta análise.
- Comparação P1/P2 preserva cada repetição e informa transições de rótulos; inconclusivo continua uma categoria. Não se força delta numérico quando um lado é U. Estabilidade usa 3 respostas por cenário/modelo/prompt (96 trincas); registra igualdade 3/3, concordância nos 3 pares e maioria de pelo menos 2 votos; empate fica nulo. Estabilidade não é sinônimo de correção.
- Os formulários contêm somente repetição 1 (96 linhas); cada bloco de oito cenários tem 32 linhas. Avaliador, oportunidade, padrão, localização correta, nota e observações começam vazios. `decisao_auto` e `padrao_auto` são sugestões distintas dos campos humanos. Preencher `oportunidade` como sim/nao/inconclusivo, `padrao` como nome canônico/nenhum/inconclusivo, `local_correto` como sim/nao/nao_se_aplica e `justificativa_nota` como 0/1/2. Não atribuir zeros a avaliações pendentes.
- Localização e justificativa são extraídas, mas não julgadas automaticamente. A presença do gabarito e das sugestões pode induzir o avaliador; este formulário facilita revisão assistida e não constitui avaliação cega. Para julgamentos independentes, cada integrante deve preencher uma cópia e as divergências devem ser adjudicadas.
- A aprovação humana dos cenários em 04/12/2026 está no acompanhamento e no congelamento. O gabarito piloto permanece com rótulo histórico preliminar; esta análise usa a aprovação registrada, sem modificar o arquivo original.
- Houve múltiplos projetos Gemini, retomadas e erros de conexão. As tentativas e os lotes foram preservados; modelo solicitado/retornado e parâmetros de geração coincidem. A troca de projetos e os horários diferentes devem ser descritos na coleta e nas limitações do artigo.
- Integridade de arquivos é verificável pelos hashes registrados em `auditoria.json`; a auditoria de conteúdo não prova ausência de erros conceituais na resposta. Saídas deste script não devem ser apresentadas como avaliação humana concluída.

## Arquivos e reprodução

`auditoria.json`: hashes e verificações. `classificacoes_288.json/csv`: textos, extração e comparação preliminar. `avaliacao_humana.csv`: formulário completo; `avaliacao_humana_C01_C08.csv`, `avaliacao_humana_C09_C16.csv`, `avaliacao_humana_C17_C24.csv`: divisão por equipe. `metricas_preliminares.json` e `metricas_modelo_prompt.csv`: matriz e métricas. `comparacao_pareada_P1_P2.csv`: 144 pares. `estabilidade_repeticoes.csv`: 96 trincas. `casos_revisao.csv`: divergências/ambiguidades. `historicos_excluidos.csv`: registros fora da matriz.

A partir da raiz do repositório:

```bash
python3 preparar_avaliacao.py
python3 -m unittest discover -s tests -v
```

O script usa apenas a biblioteca padrão e não lê chaves nem acessa a rede. Ele recusa sobrescrever formulários que contenham avaliações humanas; nesse caso use `--saida analise/avaliacao_nova_rodada`. Os nomes e metadados das respostas originais não são alterados.
