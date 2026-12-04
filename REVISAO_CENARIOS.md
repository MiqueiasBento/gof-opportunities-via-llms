> **Atualização em 04/12/2026:** a equipe confirmou nesta conversa a aprovação humana de todos os cenários. Os estados anteriores abaixo são históricos. A versão aprovada e os parâmetros estão registrados em `analise/CONGELAMENTO_2026-12-04.json` (caminho a partir da raiz do repositório). O gabarito original do piloto foi preservado; sua aprovação está registrada no acompanhamento.

# Revisão técnica dos cenários — 03/12/2026

Os 20 casos de extensão foram reescritos após identificar semelhanças excessivas na versão anterior. Os quatro cenários do piloto, seu gabarito, P1/P2, os quatro contextos originais e todos os arquivos de respostas foram preservados. A conferência de hashes anteriores confirmou essa preservação. Não houve consulta às APIs nem coleta nesta tarefa.

Os resultados abaixo são exclusivamente técnicos. A distribuição de 24 casos é 4 Strategy, 4 Factory Method, 4 Observer, 4 Decorator e 8 controles. Nenhuma aplicabilidade foi validada por humanos. Autor e revisor permanecem sem atribuição no acompanhamento.

| ID | Tipo | Padrão esperado | Problema / situação | Local esperado | Compilação | Execução main | Validação humana |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C01 | positivo | Strategy | Algoritmos alternativos de desconto estão reunidos em um switch; adicionar uma campanha exige editar o cálculo central e dificulta testar cada regra isoladamente. | C01.Caixa.calcular(Pedido, String), principalmente o switch de campanha; Caixa.emitir é o cliente do cálculo. | OK — isolada, Java 11 | OK — exit 0 | PENDENTE_VALIDACAO_HUMANA |
| C02 | positivo | Factory Method | Unidade.processar conhece suas subclasses e instancia produtos concretos usando instanceof; cada novo canal exige alterar a base que deveria ser reutilizável. | C02.Unidade.processar(String, int), bloco que instancia RegistroLocal ou RegistroExterno; subclasses UnidadeLocal e UnidadeExterna. | OK — isolada, Java 11 | OK — exit 0 | PENDENTE_VALIDACAO_HUMANA |
| C03 | controle | nenhum | Não há problema de variabilidade ou acoplamento que justifique um novo padrão GoF no escopo apresentado. | Não se aplica; examinar Item.subtotal, Compra.total e Compra.recibo. | OK — isolada, Java 11 | OK — exit 0 | PENDENTE_VALIDACAO_HUMANA |
| C04 | controle | nenhum | A classificação de datas é uma função simples de dados imutáveis, sem ciclo de transições ou algoritmos substituíveis. | Não se aplica; examinar Emprestimo.situacao, Emprestimo.diasDeAtraso e C04.resumir. | OK — isolada, Java 11 | OK — exit 0 | PENDENTE_VALIDACAO_HUMANA |
| C05 | positivo | Strategy | Seleção de bolsistas reúne filtragem e ordenação de editais diferentes em um único método. | Selecao.selecionar | OK — isolada, Java 11 | OK — exit 0 | PENDENTE_VALIDACAO_HUMANA |
| C06 | positivo | Strategy | Recorte temporal e três algoritmos estatísticos evoluem no mesmo método. | Consulta.resumir | OK — isolada, Java 11 | OK — exit 0 | PENDENTE_VALIDACAO_HUMANA |
| C07 | positivo | Strategy | Duas formas de distribuir palavras em linhas compartilham validação, mas mantêm algoritmos distintos dentro da mesma operação. | Paragrafo.distribuir | OK — isolada, Java 11 | OK — exit 0 | PENDENTE_VALIDACAO_HUMANA |
| C08 | positivo | Factory Method | A base de exportação conhece subclasses para decidir qual Documento instanciar. | Exportacao.exportar; ExportacaoTexto; ExportacaoTabela | OK — isolada, Java 11 | OK — exit 0 | PENDENTE_VALIDACAO_HUMANA |
| C09 | positivo | Factory Method | A rotina comum escolhe tipos concretos de sessão e acessa configuração da subclasse remota. | Sincronizacao.executar; SincronizacaoLocal; SincronizacaoRemota | OK — isolada, Java 11 | OK — exit 0 | PENDENTE_VALIDACAO_HUMANA |
| C10 | positivo | Factory Method | O algoritmo de layout de uma página depende de um subtipo concreto para construir blocos. | Pagina.montar; PaginaFotos | OK — isolada, Java 11 | OK — exit 0 | PENDENTE_VALIDACAO_HUMANA |
| C11 | positivo | Observer | Mudanças de matrícula repetem chamadas a consumidores concretos de disponibilidade. | Turma.matricular; Turma.cancelar; vínculos com Painel e ListaDeEspera | OK — isolada, Java 11 | OK — exit 0 | PENDENTE_VALIDACAO_HUMANA |
| C12 | positivo | Observer | A sincronização de gráfico e alarme é responsabilidade de um único caminho de atualização, fora da estação. | Coletor.executar; Estacao.receber; Grafico.incluir; Alarme.examinar | OK — isolada, Java 11 | OK — exit 0 | PENDENTE_VALIDACAO_HUMANA |
| C13 | positivo | Observer | Histórico e contador fazem polling da versão do documento e perdem alterações entre consultas (reescrito em 04/12). | Documento.renomear; Historico.verificar; Contador.verificar | OK — isolada, Java 11 | OK — exit 0 | PENDENTE_VALIDACAO_HUMANA |
| C14 | positivo | Observer | O compromisso contém referências concretas às integrações de calendário e correio. | Compromisso.remarcar; Calendario.mover; Correio.avisar | OK — isolada, Java 11 | OK — exit 0 | PENDENTE_VALIDACAO_HUMANA |
| C15 | positivo | Decorator | Adicionais repetíveis combinam custo e descrição em uma classe central que cresce com cada novo ingrediente. | Pedido.preco; Pedido.descricao; Bebida | OK — isolada, Java 11 | OK — exit 0 | PENDENTE_VALIDACAO_HUMANA |
| C16 | positivo | Decorator | Cache e auditoria opcionais são reunidos em uma classe que não oferece a mesma interface do repositório. | Consulta.buscar; Repositorio | OK — isolada, Java 11 | OK — exit 0 | PENDENTE_VALIDACAO_HUMANA |
| C17 | positivo | Decorator | Transformações opcionais e reversíveis de bytes são centralizadas em ambos os sentidos de E/S. | Arquivo.salvar; Arquivo.abrir; Canal | OK — isolada, Java 11 | OK — exit 0 | PENDENTE_VALIDACAO_HUMANA |
| C18 | positivo | Decorator | Destaque, margem e borda combinados por flags com ordem fixa (destaque acrescentado em 04/12). | Celula.largura; Celula.desenhar; Trecho | OK — isolada, Java 11 | OK — exit 0 | PENDENTE_VALIDACAO_HUMANA |
| C19 | controle | nenhum | Verificação direta de intervalo e valor de uma hospedagem. | Hospedagem.noites; Hospedagem.valor; Hospedagem.sobrepoe; disponivel | OK — isolada, Java 11 | OK — exit 0 | PENDENTE_VALIDACAO_HUMANA |
| C20 | controle | nenhum | Importação local de inteiros com diagnóstico de linhas inválidas. | importar; Resultado.soma | OK — isolada, Java 11 | OK — exit 0 | PENDENTE_VALIDACAO_HUMANA |
| C21 | controle | nenhum | Manutenção de saldos e consulta explícita dos produtos abaixo do mínimo. | Estoque.entrada; Estoque.retirar; Estoque.imprimirBaixos | OK — isolada, Java 11 | OK — exit 0 | PENDENTE_VALIDACAO_HUMANA |
| C22 | controle | nenhum | Conversão de três unidades físicas e verificação de limite absoluto. | Amostra.celsius; converter | OK — isolada, Java 11 | OK — exit 0 | PENDENTE_VALIDACAO_HUMANA |
| C23 | controle | nenhum | Cálculo de comprimento de uma sequência de pontos e consulta em retângulo. | Percurso.distancia; Percurso.dentro | OK — isolada, Java 11 | OK — exit 0 | PENDENTE_VALIDACAO_HUMANA |
| C24 | controle | nenhum | Correção de respostas com pesos fixos e lista das questões erradas. | corrigir; Questao; Correcao | OK — isolada, Java 11 | OK — exit 0 | PENDENTE_VALIDACAO_HUMANA |

> **Atualização 04/12/2026:** C13 reescrito, C18 ampliado e gabaritos de C08, C12 e C16 ajustados após revisão assistida por LLM. Ver `analise/REVISAO_LLM_GABARITOS.md`. A validação humana continua pendente.

## Organização dos gabaritos

Cada novo cenário tem um arquivo individual `gabarito/C05.json` a `gabarito/C24.json`, incluindo tipo, ID, status, local, problema, aplicabilidade, alternativas, ressalvas e hash do código. `gabarito/extensao_preliminar.json` agrega exatamente essas mesmas entradas para compatibilidade com a consolidação existente. Um teste verifica a igualdade entre arquivos individuais e agregado; alterações humanas devem ser refletidas em ambos. O gabarito original do piloto permanece em `gabarito/preliminar.json`.

## Execução técnica

`bash validar_java.sh` compilou cada arquivo em diretório próprio com `javac --release 11 -Xlint:all -Werror -encoding UTF-8` e executou todos os 24 métodos main. As saídas estão registradas em `analise/revisao_tecnica_cenarios.json`. Nenhuma biblioteca externa foi utilizada.

Os 23 testes locais passaram, incluindo distribuição, hashes, correspondência entre gabaritos individuais e agregado, contextos e triagem de clones. A suíte usa respostas simuladas em pastas temporárias e não faz consultas reais.

Os novos positivos têm 51–61 linhas. Os controles C19–C24 têm 40–48 linhas: exceção deliberada à preferência de 50–100 para manter regras diretas sem métodos, validações ou repetições artificiais. O teste de tamanho aceita explicitamente esses seis controles curtos.

## Diversidade e limites da verificação

A triagem de clones normalizou nomes e literais e comparou os 190 pares da extensão. O maior índice de semelhança foi 0.824 entre C12 e C13. Nenhum par atingiu 0,90. Esse limiar é uma heurística técnica, não prova de independência estatística nem validação de qualidade. A equipe deve verificar diversidade conceitual e não apenas textual.

Factory Method conserva a estrutura necessária de criação em um fluxo reutilizado, mas muda produtos, construção e operações (documento de exportação, sessão de sincronização e bloco de página). Observer varia a origem das mudanças e o caminho de sincronização; C12/C13 incluem consumidores mantidos por um controlador, em vez de dentro da entidade. Decorator varia preço/descrição, cache/auditoria, transformação reversível de bytes e dimensão/renderização.

Foi verificada ausência dos nomes dos padrões nos arquivos Java e contextos novos. Os nomes de classes e métodos indicam o domínio. P1 e P2 permanecem intactos. Os gabaritos não são enviados ao modelo.

## Pontos para a revisão humana

- **C05:** Distinguir a troca de um Comparator da substituição da seleção completa.
- **C06:** Uma extração de métodos pode bastar em escopo fixo; P2 informa evolução real.
- **C07:** Os modos são algoritmos alternativos, não estados de um documento.
- **C08:** Não confundir com Abstract Factory: há um único produto variável, Documento.
- **C09:** O canal remoto é simulado localmente; a oportunidade é criação de sessão, não transporte de rede.
- **C10:** A base concreta com produto padrão é intencional; não exigir que ela se torne abstrata.
- **C11:** Preservar política de aviso e inicialização; não assumir que cada vaga representa evento único.
- **C12:** Identificar a necessidade na origem e nos caminhos de atualização; não apenas mover chamadas para outro controlador.
- **C13:** Registrar se uma notificação por alteração atende também o futuro desfazer; não presumir Command como solução principal apenas pelo contexto.
- **C14:** Evitar notificações em remarcação sem mudança; distinguir atualização de consumidores de mediação entre pares.
- **C15:** Em cardápio fixo, uma lista de itens simples pode bastar; justificar benefício da composição de responsabilidades.
- **C16:** Cache também pode motivar Proxy. Julgar a composição de responsabilidades e a justificativa, não apenas o rótulo.
- **C17:** Não chamar inversão de bits de criptografia segura nem marca fixa de verificação de integridade. Ordem e round-trip são essenciais.
- **C18:** Distinguir adornos combináveis de alteração da própria estrutura interna de um trecho.
- **C19:** Não inferir tarifas dinâmicas, notificações ou sistemas de pagamento.
- **C20:** Não inferir múltiplos formatos ou fontes de leitura.
- **C21:** Limite mínimo não implica requisito de alarme automático.
- **C22:** Controle próximo a Strategy: distinguir unidade dos dados de política variável de algoritmo.
- **C23:** Não inferir rotas alternativas, renderização ou hierarquia de figuras.
- **C24:** Não inferir outros tipos de avaliação ou critérios de pontuação.

C16 admite Proxy como alternativa limitada ao cache/controle; a proposta principal depende do requisito de composição ordenável de comportamentos. C15 e C18 exigem avaliar se a variabilidade real justifica abstrações adicionais. C22 contém switch intencionalmente: a simples presença de condicionais não deve determinar recomendação de Strategy. Nos controles, não inferir requisitos futuros não apresentados.

## Próxima etapa

A equipe deve julgar código e contexto de cada cenário, registrar divergências e decisão em uma única rodada, corrigir ambiguidades, revisar hashes e congelar a versão aprovada antes da coleta. `analise/acompanhamento.csv` mantém a validação pendente. O relatório técnico não autoriza marcar cenários como validados. Não houve alteração de distribuição, modelos, prompts globais ou critérios de avaliação. A revisão de conteúdo dos cenários novos exige congelamento de novos hashes, sem reaproveitar eventuais respostas de versões anteriores.

```bash
bash validar_java.sh
python3 -m unittest discover -s tests -v
```

A coleta permanece pendente de aprovação humana; os comandos existentes no README devem ser usados somente após essa aprovação.
