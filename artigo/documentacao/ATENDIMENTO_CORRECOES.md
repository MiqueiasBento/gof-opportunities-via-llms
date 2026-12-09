# Atendimento às correções finais

Base editorial: `artigo_revisado_referencias_overleaf`. A lista recebida foi preservada em `correcoes-finais-originais.md`. A cópia de segurança anterior às alterações está fora do repositório: `backup_artigo_referencias_2026-12-09.zip`. A pasta original fornecida pela equipe não foi modificada. O projeto revisado está em `artigo/`.

| Solicitação | Implementação | Arquivos |
| --- | --- | --- |
| Título com GoF e Java; resumo sintético; palavras-chave | Título/shorttitle revisados; resumo distingue 288 e 96; inclui reúso e GoF. | artigo.tex |
| Reúso, lacuna, RQs e contribuições | Relação com conhecimento de projeto; RQs em tópicos; cenários/gabaritos como contribuição. | sections/1.introduction.tex |
| Quatro subseções da fundamentação | Reúso; padrões; refatoração e abstrações desnecessárias; LLMs na análise de código. | sections/2.background.tex |
| Krueger e Frakes/Kang verificáveis | DOI e metadados confirmados no Crossref; bibliografia ACM processada por BibTeX. | bibtex.bib; documentacao/referencias_crossref.json |
| Organização temática de relacionados | Organização preservada; estudos resumidos com cautela; Christopoulou incluído; tabela separa identificação, seleção, transformação e controles. | sections/3.related_work.tex |
| Construção dos 24 casos e escolha de padrões/modelos | Auxílio do Codex e revisão da equipe informados; quatro mecanismos de design justificam a seleção; acesso operacional justifica modelos, sem presumir equivalência de capacidade. | sections/4.research_method.tex |
| Fluxo, distribuição e exemplos | Figura metodológica em LaTeX; tabela de todos os IDs por família; exemplos positivo C01 e controle C03. | sections/4.research_method.tex |
| Prompts, coleta, parâmetros e três repetições | Identificadores efetivos, 288 chamadas, parâmetros, ausência de histórico e caminhos dos prompts. | sections/4.research_method.tex |
| Classificação de 288 e seleção de 22 | Extração auditada; critérios de sinalização; 96 leituras detalhadas e 22 complementares; demais 170 extraídos. | sections/4.research_method.tex |
| Rubrica, localização e primeira repetição | Critérios 0/1/2, local pertinente, N/A, seleção prévia e balanceada da repetição 1; não extrapola às outras 192. | sections/4.research_method.tex |
| Matriz, precisão/recall/F1 e abstenções | Tabela e gráfico das três repetições; fórmulas e denominadores explícitos; U+ separado, penalizado no recall/F1. | sections/4.research_method.tex; sections/6.results_discurssion.tex |
| Padrões/famílias e alternativas | 161 detecções, 157 estritas, 160 adequadas; três Proxy aceitas; resultados por família; 53/53 aplicáveis e 43 N/A; 81/13/2 notas. | sections/6.results_discurssion.tex |
| Exemplos e erros reais | Prefixos únicos de IDs rastreáveis, paráfrases sem falas inventadas; 25 FN, seis U+ e zero FP; Observer sob P1. | sections/6.results_discurssion.tex |
| Comparação pareada e consistência | 144 pares; 27 mudanças favoráveis sem perdas; estabilidade em 96 trincas; diferencia consistência de correção. | sections/6.results_discurssion.tex |
| Discussão com literatura e síntese por RQ | Cada RQ termina com síntese; contexto como informação nova; controles possivelmente simples; diagnóstico distinto de implementação. | sections/6.results_discurssion.tex |
| Ameaças em quatro categorias | Construção, interna, externa e conclusão; viés de IA, avaliadores, configuração, medidas repetidas e ausência de refatorações executadas. | sections/7.threats_to_validity.tex |
| Snapshot não localizado | Oito respostas GPT-OSS e limitação de reprodução da infraestrutura descritos proporcionalmente; dados preservados. | sections/7.threats_to_validity.tex |
| Conclusão por RQ e artefatos | Respostas explícitas às RQs, contribuições e limites; endereço público confirmado e caminhos de reprodução. | sections/8.conclusion.tex; sections/9.artifact.tex |
| Agradecimentos e conflitos | Removidos os agradecimentos vazios e a declaração avulsa, sem inventar declaração dos autores; mantido o template ACM para uso acadêmico, modo nonacm. | artigo.tex |
| README e pacote Overleaf | Reprodução local sem APIs, instruções de compilação, PDF e ZIP de fontes. | README.md da raiz; artigo/README.md; entrega/ |

## Itens que não foram simulados

A segunda avaliação humana independente sugerida pelo professor não foi realizada. A equipe já informou que adotou revisão assistida por restrição de prazo; isso está explicitamente registrado como limitação. Não se calculou concordância entre humanos a partir de sugestões de IA e não se criaram notas para repetições 2/3.

O snapshot de um coletor continua não localizado, sem alterar os oito registros correspondentes. Essa ressalva não foi apagada para aparentar reprodutibilidade integral. A decisão sobre manter a limitação ou recuperar o código cabe à equipe.

## Fechamento

As alterações são versionadas localmente conforme a autorização mais recente do usuário, que prevalece sobre a vedação de commit do texto anexado. Não houve autorização explícita para push e nenhum envio remoto foi executado. Antes de divulgar o artigo como acompanhado destes novos artefatos públicos, enviar os commits ao repositório remoto e conferir os arquivos publicados. A aprovação científica final e eventuais exigências de limite de páginas permanecem com a equipe; nenhum limite de páginas foi fornecido nesta solicitação.
