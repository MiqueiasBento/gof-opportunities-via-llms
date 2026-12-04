> **Atualização em 04/12/2026:** a equipe confirmou nesta conversa a aprovação humana de todos os cenários. Os estados anteriores abaixo são históricos. A versão aprovada e os parâmetros estão registrados em `analise/CONGELAMENTO_2026-12-04.json` (caminho a partir da raiz do repositório). O gabarito original do piloto foi preservado; sua aprovação está registrada no acompanhamento.

# Gabarito preliminar e avaliação humana

`preliminar.json` contém a proposta inicial de referência, com problema, padrão,
local, justificativa de aplicabilidade GoF, ressalvas e hash de cada cenário.
Ele não é enviado às APIs. As justificativas são paráfrases, não citações literais
do catálogo de Gamma et al. (1995).

## Revisão antes da coleta

Um segundo avaliador deve examinar cada cenário sem conhecer a proposta inicial;
divergências devem ser discutidas e, se necessário, resolvidas por um terceiro
integrante. Registrar nomes, data, divergências e decisão. Revisar ou excluir
cenários sem consenso. Não alterar o estado preliminar alegando validação que
não ocorreu. Congelar o gabarito e os materiais antes de coletar dados científicos.

C02 exige atenção à distinção entre Factory Method GoF e uma função que apenas
centraliza um switch de construção. A oportunidade consiste em delegar a criação
do Registro às subclasses de Unidade, preservando o processamento compartilhado.
Uma sugestão com o nome correto e uma explicação incompatível não é plenamente
adequada. C03/C04 admitem melhorias locais, mas não uma necessidade de novo GoF
justificada pelo escopo disponível. Não criar requisitos futuros para justificar
um padrão nos controles.

## Formulário

Após consolidar uma coleta real, copiar o formulário pendente para
`analise/reais/avaliacoes_humanas.csv`. Manter o ID intacto; preencher uma linha por
resposta, sem duplicatas. O arquivo representa uma anotação final ou adjudicada;
para avaliação independente, manter planilhas separadas dos avaliadores e importar
apenas a decisão consolidada. A ferramenta não presume consenso nem o cria.

| Campo | Preenchimento |
| --- | --- |
| `avaliador` | Identificador do responsável pela anotação/adjudicação |
| `oportunidade` | `sim`, `nao` ou `inconclusivo`, conforme a resposta do modelo |
| `padrao` | Nome do padrão recomendado; `nenhum` se `nao`; `inconclusivo` se inconclusivo |
| `local_correto` | `sim`, `nao` ou `nao_se_aplica`, julgado frente ao gabarito |
| `justificativa_nota` | `0`: incoerente/ausente; `1`: parcial/genérica; `2`: coerente e específica |
| `observacoes` | Evidência textual, divergências, alternativas ou recomendações múltiplas |

Transcrever a decisão e o padrão recomendados pelo modelo; não preencher esses
campos com a resposta que o avaliador considera ideal. Para controles respondidos
com “nenhum”, a localização pode ser `nao_se_aplica`, e a justificativa avalia se
a ausência de necessidade foi sustentada pelo código. Omissões e contradições
que impeçam identificar uma recomendação principal devem ser marcadas como
inconclusivas e explicadas. Não inferir acerto pela mera menção a um padrão.

A comparação automática normaliza apenas caixa, espaços e acentos do nome
transcrito. Use os nomes canônicos `Strategy` e `Factory Method`; sinônimos e
alternativas exigem discussão humana, não pontuação automática. `padrao_coincide`
significa coincidência com o rótulo preliminar, não adequação integral da resposta.

Para o artigo, a decisão/padrão podem ser anotados em todas as repetições. Se for
mantido o protocolo de avaliar local/justificativa apenas na primeira repetição,
adapte e congele o formulário antes da coleta: este piloto exige os seis campos
humanos completos para marcar uma linha como avaliada. O piloto não implementa
maioria por repetição nem métricas inferenciais. Não atribua zeros a dados ainda
não avaliados e mantenha falhas de API separadas de recomendações conceituais.

## Revisão da extensão C05–C24

A versão preliminar 2 substitui as propostas anteriores da extensão por problemas distintos. Cada entrada existe também em `C05.json` a `C24.json`, com status `PENDENTE_VALIDACAO_HUMANA`. O arquivo `extensao_preliminar.json` continua sendo o agregado lido pela consolidação; mudanças de conteúdo precisam atualizar o individual e o agregado, cuja igualdade é verificada pelos testes. O piloto em `preliminar.json` permanece intacto. Consulte `../REVISAO_CENARIOS.md` para a tabela completa, exceções de tamanho e pontos de atenção por cenário.
