Um estudo experimental do uso de LLMs para identificar oportunidades de aplicação de padrões de projeto O artigo apresenta boa maturidade científica, metodologia bem estruturada e coerência entre as questões de pesquisa e os resultados. Destacam-se positivamente a construção dos cenários experimentais, a utilização de controles negativos, a definição prévia dos gabaritos e o cuidado na interpretação dos resultados. Entretanto, é necessário explorar melhor o conjunto completo das 288 respostas coletadas e fortalecer a fundamentação teórica.

## Título e Resumo 
- [ ] Considerar um título que explicite os padrões GoF e a linguagem Java. Sugestão: **Um Estudo Experimental sobre a Capacidade de LLMs na Identificação de Oportunidades de Aplicação de Padrões GoF em Java.** 
- [ ] Sintetizar o resumo, evitando apresentar uma quantidade excessiva de métricas. 
- [ ] Explicitar que os resultados de localização e justificativa correspondem apenas à primeira repetição. 
- [ ] Incluir Reúso de Software e Padrões GoF nas palavras-chave. Introdução 
- [ ] Fortalecer a relação entre padrões de projeto e reúso de conhecimento de software. 
- [ ] Apresentar as questões de pesquisa em tópicos, facilitando sua identificação. 
- [ ] Evidenciar mais explicitamente a lacuna de pesquisa. 
- [ ] Destacar o conjunto de 24 cenários experimentais e seus respectivos gabaritos como contribuições da pesquisa. 

## Fundamentação Teórica 
- [ ] Ampliar a fundamentação teórica, que atualmente apresenta apenas uma subseção. 
- [ ] Incluir referências clássicas sobre reúso de software, como Krueger (1992) e Frakes e Kang (2005). 
- [ ] Apresentar brevemente os quatro padrões GoF investigados: Strategy, Factory Method, Observer e Decorator. 
- [ ] Explicar o papel das LLMs na análise e compreensão de código-fonte. 
- [ ] Fundamentar o conceito de overengineering e sua relação com a aplicação desnecessária de padrões. 
- [ ] Sugestão de organização: - 2.1 — Reúso de Software - 2.2 — Padrões de Projeto GoF - 2.3 — Refatoração Orientada a Padrões - 2.4 — LLMs na Análise de Código-Fonte Trabalhos Relacionados 
- [ ] Manter a organização temática e a tabela comparativa, que estão adequadas. 
- [ ] Incluir o trabalho de Christopoulou et al. [8] na tabela comparativa. 
- [ ] Acrescentar uma linha ou coluna que evidencie quais trabalhos consideram cenários nos quais a aplicação de padrões não é necessária. - [ ] Destacar a utilização de controles negativos como um diferencial da pesquisa. 
- [ ] Explicitar as diferenças entre identificar uma oportunidade, recomendar um padrão e implementar uma refatoração.  

##  Metodologia
- [ ] Apresentar uma figura com o fluxo metodológico do experimento. - [ ] Justificar a escolha dos quatro padrões GoF investigados. 
- [ ] Justificar a escolha dos dois modelos de linguagem. 
- [ ] Explicar o processo de construção dos 24 cenários sintéticos. - [ ] Informar se os cenários foram elaborados manualmente ou com auxílio de IA generativa. 
- [ ] Apresentar uma tabela com os cenários, problemas estruturais e padrões esperados. 
- [ ] Apresentar pelo menos um exemplo de cenário positivo e um de controle negativo. 
- [ ] Apresentar os prompts P1 e P2 ou indicar sua localização nos artefatos. 
- [ ] Detalhar os critérios utilizados para atribuir as notas 0, 1 e 2 às justificativas. 
- [ ] Explicar os critérios utilizados para avaliar a localização indicada pelos modelos. 
- [ ] Informar como as 288 respostas foram classificadas quanto à decisão e ao padrão recomendado, esclarecendo quais etapas foram automatizadas ou manuais. 
- [ ] Justificar a escolha de avaliar qualitativamente apenas a primeira repetição. 
- [ ] Explicar os critérios utilizados para selecionar as 22 respostas submetidas à inspeção adicional. 
- [ ] Considerar uma segunda avaliação independente de uma amostra das respostas, calculando a concordância entre os avaliadores. 

## Resultados e Discussão 
- [ ] Apresentar os resultados de identificação e recomendação de padrões considerando as 288 respostas, e não somente as 96 da primeira repetição. - [ ] Apresentar os indicadores de precisão, recall e F1-score por modelo e estratégia de prompt, explicitando o tratamento das abstenções. 
- [ ] Apresentar matrizes de confusão para os modelos avaliados. 
- [ ] Apresentar os resultados individualmente por padrão GoF, identificando quais padrões foram mais facilmente reconhecidos. 
- [ ] Analisar a consistência das recomendações entre as três repetições de cada cenário. 
- [ ] Verificar se a ausência de falsos positivos também ocorreu nas demais repetições. 
- [ ] Apresentar gráficos comparativos entre os modelos e as estratégias de prompt. 
- [ ] Apresentar exemplos concretos de recomendações corretas, incorretas e inconclusivas. 
- [ ] Aprofundar a discussão sobre as alternativas de padrões consideradas tecnicamente aceitáveis. 
- [ ] Diferenciar a identificação correta de uma oportunidade da recomendação correta do padrão GoF. 
- [ ] Revisar o tratamento do gabarito em relação a P1 e P2, considerando que as informações adicionais podem modificar a própria necessidade de aplicação de um padrão. 
- [ ] Discutir se os cenários negativos possuem complexidade suficiente para avaliar a capacidade dos modelos de evitar abstrações desnecessárias. 
- [ ] Aprofundar a discussão dos resultados em relação aos trabalhos relacionados. 
- [ ] Apresentar uma síntese objetiva da resposta ao final de cada RQ. Ameaças à Validade 
- [ ] Organizar a seção nas quatro categorias: validade de construção, interna, externa e de conclusão. 
- [ ] Discutir a possibilidade de os cenários sintéticos apresentarem características excessivamente explícitas dos padrões esperados. 
- [ ] Considerar possíveis vieses decorrentes da elaboração dos cenários e da avaliação das respostas pelos próprios pesquisadores. 
- [ ] Manter a discussão sobre a ausência de avaliação independente e de concordância entre avaliadores. 
- [ ] Discutir a influência das diferenças de capacidade e configuração entre os modelos. 
- [ ] Considerar que o contexto adicional de P2 pode fornecer indícios que favoreçam a identificação do padrão esperado. 
- [ ] Manter a ressalva de que as repetições não constituem cenários independentes. 
- [ ] Reforçar que a pesquisa não avalia a implementação dos padrões nem seus efeitos sobre a qualidade do software. 

## Conclusão 
- [ ] Atualizar os resultados quantitativos após a consolidação das 288 respostas. 
- [ ] Sintetizar as respostas de todas as questões de pesquisa. 
- [ ] Evidenciar quais padrões foram mais facilmente identificados e quais apresentaram maiores dificuldades. 
- [ ] Destacar a contribuição dos cenários experimentais e dos gabaritos produzidos. 
- [ ] Evidenciar a relação dos resultados com o reúso de conhecimento de projeto. 
- [ ] Manter o cuidado para não estabelecer uma superioridade geral entre os modelos avaliados. Disponibilidade dos Artefatos - [ ] Disponibilizar publicamente o pacote de replicação e inserir o link do repositório no artigo. 
- [ ] Disponibilizar os 24 cenários Java e seus respectivos gabaritos. 
- [ ] Disponibilizar os prompts P1 e P2. 
- [ ] Disponibilizar as 288 respostas coletadas. 
- [ ] Disponibilizar as planilhas e os critérios utilizados na avaliação humana. 
- [ ] Disponibilizar os scripts de coleta, classificação e análise dos resultados. 
- [ ] Disponibilizar os registros das configurações experimentais, sem incluir credenciais de acesso às APIs. 
- [ ] Elaborar um README com instruções para reprodução do estudo. Escrita e Formatação 
- [ ] Padronizar a utilização dos termos LLMs, padrões GoF, reúso e refatoração. 
- [ ] Padronizar a apresentação dos nomes dos modelos. 
- [ ] Remover a seção de agradecimentos caso não existam agradecimentos a registrar. 
- [ ] Revisar a necessidade da seção de declaração de conflitos de interesse, conforme o template adotado. 
- [ ] Conferir as referências bibliográficas e suas respectivas citações. 
- [ ] Realizar uma revisão geral da escrita científica.