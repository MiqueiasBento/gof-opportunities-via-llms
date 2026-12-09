# Artigo final sobre oportunidades GoF em Java

Base: `artigo_revisado_referencias_overleaf`, fornecida pela equipe. O arquivo principal foi renomeado para **artigo.tex**, respeitando a orientação do arquivo de exemplo ACM. `acmart.cls` e `ACM-Reference-Format.bst` foram preservados sem alteração. A opção oficial `nonacm` identifica a entrega acadêmica sem criar metadados de uma publicação ACM; o formato `sigconf` de duas colunas é mantido. A revisão abrange as 288 respostas quantitativas e mantém a avaliação humana de localização/justificativa restrita às 96 respostas da primeira repetição.

## Abrir e compilar

- **PDF:** [artigo.pdf](artigo.pdf).
- **Overleaf:** importar o ZIP de `../entrega/artigo_overleaf_2026-12-09.zip`, selecionar `artigo.tex` como arquivo principal e **XeLaTeX** como compilador. A bibliografia é processada por BibTeX com o estilo ACM.
- **Local:** executar `bash compilar.sh`, com `latexmk`/XeLaTeX ou `tectonic` instalado. O script grava auxiliares em `build/` e atualiza o PDF.

A compilação validada utilizou Tectonic 0.17.0 (motor XeTeX). Não são necessárias chaves nem chamadas aos modelos. A primeira compilação Tectonic pode baixar pacotes TeX; isso não é coleta experimental.

## Estrutura

- `artigo.tex`: metadados, autores, resumo, palavras-chave e inclusão das seções.
- `sections/`: introdução, quatro subseções de fundamentação, relacionados, método, execução, resultados por RQ, ameaças, conclusão e disponibilidade dos artefatos.
- `bibtex.bib`: 20 referências; os 17 DOI foram conferidos no Crossref, incluindo Krueger (1992) e Frakes e Kang (2005).
- `figuras/precisao_recall_f1.pdf`: cópia idêntica do gráfico vetorial da análise. O fluxo metodológico é desenhado diretamente em LaTeX.
- `documentacao/`: correções recebidas, atendimento, referências e verificação final.

## Dados que sustentam o texto

A fonte primária são os arquivos em `../analise/completa_288_2026-12-08/`, particularmente `RELATORIO_288_RQs.md`, `metricas_modelo_prompt.csv`, `resultados_por_padrao.csv`, `consistencia_resumo.csv` e `comparacao_pareada_resumo.csv`. Os julgamentos humanos preservados ficam em `../analise/avaliacao_final/`.

Precisão/recall/F1, matrizes e consistência usam as três repetições. Notas e localização usam somente a primeira. As alternativas Proxy foram aceitas antes desta escrita, sem transformar seus nomes em Decorator. O artigo não apresenta execução nem efeitos de refatorações.

## Versão de partida e publicação

Uma cópia anterior à edição foi preservada fora do repositório em `backup_artigo_referencias_2026-12-09.zip`, na pasta de trabalho da equipe. A pasta de origem também foi mantida intacta. Esta pasta `artigo/` é a versão revisada a entregar. O endereço do repositório foi confirmado como público; alterações locais só aparecerão nele após o envio dos commits. Não confundir o commit local com publicação remota.
