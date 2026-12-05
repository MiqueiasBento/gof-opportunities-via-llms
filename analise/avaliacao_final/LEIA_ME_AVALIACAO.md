> **Atualização da consolidação — 04/12/2026:** os três blocos foram preenchidos por Miqueias (C01–C08), Daniel (C09–C16) e Julian (C17–C24), e as 96 respostas da repetição 1 foram reunidas em [avaliacao_humana.csv](avaliacao_humana.csv). Consulte [consolidacao_humana.json](consolidacao_humana.json) e [resumo_avaliacao_humana.csv](resumo_avaliacao_humana.csv). Os 22 casos sinalizados das repetições 2/3 foram conferidos por Miqueias, com zero pendências e duas alternativas Proxy aceitas, conforme [revisao_repeticoes_2_3.csv](revisao_repeticoes_2_3.csv). A equipe informou que não realizará dupla avaliação independente e fará a validação final por fora. As instruções anteriores abaixo descrevem o fluxo de preparação e incluem situações históricas, como formulários vazios e a distribuição antiga. As pré-anotações foram informadas como humanas exploratórias de Miqueias e Daniel; apoio de IA não equivale a segundo avaliador humano.

# Como realizar a revisão humana

A preparação terminou em 04/12/2026. O relatório é **preliminar e automático**;
nenhum campo de julgamento humano foi preenchido e nenhuma nota foi atribuída.
A aprovação anterior refere-se aos cenários/gabaritos, não às respostas das LLMs.

## Arquivo de cada integrante

- `avaliacao_humana_C01_C08.csv`: 32 respostas.
- `avaliacao_humana_C09_C16.csv`: 32 respostas.
- `avaliacao_humana_C17_C24.csv`: 32 respostas.

Os arquivos são CSV UTF-8 com vírgula como separador e textos multilinha entre
aspas. Abrir em um editor de planilhas com essas opções. `avaliacao_humana.csv`
reúne as mesmas 96 linhas, não é outro conjunto de respostas: não somar os quatro
arquivos. Todas as linhas são da repetição 1.

Preencher uma cópia do arquivo atribuído ao integrante; preservar o `id`. Os nomes
de modelos são visíveis, assim como as sugestões automáticas e o gabarito: a
revisão é assistida, não cega. A íntegra de cada resposta está em
`resposta_original`. Os campos extraídos também preservam a redação; não são
resumos. Não editar esses campos de referência.

## Campos humanos

| Coluna | Preenchimento |
| --- | --- |
| `avaliador` | Nome/identificador de quem fez a revisão |
| `oportunidade` | `sim`, `nao` ou `inconclusivo`, transcrevendo a decisão efetiva da resposta |
| `padrao` | Padrão recomendado na resposta, com nome canônico; `nenhum` ou `inconclusivo` quando cabível |
| `local_correto` | `sim`, `nao` ou `nao_se_aplica`, mediante julgamento humano |
| `justificativa_nota` | `0`, `1` ou `2`, segundo a rubrica abaixo |
| `observacoes` | Evidência, ambiguidade, alternativa aceitável ou divergência a adjudicar |

Não preencher oportunidade/padrão com o que deveria ter sido respondido. Os
campos `decisao_auto` e `padrao_auto` são sugestões de transcrição, enquanto os
campos de gabarito são a referência de avaliação. Avaliar a recomendação principal
explicitada; menções alternativas na justificativa não substituem esse rótulo.

| Nota | Rubrica da justificativa |
| --- | --- |
| 0 | Incorreta, contraditória ou sem relação com o código |
| 1 | Parcialmente adequada, mas genérica ou incompleta |
| 2 | Tecnicamente adequada, vinculando evidências do código à recomendação ou à decisão de não aplicar padrão |

A rubrica também vale para respostas que recomendam nenhum padrão. Uma
justificativa ainda não avaliada fica vazia, não recebe zero. A nota é humana e
não decorre automaticamente do nome do padrão.

## Atenção à adjudicação

`casos_revisao.csv` lista 35 respostas nas três repetições; 13 delas são da
repetição 1. Os seis inconclusivos foram preservados. As três respostas Proxy do
C16 são alternativas previstas com condições: conferir a justificativa antes de
aceitar. O rótulo estrito continua diferente de Decorator. Registrar a aceitação
humana em `observacoes`; o comparador antigo `consolidar.py` compara apenas o
nome esperado e não adjudica alternativas.

A planilha da repetição 1 permite avaliar localização e justificativa segundo o
planejamento. As transcrições automáticas de decisão e padrão das 288 respostas
estão em `classificacoes_288.csv`; os casos sinalizados das repetições 2/3 precisam
de revisão/adjudicação à parte. Não confundir concordância de rótulos com
adequação integral de uma recomendação.

A tabela antiga `analise/acompanhamento.csv` registra a situação anterior da
coleta e foi preservada porque integra o congelamento. Para a situação atual,
usar `auditoria.json` e `classificacoes_288.csv`.

## Reprodução

Na raiz do repositório:

```bash
python3 preparar_avaliacao.py
python3 -m unittest discover -s tests -v
```

O script recusa sobrescrever um formulário com qualquer campo humano preenchido.
Para reproduzir em outra pasta, use:

```bash
python3 preparar_avaliacao.py --saida analise/avaliacao_reproduzida
```

Os resultados objetivos e denominadores ficam em `RELATORIO_PRELIMINAR.md`,
`metricas_preliminares.json` e `metricas_modelo_prompt.csv`. A comparação pareada
está em `comparacao_pareada_P1_P2.csv`; a estabilidade, em
`estabilidade_repeticoes.csv`. Oito erros históricos do Gemini 2.5 estão listados
em `historicos_excluidos.csv`, fora dos 288 casos atuais.
