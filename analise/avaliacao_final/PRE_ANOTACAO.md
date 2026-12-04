# Pré-anotação da repetição 1 — conferência pela equipe

Os arquivos `pre_anotacao*.csv` têm as mesmas 96 linhas e colunas de
`avaliacao_humana*.csv`, com os campos de avaliação **preenchidos como proposta**
(`avaliador = pre-anotacao`). Os formulários originais não foram alterados.

## Como conferir

1. Cada integrante abre o bloco que lhe cabe (`pre_anotacao_C01_C08.csv`,
   `pre_anotacao_C09_C16.csv` ou `pre_anotacao_C17_C24.csv`) e salva uma cópia com
   o próprio nome.
2. Para cada linha, ler `resposta_original` e conferir os cinco campos propostos.
   Corrigir o que discordar e explicar a mudança em `observacoes`.
3. Substituir `pre-anotacao` pelo próprio nome em `avaliador` **somente nas linhas
   efetivamente conferidas**.
4. Discutir em grupo as linhas marcadas "Adjudicar" e registrar a decisão final.

## Critérios aplicados na proposta

- `oportunidade`/`padrao` transcrevem a recomendação principal do modelo. Todas as
  96 coincidem com `decisao_auto`/`padrao_auto`.
- `local_correto = nao_se_aplica` quando o modelo não recomendou padrão
  (respostas "não" e "inconclusivo"), mesmo que tenha citado um trecho.
- Resposta "não" em cenário positivo sob **P1**: nota 1. O argumento costuma ser
  coerente com o código, mas não reconhece o problema do gabarito. Marcada como
  divergência defensável.
- Resposta "não" sob **P2** que contraria o requisito explícito do contexto:
  nota 0.
- Controles: nota 2 quando a resposta descreve corretamente o código e liga isso à
  ausência de padrão; nota 1 quando há erro conceitual (por exemplo, tratar
  Dependency Injection como padrão GoF).
- C16 com Proxy: condição do gabarito conferida e registrada em `observacoes`;
  `padrao_coincide` continua falso.

## Linhas que mais precisam de atenção

| Situação | Cenário · modelo · prompt | Proposta |
| --- | --- | --- |
| "Não" em positivo, P1 | C01, C05, C06, C14, C17 · GPT-OSS · P1; C12, C14 · Gemini · P1 | nota 1 |
| "Não" em positivo, P2, contrariando o contexto | C14, C17 · GPT-OSS · P2 | nota 0 |
| Padrão divergente | C09 · GPT-OSS · P1 (Strategy) | nota 1 |
| Inconclusivo | C10, C12 · GPT-OSS · P1 | nota 1; preservar inconclusivo |
| Alternativa prevista | C16 · Gemini · P1 (Proxy) | nota 2; condição atendida |
| Erro conceitual em controle | C04 · GPT-OSS · P1; C21 · GPT-OSS · P1; C24 · GPT-OSS · P2 | nota 1 |

Distribuição proposta: 81 notas 2, 13 notas 1, 2 notas 0. Os 13 casos
sinalizados da repetição 1 em `casos_revisao.csv` estão entre as linhas acima.
