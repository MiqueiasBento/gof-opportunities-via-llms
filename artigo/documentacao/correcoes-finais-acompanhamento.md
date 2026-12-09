# Acompanhamento das correções finais

Conferência em 09/12/2026 sobre a versão revisada em `repositorio/artigo/`, commits locais `7a0026a` (análise completa) e `24d766e` (artigo e entrega).

**Situação:** 72 itens concluídos, dois parcialmente concluídos por dependerem do mesmo envio ao GitHub e um encerrado por decisão da equipe, sem execução. Não há pendência de avaliação experimental ou de correção de escrita identificada nesta lista.

**Legenda:** `[x]` = aplicado e conferido; `[ ]` = falta publicação remota; **NÃO SERÁ REALIZADO** = decisão explícita, fora do escopo. A segunda avaliação independente não foi marcada como executada.

**Publicação:** o repositório público foi consultado e ainda aponta para `9c5b3dc`. O artigo, o ZIP Overleaf e a análise completa estão nos commits locais acima. Enviar os commits é a única ação que falta para concluir os dois itens de disponibilização; nenhum push foi feito durante esta conferência.

**Origem:** a lista recebida está preservada em [correcoes-finais-originais.md](../../artigo/documentacao/correcoes-finais-originais.md). Este arquivo organiza itens que estavam na mesma linha e acrescenta o status sem reescrever os requisitos do professor.

## Parecer recebido

Um estudo experimental do uso de LLMs para identificar oportunidades de aplicação de padrões de projeto O artigo apresenta boa maturidade científica, metodologia bem estruturada e coerência entre as questões de pesquisa e os resultados. Destacam-se positivamente a construção dos cenários experimentais, a utilização de controles negativos, a definição prévia dos gabaritos e o cuidado na interpretação dos resultados. Entretanto, é necessário explorar melhor o conjunto completo das 288 respostas coletadas e fortalecer a fundamentação teórica.

## Título e Resumo

Conferido em: [artigo.tex](../../artigo/artigo.tex).

- [x] Considerar um título que explicite os padrões GoF e a linguagem Java. Sugestão: **Um Estudo Experimental sobre a Capacidade de LLMs na Identificação de Oportunidades de Aplicação de Padrões GoF em Java.**
- [x] Sintetizar o resumo, evitando apresentar uma quantidade excessiva de métricas.
- [x] Explicitar que os resultados de localização e justificativa correspondem apenas à primeira repetição.
- [x] Incluir Reúso de Software e Padrões GoF nas palavras-chave.

## Introdução

Conferido em: [Introdução](../../artigo/sections/1.introduction.tex).

- [x] Fortalecer a relação entre padrões de projeto e reúso de conhecimento de software.
- [x] Apresentar as questões de pesquisa em tópicos, facilitando sua identificação.
- [x] Evidenciar mais explicitamente a lacuna de pesquisa.
- [x] Destacar o conjunto de 24 cenários experimentais e seus respectivos gabaritos como contribuições da pesquisa.

## Fundamentação Teórica

Conferido em: [Fundamentação](../../artigo/sections/2.background.tex), [Bibliografia](../../artigo/bibtex.bib).

- [x] Ampliar a fundamentação teórica, que atualmente apresenta apenas uma subseção.
- [x] Incluir referências clássicas sobre reúso de software, como Krueger (1992) e Frakes e Kang (2005).
- [x] Apresentar brevemente os quatro padrões GoF investigados: Strategy, Factory Method, Observer e Decorator.
- [x] Explicar o papel das LLMs na análise e compreensão de código-fonte.
- [x] Fundamentar o conceito de overengineering e sua relação com a aplicação desnecessária de padrões.
- [x] Sugestão de organização: - 2.1 — Reúso de Software - 2.2 — Padrões de Projeto GoF - 2.3 — Refatoração Orientada a Padrões - 2.4 — LLMs na Análise de Código-Fonte

## Trabalhos Relacionados

Conferido em: [Relacionados e tabela comparativa](../../artigo/sections/3.related_work.tex).

- [x] Manter a organização temática e a tabela comparativa, que estão adequadas.
- [x] Incluir o trabalho de Christopoulou et al. [8] na tabela comparativa.
- [x] Acrescentar uma linha ou coluna que evidencie quais trabalhos consideram cenários nos quais a aplicação de padrões não é necessária.
- [x] Destacar a utilização de controles negativos como um diferencial da pesquisa.
- [x] Explicitar as diferenças entre identificar uma oportunidade, recomendar um padrão e implementar uma refatoração.

## Metodologia

Conferido em: [Método, figura, distribuição e critérios](../../artigo/sections/4.research_method.tex).

- [x] Apresentar uma figura com o fluxo metodológico do experimento.
- [x] Justificar a escolha dos quatro padrões GoF investigados.
- [x] Justificar a escolha dos dois modelos de linguagem.
- [x] Explicar o processo de construção dos 24 cenários sintéticos.
- [x] Informar se os cenários foram elaborados manualmente ou com auxílio de IA generativa.
- [x] Apresentar uma tabela com os cenários, problemas estruturais e padrões esperados.
- [x] Apresentar pelo menos um exemplo de cenário positivo e um de controle negativo.
- [x] Apresentar os prompts P1 e P2 ou indicar sua localização nos artefatos.
- [x] Detalhar os critérios utilizados para atribuir as notas 0, 1 e 2 às justificativas.
- [x] Explicar os critérios utilizados para avaliar a localização indicada pelos modelos.
- [x] Informar como as 288 respostas foram classificadas quanto à decisão e ao padrão recomendado, esclarecendo quais etapas foram automatizadas ou manuais.
- [x] Justificar a escolha de avaliar qualitativamente apenas a primeira repetição.
- [x] Explicar os critérios utilizados para selecionar as 22 respostas submetidas à inspeção adicional.
- **NÃO SERÁ REALIZADO — decisão da equipe:** ~~Considerar uma segunda avaliação independente de uma amostra das respostas, calculando a concordância entre os avaliadores.~~ A revisão dupla independente e o cálculo de concordância foram retirados do escopo; sua ausência está descrita no método e nas ameaças à validade. Este item não é pendência e não representa uma avaliação executada.

## Resultados e Discussão

Conferido em: [Resultados por RQ e discussão](../../artigo/sections/6.results_discurssion.tex), [Análise das 288 respostas](../../analise/completa_288_2026-12-08/RELATORIO_288_RQs.md).

- [x] Apresentar os resultados de identificação e recomendação de padrões considerando as 288 respostas, e não somente as 96 da primeira repetição.
- [x] Apresentar os indicadores de precisão, recall e F1-score por modelo e estratégia de prompt, explicitando o tratamento das abstenções.
- [x] Apresentar matrizes de confusão para os modelos avaliados.
- [x] Apresentar os resultados individualmente por padrão GoF, identificando quais padrões foram mais facilmente reconhecidos.
- [x] Analisar a consistência das recomendações entre as três repetições de cada cenário.
- [x] Verificar se a ausência de falsos positivos também ocorreu nas demais repetições.
- [x] Apresentar gráficos comparativos entre os modelos e as estratégias de prompt.
- [x] Apresentar exemplos concretos de recomendações corretas, incorretas e inconclusivas.
- [x] Aprofundar a discussão sobre as alternativas de padrões consideradas tecnicamente aceitáveis.
- [x] Diferenciar a identificação correta de uma oportunidade da recomendação correta do padrão GoF.
- [x] Revisar o tratamento do gabarito em relação a P1 e P2, considerando que as informações adicionais podem modificar a própria necessidade de aplicação de um padrão.
- [x] Discutir se os cenários negativos possuem complexidade suficiente para avaliar a capacidade dos modelos de evitar abstrações desnecessárias.
- [x] Aprofundar a discussão dos resultados em relação aos trabalhos relacionados.
- [x] Apresentar uma síntese objetiva da resposta ao final de cada RQ.

## Ameaças à Validade

Conferido em: [Quatro categorias de validade](../../artigo/sections/7.threats_to_validity.tex).

- [x] Organizar a seção nas quatro categorias: validade de construção, interna, externa e de conclusão.
- [x] Discutir a possibilidade de os cenários sintéticos apresentarem características excessivamente explícitas dos padrões esperados.
- [x] Considerar possíveis vieses decorrentes da elaboração dos cenários e da avaliação das respostas pelos próprios pesquisadores.
- [x] Manter a discussão sobre a ausência de avaliação independente e de concordância entre avaliadores. **Concluído no texto; a avaliação dupla em si não será realizada.**
- [x] Discutir a influência das diferenças de capacidade e configuração entre os modelos.
- [x] Considerar que o contexto adicional de P2 pode fornecer indícios que favoreçam a identificação do padrão esperado.
- [x] Manter a ressalva de que as repetições não constituem cenários independentes.
- [x] Reforçar que a pesquisa não avalia a implementação dos padrões nem seus efeitos sobre a qualidade do software.

## Conclusão

Conferido em: [Conclusão](../../artigo/sections/8.conclusion.tex).

- [x] Atualizar os resultados quantitativos após a consolidação das 288 respostas.
- [x] Sintetizar as respostas de todas as questões de pesquisa.
- [x] Evidenciar quais padrões foram mais facilmente identificados e quais apresentaram maiores dificuldades.
- [x] Destacar a contribuição dos cenários experimentais e dos gabaritos produzidos.
- [x] Evidenciar a relação dos resultados com o reúso de conhecimento de projeto.
- [x] Manter o cuidado para não estabelecer uma superioridade geral entre os modelos avaliados.

## Disponibilidade dos Artefatos

Conferido em: [Disponibilidade no artigo](../../artigo/sections/9.artifact.tex), [README de reprodução](../../README.md).

- [ ] Disponibilizar publicamente o pacote de replicação e inserir o link do repositório no artigo. **Parcial:** o link público já foi inserido e o pacote está preparado e versionado localmente; falta enviar os commits ao GitHub.
- [x] Disponibilizar os 24 cenários Java e seus respectivos gabaritos.
- [x] Disponibilizar os prompts P1 e P2.
- [x] Disponibilizar as 288 respostas coletadas.
- [x] Disponibilizar as planilhas e os critérios utilizados na avaliação humana.
- [ ] Disponibilizar os scripts de coleta, classificação e análise dos resultados. **Parcial:** coleta e preparação já estão públicas; o novo script da análise completa está versionado localmente e aguarda o mesmo envio dos commits.
- [x] Disponibilizar os registros das configurações experimentais, sem incluir credenciais de acesso às APIs.
- [x] Elaborar um README com instruções para reprodução do estudo.

## Escrita e Formatação

Conferido em: [Verificação final](../../artigo/documentacao/VALIDACAO_FINAL.md), [Referências verificadas](../../artigo/documentacao/REFERENCIAS_VERIFICADAS.md).

- [x] Padronizar a utilização dos termos LLMs, padrões GoF, reúso e refatoração.
- [x] Padronizar a apresentação dos nomes dos modelos.
- [x] Remover a seção de agradecimentos caso não existam agradecimentos a registrar.
- [x] Revisar a necessidade da seção de declaração de conflitos de interesse, conforme o template adotado.
- [x] Conferir as referências bibliográficas e suas respectivas citações.
- [x] Realizar uma revisão geral da escrita científica.
