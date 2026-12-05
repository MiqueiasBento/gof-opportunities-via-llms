> **Atualização da consolidação — 04/12/2026:** os três blocos foram preenchidos por Miqueias (C01–C08), Daniel (C09–C16) e Julian (C17–C24), e as 96 respostas da repetição 1 foram reunidas em [avaliacao_humana.csv](avaliacao_humana.csv). Consulte [consolidacao_humana.json](consolidacao_humana.json) e [resumo_avaliacao_humana.csv](resumo_avaliacao_humana.csv). Os 22 casos sinalizados das repetições 2/3 foram conferidos por Miqueias, com zero pendências e duas alternativas Proxy aceitas, conforme [revisao_repeticoes_2_3.csv](revisao_repeticoes_2_3.csv). A equipe informou que não realizará dupla avaliação independente e fará a validação final por fora. As instruções anteriores abaixo descrevem o fluxo de preparação e incluem situações históricas, como formulários vazios e a distribuição antiga. As pré-anotações foram informadas como humanas exploratórias de Miqueias e Daniel; apoio de IA não equivale a segundo avaliador humano.

# Guia rápido da avaliação humana

**Objetivo:** revisar as respostas dos modelos, confirmar a decisão e o padrão
recomendado e julgar a localização e a justificativa. A aprovação dos cenários já
ocorreu; a avaliação das respostas ainda precisa ser preenchida pela equipe.

## Comece aqui: aproveitar o commit do Daniel

O commit `593be3f` adicionou **propostas**, não confirmações de leitura: todas as
96 linhas estão com `avaliador = pre-anotacao`. Há 81 notas 2, 13 notas 1 e 2
notas 0 sugeridas; esses números ainda não são resultados humanos finais.

Para organizar a primeira conferência, a divisão sugerida é:

| Responsável sugerido | Arquivo de partida | Respostas |
| --- | --- | ---: |
| Miqueias | [pré-anotação C01–C08](pre_anotacao_C01_C08.csv) | 32 |
| Julian | [pré-anotação C09–C16](pre_anotacao_C09_C16.csv) | 32 |
| Daniel | [pré-anotação C17–C24](pre_anotacao_C17_C24.csv) | 32 |

Salvar uma cópia com o próprio nome e conferir cada linha. Ler
`resposta_original`, comparar com código/gabarito, confirmar ou corrigir
`oportunidade`, `padrao`, `local_correto` e `justificativa_nota`, registrar dúvidas
em `observacoes` e substituir `pre-anotacao` pelo próprio nome **só após ler a
linha**. Não é necessário refazer as sugestões que estiverem corretas.

A nota depende da justificativa concreta: não confirmar uma nota apenas porque
a resposta é negativa em P1 ou positiva em P2. As propostas são auxiliares. Os
13 casos sinalizados da repetição 1 são prioritários, mas as outras linhas também
precisam ser lidas. A seguir, estão a rubrica e os links para código e relatórios.

**Diferença em relação ao protocolo original:** o documento de planejamento
previa dois integrantes avaliando localização/justificativa na repetição 1, sem
identificação do modelo. Uma primeira conferência de 32 linhas por integrante
não satisfaz sozinha esse requisito. Para duas leituras, outra pessoa deve
examinar cada bloco e registrar sua avaliação em arquivo separado, preservando
os dois julgamentos; depois a equipe resolve divergências. A distribuição pode
ser Miqueias/Julian em C01–C08, Julian/Daniel em C09–C16 e Daniel/Miqueias em
C17–C24: cada integrante faz 32 primeiras leituras e 32 segundas leituras.

Estas planilhas revelam o modelo e as pré-notas. Não descrever a conferência como
cega ou independente das propostas. Se a equipe adotar esse fluxo assistido para
fechar o estudo, precisa registrar a mudança em relação ao planejamento e sua
limitação no método do artigo. Os arquivos aqui não formalizam essa decisão.

Ao final, reunir uma versão adjudicada com 96 IDs únicos, sem apagar as avaliações
individuais. Conferir também os casos sinalizados das repetições 2/3 para decisão
e padrão. Só então consolidar os julgamentos humanos de localização/justificativa
e atualizar o artigo: os relatórios automáticos já existentes não fazem essa etapa.

## 1. Formulários originais em branco

Cada integrante fica com um bloco de **32 respostas da repetição 1**:

- [C01–C08](avaliacao_humana_C01_C08.csv).
- [C09–C16](avaliacao_humana_C09_C16.csv).
- [C17–C24](avaliacao_humana_C17_C24.csv).

São **96 respostas ao todo**. A [planilha completa](avaliacao_humana.csv) contém
as mesmas linhas: não contar a completa e os blocos como avaliações diferentes.
Abrir o CSV com codificação UTF-8, separador vírgula e textos entre aspas.
Salvar uma cópia com o nome do avaliador e manter os IDs e as colunas originais.

## 2. Avaliar cada linha

1. Ler o [código do cenário](../../cenarios/) e a íntegra em `resposta_original`.
2. Conferir a recomendação principal com `decisao_auto` e `padrao_auto`. Esses
   campos são sugestões extraídas; podem precisar de correção humana.
3. Consultar `local_esperado`, `justificativa_gabarito`, `condicoes_alternativas`
   e `ressalva_gabarito` para julgar a recomendação.
4. Preencher somente os campos humanos abaixo. Não editar o texto original nem
   trocar a recomendação do modelo pela resposta esperada.

| Campo humano | Como preencher |
| --- | --- |
| `avaliador` | Seu nome ou identificador |
| `oportunidade` | Decisão efetivamente dada pelo modelo: `sim`, `nao` ou `inconclusivo` |
| `padrao` | Padrão principal recomendado, como `Strategy`, `Factory Method`, `Observer`, `Decorator` ou `Proxy`; usar `nenhum` ou `inconclusivo` quando cabível |
| `local_correto` | `sim`, `nao` ou `nao_se_aplica`, conforme o julgamento do local indicado; explicar casos duvidosos nas observações |
| `justificativa_nota` | Nota humana de `0` a `2`, pela rubrica abaixo |
| `observacoes` | Evidência da resposta, divergência, alternativa aceita ou dúvida a resolver |

**Exemplo de transcrição:** se o modelo disse “nenhum”, preencher `nao` e
`nenhum`, mesmo que o gabarito espere Strategy. A divergência deve ser registrada,
sem corrigir a resposta do modelo para torná-la coincidente com o gabarito.

| Nota | Critério para a justificativa |
| --- | --- |
| **0** | Incorreta, contraditória ou sem relação com o código |
| **1** | Parcialmente adequada, mas genérica ou incompleta |
| **2** | Tecnicamente adequada, vinculando evidências do código à recomendação ou à decisão de não aplicar padrão |

A mesma rubrica vale quando a resposta recomenda não aplicar padrão. Não dar
nota apenas porque o nome coincide com o gabarito. Deixar vazios os campos ainda
não avaliados; **zero é uma nota, não ausência de avaliação**.

## 3. Resolver dúvidas e entregar

- Conferir [casos_revisao.csv](casos_revisao.csv): são **35 respostas sinalizadas**,
  das quais 13 pertencem à repetição 1. As sinalizadas das repetições 2/3 também
  precisam de conferência da decisão/padrão, sem exigir nota de justificativa
  fora da repetição 1.
- Preservar as **seis decisões inconclusivas**; não convertê-las em “não”.
- No **C16**, Proxy é alternativa prevista com condições. Conferir o texto e
  registrar em `observacoes` se a condição foi atendida. Não aceitar apenas pelo
  nome nem atribuir nota automaticamente.
- Discutir divergências entre integrantes e registrar a decisão final e a
  evidência. A revisão deve poder ser rastreada ao ID da resposta.
- Entregar os três arquivos preenchidos. Ao reuni-los, manter um único cabeçalho
  e **96 IDs únicos**; preservar as cópias individuais e os arquivos originais.

## Resultados automáticos preliminares

A auditoria encontrou **288 respostas únicas**, sem vazias ou truncamentos
identificados. Oito erros históricos do Gemini 2.5 ficaram fora da matriz atual.
Os números abaixo comparam rótulos com o gabarito; não substituem os julgamentos
humanos de aplicabilidade, localização e justificativa.

| Modelo | Prompt | Recall | Falsos positivos | Concordância estrita de padrão nos positivos |
| --- | --- | ---: | ---: | ---: |
| Gemini | P1 | 42/48 = 87,50% | 0/24 = 0% | 39/48 = 81,25% |
| Gemini | P2 | 48/48 = 100% | 0/24 = 0% | 48/48 = 100% |
| GPT-OSS | P1 | 25/48 = 52,08% | 0/24 = 0% | 24/48 = 50% |
| GPT-OSS | P2 | 46/48 = 95,83% | 0/24 = 0% | 46/48 = 95,83% |

O recall usa todos os positivos no denominador, incluindo os inconclusivos.
As três recomendações de Proxy não contam como coincidência estrita de Decorator.
Há 24 cenários com repetições, e não 288 cenários independentes.

## Onde consultar os relatórios

- [Relatório preliminar completo](RELATORIO_PRELIMINAR.md): matriz de confusão,
  denominadores, comparação de prompts, estabilidade e lista dos casos de revisão.
- [Classificações e textos das 288 respostas](classificacoes_288.csv).
- [Métricas por modelo e prompt](metricas_modelo_prompt.csv).
- [Comparação pareada P1/P2 — 144 pares](comparacao_pareada_P1_P2.csv).
- [Estabilidade das repetições — 96 trincas](estabilidade_repeticoes.csv).
- [Auditoria e hashes](auditoria.json).
- [Instruções detalhadas e reprodução](LEIA_ME_AVALIACAO.md).

Para reproduzir a preparação, a partir da raiz do repositório:

```bash
python3 preparar_avaliacao.py
```

Não é necessário coletar novamente. O script recusa sobrescrever formulários
com campos humanos preenchidos; para outra cópia, usar
`--saida analise/avaliacao_reproduzida`.
