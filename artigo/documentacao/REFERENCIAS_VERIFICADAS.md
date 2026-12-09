# Verificação das referências

Consulta em 09/12/2026. Os 11 DOI abaixo foram conferidos nos metadados depositados pelas editoras no Crossref; o arquivo JSON preserva título, autoria, veículo, ano, volume, páginas ou número de artigo e DOI. Acesso a metadados e bibliotecas TeX não envolveu chamadas às APIs dos modelos do experimento.

| Chave BibTeX | Título confirmado | Fonte de metadados |
| --- | --- | --- |
| krueger | Software reuse | [Crossref](https://api.crossref.org/works/10.1145/130844.130856) / [DOI](https://doi.org/10.1145/130844.130856) |
| frakes | Software reuse research: status and future | [Crossref](https://api.crossref.org/works/10.1109/tse.2005.85) / [DOI](https://doi.org/10.1109/tse.2005.85) |
| ampatzoglou | AI-assisted code refactoring: Where can it be helpful and where do humans outperform it? | [Crossref](https://api.crossref.org/works/10.1016/j.jss.2026.112862) / [DOI](https://doi.org/10.1016/j.jss.2026.112862) |
| kim | Comparative analysis of design pattern implementation validity in LLM-based code refactoring | [Crossref](https://api.crossref.org/works/10.1016/j.jss.2025.112519) / [DOI](https://doi.org/10.1016/j.jss.2025.112519) |
| kjellberg | Strategies for Guiding LLMs to Use Software Design Patterns: A Case of Singleton | [Crossref](https://api.crossref.org/works/10.1145/3803846.3807469) / [DOI](https://doi.org/10.1145/3803846.3807469) |
| liu | Exploring the potential of general purpose LLMs in automated software refactoring: an empirical study | [Crossref](https://api.crossref.org/works/10.1007/s10515-025-00500-0) / [DOI](https://doi.org/10.1007/s10515-025-00500-0) |
| christopoulou | Automated refactoring to the Strategy design pattern | [Crossref](https://api.crossref.org/works/10.1016/j.infsof.2012.05.004) / [DOI](https://doi.org/10.1016/j.infsof.2012.05.004) |
| mens | A survey of software refactoring | [Crossref](https://api.crossref.org/works/10.1109/tse.2004.1265817) / [DOI](https://doi.org/10.1109/tse.2004.1265817) |
| wohlin | Experimentation in Software Engineering | [Crossref](https://api.crossref.org/works/10.1007/978-3-642-29044-2) / [DOI](https://doi.org/10.1007/978-3-642-29044-2) |
| kitchenham | Preliminary guidelines for empirical research in software engineering | [Crossref](https://api.crossref.org/works/10.1109/tse.2002.1027796) / [DOI](https://doi.org/10.1109/tse.2002.1027796) |
| zisa | Design Pattern-Based Code Refactoring with LLMs | [Crossref](https://api.crossref.org/works/10.1109/saner67736.2026.00033) / [DOI](https://doi.org/10.1109/saner67736.2026.00033) |

## Livros e verificação do conteúdo

- Gamma et al.: [página da editora](https://www.informit.com/store/design-patterns-elements-of-reusable-object-oriented-9780321770462), copyright 1995; a publicação inicial ocorreu em 1994. Mantido o ano bibliográfico 1995 usado na versão de partida.
- Fowler: [página do autor](https://www.martinfowler.com/books/refactoring.html), segunda edição publicada no final de 2018.
- Kerievsky: [página da editora](https://www.informit.com/store/refactoring-to-patterns-9780321213358), publicação em agosto de 2004; a edição tem copyright 2005. Mantido o ano de publicação 2004.
- Liu et al.: [resumo da Springer](https://link.springer.com/article/10.1007/s10515-025-00500-0), que confirma os 180 casos de 20 projetos e a distinção entre identificação e recomendação.
- Ampatzoglou et al.: [página da editora](https://www.sciencedirect.com/science/article/pii/S0164121226000956), com o contraste entre etapas cognitivas e implementação.
- Kim: [página da editora](https://www.sciencedirect.com/science/article/pii/S0164121225001876), que descreve dois sistemas e avaliação de conformidade. Números detalhados de PIQS e alegações não necessárias sobre a filtragem de sugestões foram removidos da escrita revisada.
- Zisa et al.: [página oficial do SANER](https://conf.researchr.org/details/saner-2026/saner-2026-short-papers-and-posters-track/6/Design-Pattern-based-Code-Refactoring-with-LLMs), abordagem orientada a testes para padrão especificado.
- Kjellberg et al.: [texto dos autores](https://arxiv.org/html/2605.26898v1), seção de validade: as 164 tarefas não exigem Singleton e a adequação do padrão não é avaliada. Não se equiparou essa condição ao protocolo de recusa dos controles deste estudo.
- Christopoulou et al.: [página da editora](https://www.sciencedirect.com/science/article/pii/S0950584912001024), identificação e transformação automatizadas para Strategy.
- Frakes e Kang: [cópia do artigo IEEE](https://www.cse.chalmers.se/~feldt/courses/sple/papers/frakes_2005_sw_reuse_status_and_future.pdf), autoria e dados da edição conferidos também com os metadados.

Na tabela comparativa, NR significa que controles negativos voltados a recusar padrões não foram reportados nas fontes consultadas. Não se converteu ausência de informação em alegação categórica de ausência de controles. Percentuais de outros estudos sem necessidade para o argumento foram retirados, em vez de reproduzidos sem verificação do contexto.

## Repositório

O endereço https://github.com/MiqueiasBento/gof-opportunities-via-llms foi confirmado como público pelo conector GitHub. A presença de um commit local não publica os arquivos novos; o envio remoto continua separado do versionamento.

## Ampliação para 20 referências

Seis entradas adicionadas e conferidas em `referencias_adicionais_crossref.json`, com citações no texto; total de 20 referências citadas. Prechelt e Ampatzoglou (2012) fundamentam o compromisso entre padrões e soluções simples; Hou amplia a fundamentação de LLMs; Pandey distingue reconhecimento de padrões existentes de recomendação de introdução; Wedyan/Abufakher e Vokáč apoiam a discussão de efeitos sobre qualidade. As conclusões numéricas não foram alteradas. Hou possui 79 páginas conforme os metadados; esse dado foi acrescentado ao BibTeX.

- `prechelt2001patterns`: [A controlled experiment in maintenance: comparing design patterns to simpler solutions](https://doi.org/10.1109/32.988711).
- `ampatzoglou2012methodology`: [A methodology to assess the impact of design patterns on software quality](https://doi.org/10.1016/j.infsof.2011.10.006).
- `wedyan2020impact`: [Impact of design patterns on software quality: a systematic literature review](https://doi.org/10.1049/iet-sen.2018.5446).
- `vokac2004defect`: [Defect frequency and design patterns: an empirical study of industrial code](https://doi.org/10.1109/tse.2004.99).
- `pandey2025recognition`: [Design pattern recognition: a study of large language models](https://doi.org/10.1007/s10664-025-10625-1).
- `hou2024llm`: [Large Language Models for Software Engineering: A Systematic Literature Review](https://doi.org/10.1145/3695988).
