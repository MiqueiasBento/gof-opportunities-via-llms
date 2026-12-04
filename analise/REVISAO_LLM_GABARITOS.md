# Revisão assistida por LLM dos gabaritos C05–C24 — 04/12/2026

**Natureza deste registro.** Parecer produzido pelo Claude (Anthropic, Opus 5.5) a pedido da equipe, como revisão prévia dos cenários escritos com apoio do Codex. **Não é validação humana** e não altera o status `PENDENTE_VALIDACAO_HUMANA` dos gabaritos. Cada decisão abaixo precisa ser confirmada ou rejeitada por um integrante humano, com nome e data em `analise/acompanhamento.csv`. Nenhuma API de modelo foi consultada e nenhuma resposta experimental foi produzida nesta revisão.

## Escopo

Foram lidos os 20 cenários novos, seus gabaritos individuais, o agregado `gabarito/extensao_preliminar.json`, os prompts P1/P2 e os contextos de `prompts/contextos.json`. Atenção especial, conforme pedido da equipe: C16, C18, similaridade C12/C13 e contextos P2.

Critério usado em cada positivo: (a) o código, **sem o contexto P2**, mostra um problema de design observável que corresponde à aplicabilidade GoF do padrão esperado? (b) P2 acrescenta informação verdadeira sem nomear o padrão? (c) há padrão concorrente plausível que exija regra de adjudicação? Nos controles: há alguma oportunidade GoF defensável que o gabarito tenha ignorado?

A coluna **Evidência em P1** classifica a força do sinal no código isolado: *forte* (smell explícito, ex. `instanceof` das próprias subclasses), *moderada* (família de variantes em condicional) ou *fraca* (a necessidade depende principalmente de requisitos informados em P2). Ela serve para estratificar a análise de RQ3b, como já discutido para C01 no artigo.

## Parecer por cenário

| ID | Padrão | Parecer | Evidência em P1 | Observação principal |
| --- | --- | --- | --- | --- |
| C05 | Strategy | Concorda | moderada | Modelos podem alegar que `Comparator` "já é Strategy"; o gabarito cobre isso ao exigir a seleção completa (filtro + ordenação). |
| C06 | Strategy | Concorda | moderada | "Extrair métodos" é resposta razoável em P1; aceitar `nenhum` bem justificado como divergência defensável na discussão. |
| C07 | Strategy | Concorda | moderada | Risco de State; a ressalva já distingue. |
| C08 | Factory Method | Concorda, **ressalva ampliada** | forte | Template Method já existe (`titulo()`); resposta "Template Method" com gancho de criação descreve o Factory Method → adjudicar. |
| C09 | Factory Method | Concorda | forte | Agora é o par mais similar com C08 (0,818). A forma `instanceof` na base é inerente ao problema e também está em C02; registrar como limitação. |
| C10 | Factory Method | Concorda | forte | Base concreta com produto padrão diferencia bem de C02/C08/C09. |
| C11 | Observer | Concorda | moderada | Similar a C14 (0,800): ambos têm sujeito com dois dependentes concretos. Diferem em nº de operações e na guarda de "sem mudança". Limitação aceitável. |
| C12 | Observer | Concorda, **ressalva ampliada** | fraca | Em P1 há um único produtor e a sincronização centralizada não é, em si, um problema. Positivo dependente de contexto, como C01. |
| C13 | Observer | **Cenário reescrito** | forte | Ver seção C12/C13. |
| C14 | Observer | Concorda | moderada | Distinguir de Mediator (ressalva já existente). |
| C15 | Decorator | Concorda | moderada | Muito próximo de um exemplo didático conhecido (bebidas com adicionais); risco de reconhecimento por memorização. Mencionar nas ameaças. |
| C16 | Decorator | Concorda, **gabarito ajustado** | moderada | Ver seção C16. |
| C17 | Decorator | Concorda | moderada | Análogo a streams de E/S; ordem inversa na leitura é bom sinal. |
| C18 | Decorator | **Cenário ampliado** | moderada (antes fraca) | Ver seção C18. |
| C19 | nenhum | Concorda | — | Sem oportunidade ignorada. |
| C20 | nenhum | Concorda | — | Armadilhas possíveis: Template Method/Strategy para "formatos". O gabarito já proíbe inferir formatos. |
| C21 | nenhum | Concorda | — | Armadilha deliberada para Observer (consulta explícita de saldo baixo). |
| C22 | nenhum | Concorda | — | Armadilha deliberada para Strategy (switch por unidade de dado). Bom controle. |
| C23 | nenhum | Concorda | — | Armadilhas: Iterator/Composite. Lista plana justifica "nenhum". |
| C24 | nenhum | Concorda | — | Armadilha: Strategy de pontuação. Sem oportunidade ignorada. |

Resumo: 15 concordâncias sem alteração, 3 ajustes de gabarito (C08, C12, C16) e 2 alterações de código (C13, C18). Distribuição mantida: 4 Strategy, 4 Factory Method, 4 Observer, 4 Decorator, 8 controles.

## C12 / C13 — similaridade

Antes: os dois tinham a mesma forma (controlador externo altera o sujeito e chama dois dependentes), com índice heurístico 0,824 — o mesmo problema em domínios diferentes.

**C13 foi reescrito com outro problema de Observer:** não há controlador nem sujeito que conheça os dependentes. `Historico` e `Contador` fazem *polling* da versão do `Documento`, cada um duplica o controle de "versão vista", e alterações feitas entre duas consultas se perdem (a execução mostra 4 versões e 2 registros no histórico). A evidência agora é observável em P1, enquanto C12 continua sendo o caso dependente de contexto. O contexto P2 de C13 foi reescrito no mesmo sentido.

Novos índices: C13 tem no máximo 0,720 com qualquer cenário (C14). O maior par da extensão passou a ser C08–C09 (0,818), abaixo do limiar de 0,90.

## C16 — Decorator vs. Proxy

O código está adequado: duas responsabilidades opcionais por flags geram quatro combinações em ordem fixa, o que corresponde à aplicabilidade de Decorator (acrescentar responsabilidades a objetos individuais, evitar explosão de combinações). Porém cache é exemplo clássico de Proxy e a estrutura dos dois padrões é quase idêntica, então é provável que respostas corretas no raciocínio venham rotuladas como Proxy.

Ajustes no gabarito: problema reescrito (a frase "não oferece a mesma interface" era um argumento fraco); justificativa explicita as 4 combinações e o efeito da ordem; regra para Proxy: **alternativa aceitável**, registrada com `padrao_coincide=false` e relatada à parte, com nota 2 de justificativa somente se tratar das duas responsabilidades e de sua combinação. No contexto P2, "novas camadas" virou "novos comportamentos opcionais" para não sugerir envoltórios.

Observação para a análise: `consolidar.py` calcula `padrao_coincide` apenas contra `padrao_esperado`; `alternativas_aceitaveis` não é lido automaticamente. A contagem de alternativas aceitáveis deve ser feita na adjudicação humana (campo `observacoes`).

## C18 — força do positivo

Antes: `Celula` tinha uma margem e uma borda. Sob P1, "uma classe com dois parâmetros" é uma resposta `nenhum` bem defensável, e o cenário ficava fraco e próximo de C15.

**Alteração:** acrescentado um terceiro adorno opcional (`destaque`) que também afeta largura e desenho, e um terceiro exemplo no `main`. O código passa a mostrar três responsabilidades combinadas por flags com ordem de aninhamento fixa (destaque → margem → borda), justamente o que GoF usa para motivar Decorator. O contexto P2 trocou "adornos" (vocabulário próximo do padrão) por "elementos visuais" e menciona destaques repetidos e margem fora da borda, impossíveis no desenho atual.

## Contextos P2

- Nenhum contexto nomeia padrões (verificado pelos testes).
- Os 8 controles são descritivos e neutros; não sugerem evolução.
- Os contextos dos positivos são diretivos em alguns casos (C08–C10 "por subclasses", C17 "preservando a interface do canal"). Isso é verdadeiro e coerente com o protocolo, mas reforça a ameaça já registrada no artigo: o efeito de P2 mistura informação de requisito com pista de solução.
- Alterados: C13 (novo cenário), C16 ("camadas" → "comportamentos opcionais"), C18 ("adornos" → "elementos visuais").

## Verificação técnica após as alterações

- `bash validar_java.sh`: 24/24 compilados com `--release 11 -Xlint:all -Werror` e executados (JDK 21 portátil, pois a máquina não tinha JDK).
- `python3 -m unittest discover -s tests`: 23 testes aprovados (hashes, igualdade individual/agregado, ausência de nomes de padrões, clones < 0,90).
- Hashes de C13 e C18 atualizados nos gabaritos e em `analise/revisao_tecnica_cenarios.json`.

## O que a equipe precisa fazer antes da coleta

1. Um integrante humano lê este parecer e confirma ou rejeita cada linha da tabela, em especial C13, C16 e C18. Registrar nome, data e divergências em `analise/acompanhamento.csv` (colunas `revisor` e `status_validacao`).
2. Se houver concordância, alterar `status` para o valor validado nos gabaritos individuais e no agregado (e ajustar o teste que hoje exige `PENDENTE_VALIDACAO_HUMANA`).
3. Commit de congelamento e só então `python3 coletar.py --repeticoes 3`.
4. No artigo (Ameaças): similaridade estrutural residual dentro das famílias (C08/C09, C11/C14), cenários didáticos conhecidos (C15) e cenários gerados com apoio de LLM e revisados por outro LLM antes da revisão humana.
