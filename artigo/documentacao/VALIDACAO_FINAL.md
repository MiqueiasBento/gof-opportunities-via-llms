# Verificação final da entrega

Compilação em 09/12/2026 com Tectonic 0.17.0 (XeTeX) e BibTeX 0.99d, mantendo a classe acmart original em formato sigconf, modo nonacm para entrega acadêmica. PDF final com **9 páginas**, português e duas colunas.

- As 20 referências citadas foram resolvidas; nenhuma citação ou referência cruzada indefinida.
- O ZIP para Overleaf foi extraído e compilado em pasta temporária isolada; o texto extraído do PDF resultante é idêntico ao PDF final.
- Nenhum caractere ausente ou transbordamento horizontal na compilação final. A ampliação bibliográfica gerou um aviso de transbordamento vertical de aproximadamente 1,2 pt na última página, sem citações indefinidas. As páginas com tabelas e figuras foram inspecionadas visualmente; fluxo e gráficos estão legíveis e dentro das margens.
- Matriz por condição, resultados por família, métricas centrais, notas da repetição 1 e prefixos de IDs foram confrontados com os CSVs. Não foi encontrada divergência entre os números pedidos pelo professor e os dados.
- As fontes ACM de classe e estilo bibliográfico continuam idênticas às fornecidas. Os 431 arquivos científicos acompanhados no manifesto permanecem byte a byte preservados.
- Os 37 testes existentes e novos da análise foram aprovados; a consolidação confirmou 96 avaliações completas e 22 revisões complementares, sem pendências de preenchimento.
- Existem avisos tipográficos Underfull (espaçamento) e nove avisos BibTeX sobre campos opcionais de endereço editorial e extensão do artigo de Liu. As referências são renderizadas e identificadas por DOI; não foram inventadas páginas ou cidades para suprimir os avisos.

## Conferência editorial

Título e palavras-chave explicitam Java, GoF e reúso. O resumo distingue 288 respostas de 96 avaliações humanas. Os resultados são organizados por RQ1/RQ2/RQ3a/RQ3b; as métricas antigas da primeira repetição não são apresentadas como resultados quantitativos finais. Os critérios de abstenção, alternativas Proxy e denominador da localização são explícitos. A conclusão retoma as quatro RQs. Não se atribuem notas às repetições 2/3 nem se reivindicam implementações de refatorações.

## Decisões da equipe e publicação

A ausência da dupla avaliação independente e o snapshot não localizado de oito respostas GPT-OSS permanecem limitações relatadas, sem criar avaliações ou alterar o corpus. A equipe deve aprovar a versão final e conferir eventual limite de páginas, que não foi informado. O envio remoto dos commits não foi executado; é necessário publicar os novos artefatos antes de utilizar o link público como acesso a esta entrega completa.

A lista detalhada de arquivos e atendimento às solicitações está em [ATENDIMENTO_CORRECOES.md](ATENDIMENTO_CORRECOES.md); os hashes desta verificação estão em [validacao_final.json](validacao_final.json).

## Ampliação bibliográfica

A versão atual cita 20 referências, incluindo as seis solicitadas. Os resultados, a metodologia experimental e as conclusões numéricas permanecem iguais. A mudança de e-mail que já existia em `artigo.tex` foi preservada na compilação e no pacote.
