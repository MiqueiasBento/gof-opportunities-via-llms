**25/11/2026: temos uma primeira versão estruturada do artigo e resultados reais de um estudo piloto**. O mais importante é explicar o que foi realizado, o que os resultados mostram e o que ainda falta para concluir a pesquisa.

Revisei a versão atual do artigo, com cinco páginas no modelo ACM.

## **1. O que já temos concluído**

| Atividade                                  | Situação                         |
| ------------------------------------------ | -------------------------------- |
| Título, resumo provisório e palavras-chave | Concluído                        |
| Introdução e questões de pesquisa          | Concluído                        |
| Fundamentação e trabalhos relacionados     | Concluído                        |
| Metodologia experimental                   | Definida                         |
| Quatro cenários Java para o piloto         | Executados                       |
| Gabarito dos cenários                      | Validado por dois integrantes    |
| Integração com as APIs                     | Funcionando                      |
| Resultados preliminares                    | Analisados e inseridos no artigo |
| Experimento completo de 24 cenários        | Pendente                         |

## **2. Como foi realizado o experimento**

Criamos quatro cenários Java: dois com oportunidades de aplicação de padrões de projeto e dois controles, nos quais não havia justificativa para introduzir um novo padrão.

Utilizamos dois modelos:

- **Gemini 3 Flash Preview**, pela API do Google.
- **GPT-OSS 20B**, pela API da GroqCloud.

Cada cenário foi analisado pelos dois modelos, utilizando duas estratégias: P1, com uma solicitação livre de análise, e P2, acrescentando informações sobre o contexto de uso e manutenção.

O processo foi automatizado com Python, que enviou as solicitações e armazenou as respostas em arquivos CSV e JSON.

## **3. Principais resultados**

Respostas válidas

# **16**

Concordância

# **15/16**

Falsos positivos

# **0**

| Modelo                 | P1  | P2  |
| ---------------------- | --- | --- |
| Gemini 3 Flash Preview | 4/4 | 4/4 |
| GPT-OSS 20B            | 3/4 | 4/4 |

**O resultado mais interessante ocorreu no cenário C01 (Strategy).** O GPT-OSS inicialmente considerou desnecessária a aplicação do padrão. Entretanto, quando recebeu informações sobre a necessidade de acrescentar campanhas e testar suas regras separadamente, passou a recomendar Strategy.

Isso sugere que o contexto pode influenciar a recomendação dos modelos. Entretanto, ainda não podemos afirmar que um prompt ou modelo é superior, porque avaliamos somente quatro cenários.

## **4. Dificuldades encontradas**

Enfrentamos principalmente a indisponibilidade do Gemini 2.5 Flash na API, que retornou erros HTTP 404. Para continuar o experimento, substituímos esse modelo pelo Gemini 3 Flash Preview.

Também tivemos limitações de tempo e disponibilidade da equipe, razão pela qual priorizamos um piloto reduzido.

Outro ponto é que, embora o gabarito tenha sido revisado pelos integrantes, **a avaliação formal da qualidade das justificativas e da localização das recomendações ainda não foi pontuada**.

## **5. Próximos passos**

O planejamento completo prevê 24 cenários Java, incluindo Strategy, Factory Method, Observer e Decorator, além dos controles.

Precisaremos completar os cenários restantes, realizar três execuções por combinação, formalizar as avaliações das justificativas e analisar os resultados consolidados.

## **6. Pontos a esclarecer:**

Eu levaria apenas duas perguntas:

**1. O piloto é suficiente para o Marco 5?**

> Conseguimos executar um piloto com quatro cenários, dois modelos e duas estratégias de prompt, obtendo 16 respostas válidas. Para esta primeira versão do artigo, esse volume é suficiente como resultado preliminar, considerando que o experimento completo continua planejado?

**2. Podemos manter a avaliação qualitativa detalhada para a próxima etapa?**

> Já validamos os cenários e os gabaritos com dois integrantes, mas ainda não atribuímos notas formais às justificativas e à localização das recomendações. Podemos concluir essa avaliação durante a ampliação do experimento?

## **7. Roteiro de apresentação**

> Professor, para este marco, avançamos da definição do protocolo para a primeira execução experimental.
>
> Nossa pesquisa busca avaliar se modelos de linguagem conseguem identificar quando é adequado aplicar um padrão de projeto em código Java, sem necessariamente realizar a refatoração.
>
> Inicialmente, construímos quatro cenários Java, sendo dois com oportunidades de aplicação dos padrões Strategy e Factory Method e dois casos de controle, nos quais não seria necessário introduzir um novo padrão. Os cenários e os gabaritos foram revisados por integrantes da equipe.
>
> Automatizamos a coleta com Python, utilizando Gemini 3 Flash Preview e GPT-OSS 20B. Cada modelo recebeu os cenários com dois tipos de prompt: um livre e outro com informações contextuais.
>
> Obtivemos 16 respostas válidas. Dessas, 15 coincidiram com o gabarito, e nenhum dos modelos recomendou padrões desnecessários nos controles.
>
> Um resultado interessante ocorreu no cenário Strategy: o GPT-OSS não recomendou o padrão inicialmente, mas mudou sua decisão quando recebeu informações sobre a evolução das regras de negócio.
>
> Tivemos dificuldades com a disponibilidade da API do Gemini originalmente selecionado e também com o tempo disponível para a execução. Por isso, priorizamos um piloto que permitisse validar o processo de coleta e obter resultados iniciais.
>
> Como próximos passos, pretendemos ampliar o experimento para os 24 cenários previstos, realizar as repetições e aprofundar a avaliação das justificativas.

**Recomendação:** Marco 5 como uma pesquisa em andamento, com metodologia definida, piloto executado e resultados preliminares documentados. Isso corresponde ao estágio real do trabalho e permite discutir os próximos passos com o professor sem atribuir aos resultados uma força que ainda não possuem.