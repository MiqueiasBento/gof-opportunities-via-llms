# Versão final do estudo — 09/12/2026

O experimento completo contém **24 cenários Java e 288 respostas reais**. Os resultados de decisão/padrão abrangem as três repetições; localização e justificativa têm **96 avaliações humanas**, restritas à primeira repetição. Os 22 casos complementares foram conferidos, preservando as seis abstenções e a aceitação condicional de Proxy/C16.

- [Artigo ACM revisado, PDF e compilação](artigo/README.md).
- [Acompanhamento das correções do professor](artigo/documentacao/correcoes-finais-acompanhamento.md).
- [Pacote de fontes para Overleaf](entrega/artigo_overleaf_2026-12-09.zip).
- [Análise completa por RQ](analise/completa_288_2026-12-08/RELATORIO_288_RQs.md), com CSVs e figuras PDF/SVG/PNG.
- [Avaliações humanas consolidadas](analise/avaliacao_final/avaliacao_humana.csv) e [conferência das repetições 2/3](analise/avaliacao_final/revisao_repeticoes_2_3.csv).

## Reprodução local sem chamadas às APIs

```bash
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements_analise.txt
python3 -m unittest discover -s tests -v
python3 consolidar_avaliacao_final.py --verificar
python3 analisar_experimento_completo.py --saida analise/reproducao_288
```

Use uma pasta de análise nova/vazia. O último comando audita os registros locais e bloqueia chamadas pelo adaptador de API; não executa coleta. Para compilar o artigo, consulte `artigo/README.md`. Os exemplos históricos de coleta abaixo são documentação do desenvolvimento e **não são necessários para reproduzir esta análise**. A revisão foi assistida e não teve dupla avaliação independente, conforme as limitações documentadas no artigo.

## Histórico do desenvolvimento e instruções originais

> **Atualização em 04/12/2026:** a equipe confirmou nesta conversa a aprovação humana de todos os cenários. Os estados anteriores abaixo são históricos. A versão aprovada e os parâmetros estão registrados em `analise/CONGELAMENTO_2026-12-04.json` (caminho a partir da raiz do repositório). O gabarito original do piloto foi preservado; sua aprovação está registrada no acompanhamento.

# Piloto: identificação de oportunidades GoF por LLMs

Artefato experimental para avaliar recomendações em Java, sem implementar refatorações.
Quatro cenários × dois modelos × dois prompts × uma repetição = **16 respostas**;
com três repetições, **48 respostas**. O gabarito é preliminar e exige validação humana
antes da coleta usada no artigo. Nenhuma resposta real acompanha a implementação inicial.

## Estrutura

```text
cenarios/                 C01.java a C04.java, autocontidos
gabarito/preliminar.json   problema, padrão, local, aplicabilidade e hash do código
gabarito/README.md         critérios de validação e avaliação
prompts/                  P1.txt, P2.txt e contextos.json
respostas/reais/           coleta real; inicialmente vazia
respostas/testes/          simulações explícitas de infraestrutura
analise/reais/             consolidação e formulário humano, após coleta
analise/testes/            consolidação não científica das simulações
coletar.py                clientes REST, persistência e retomada
consolidar.py             comparação dependente de anotação humana
validar_java.sh           compilação isolada e execução dos quatro exemplos
tests/test_pipeline.py    testes sem rede, com fixtures temporárias
```

C01 contém uma oportunidade de Strategy; C02, de Factory Method. C03 e C04 são
controles. Esses rótulos ficam fora dos prompts e do código enviado às APIs.
P1 fornece apenas a tarefa e o código; P2 acrescenta o contexto de uso/manutenção.
Os contextos dos controles descrevem o programa sem antecipar a conclusão esperada.
Os dois prompts permitem responder “nenhum” ou “inconclusivo”, pedem uma única
recomendação principal e proíbem implementar a refatoração.

## Ambiente Linux

Requisitos: Python 3.10+ e JDK 11+ (`python3`, `javac` e `java` no PATH).
Em Debian/Ubuntu, se necessário:

```bash
sudo apt-get install python3 python3-venv default-jdk
cd '/caminho/para/LLMs e aplicação de padrões (TF)/repositorio'
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

O requirements.txt documenta que não há bibliotecas externas. O coletor usa
`urllib` da biblioteca padrão para chamar as APIs REST; não depende de SDKs.
O ambiente virtual é opcional. Os comandos abaixo também funcionam com `python3`.

## Validar sem chaves e sem rede

```bash
bash validar_java.sh
python -m unittest discover -s tests -v
python coletar.py --simular --repeticoes 1
python coletar.py --simular --repeticoes 3
python consolidar.py --entrada respostas/testes
```

As respostas simuladas contêm exclusivamente um marcador de infraestrutura,
sem recomendação de padrão. O modo `test_infrastructure` aparece nos JSON e CSV;
essas respostas são gravadas em `respostas/testes/`. A análise fica em
`analise/testes/`, sem classificação científica. Os testes unitários usam
diretórios temporários, inclusive para exercitar o fluxo de anotação humana com
fixtures fictícias. Não contabilize nenhum desses dados nos resultados do artigo.

Para inspecionar exatamente o que seria enviado, sem acessar a rede, ler chaves
ou criar registros:

```bash
python coletar.py --cenario C01 --modelo gemini --prompt P2 --dry-run
```

## Configurar as chaves e coletar

As credenciais são lidas **somente das variáveis de ambiente** `GEMINI_API_KEY`
e `GROQ_API_KEY`. Arquivos `.env` não são carregados. Não inclua chaves nos
argumentos, no código, nos prompts ou nos arquivos versionados.
Para digitá-las sem eco nem armazená-las no histórico, em Bash:

```bash
read -rsp 'Gemini API key: ' GEMINI_API_KEY
export GEMINI_API_KEY
echo
read -rsp 'Groq API key: ' GROQ_API_KEY
export GROQ_API_KEY
echo
```

Uma célula independente (exige apenas a chave do provedor selecionado):

```bash
python coletar.py --cenario C01 --modelo gemini --prompt P1 --repeticao 1
python coletar.py --cenario C02 --modelo groq --prompt P2 --repeticao 1
```

Coleta inicial e ampliação:

```bash
python coletar.py --repeticoes 1
python coletar.py --repeticoes 3
```

O segundo comando acrescenta as repetições 2 e 3 e pula respostas já registradas.
Também é possível selecionar vários valores, por exemplo
`--cenario C03 C04 --modelo gemini groq --prompt P1 P2`.
Cada chamada contém uma única mensagem, sem histórico de outras execuções,
sem gabarito e sem ferramentas de geração de código.

## Parâmetros e registro

| Configuração | Padrão |
| --- | --- |
| Gemini | `gemini-3.8-flash`, Gemini Developer API |
| GroqCloud | `openai/gpt-oss-20b` |
| Temperatura | `0.2`, configurável com `--temperatura` |
| Limite de saída | `4096`, configurável com `--max-tokens` |
| Gemini thinkingLevel | `low`, configurável com `--thinking-level` |
| Groq reasoning_effort | `low`, configurável com `--reasoning-effort` |
| Tentativas HTTP por execução de célula | `3`, configurável com `--tentativas` |
| Timeout de rede | `120` segundos, configurável com `--timeout` |
| Intervalo entre células reais | `2` segundos, configurável com `--intervalo` |
| Embaralhamento das células | seed `20261124`, configurável com `--ordem-seed` |

Os controles de raciocínio dos provedores não são equivalentes. O limite de saída
pode incluir tokens de raciocínio; confira truncamentos antes de avaliar.
Não há garantia de determinismo nem seed de geração comum entre as APIs.
O embaralhamento é reprodutível para a mesma seleção de células; ampliar o conjunto
muda a ordem, mas preserva a identidade das células existentes.

Cada célula tem um JSON em `respostas/<modo>/registros/<id>.json`, persistido antes
e depois da chamada. Ele inclui cenário, provedor/modelo solicitado e retornado,
prompt integral, contexto, corpo da requisição sem credenciais, parâmetros,
repetição, hashes, versão do protocolo, hash do coletor, versão de Python,
horários UTC, duração, tentativas, erros, motivo de término e corpo HTTP bruto.
O texto final do modelo fica em `raw_response`; o envelope completo de cada
tentativa fica em `attempts[].raw_http_body`. Não se interpreta a recomendação
durante a coleta. Se uma chave for ecoada pelo provedor, somente ela é removida.

`resultados.json` e `resultados.csv` são consolidações operacionais reconstruíveis
dos registros. O CSV contém uma linha por célula, resposta bruta, parâmetros e
histórico resumido de erros; os envelopes completos ficam nos JSON.
Horários usam UTC explícito, independentemente do fuso da máquina.

## Retomada e erros

A identidade SHA-256 inclui código, prompt renderizado, modelo, parâmetros,
modo e repetição. Mudanças nesses fatores criam novas células. Use outra pasta
com `--saida respostas/rodada_02` para uma rodada independente; não reúna
configurações diferentes como se fossem repetições do mesmo tratamento.

Reexecutar o mesmo comando não sobrescreve respostas concluídas. Erros HTTP
408, 429, 500, 502, 503 e 504 recebem novas tentativas, respeitando `Retry-After`
(segundos ou data HTTP), ou espera exponencial de 2, 4, … segundos, limitada a 60
quando não há indicação do servidor. Erros e tentativas anteriores são preservados.
Falhas HTTP persistentes podem ser retomadas pelo mesmo comando depois de resolver
a causa. Não há troca automática de modelo, parâmetros ou prompt.

Timeouts e falhas de transporte têm estado `uncertain`; interrupções podem deixar
`running`. Ambos são pulados na retomada normal. Após verificar o registro, use
`--retry-uncertain` para autorizar nova chamada dessas células. Não é possível
garantir execução única no servidor quando a conexão cai após o envio: a chamada
anterior pode ter sido processada/cobrada, mesmo sem resposta local.

Respostas HTTP 2xx vazias, bloqueadas, inválidas ou truncadas são preservadas e não
são amostradas novamente automaticamente. A consolidação sinaliza revisão das
falhas. Não substitua respostas desfavoráveis por outras nem trate falhas de API
como erros conceituais do modelo. Um bloqueio de arquivo impede duas coletas
simultâneas na mesma pasta; pastas diferentes são rodadas independentes.

O processo retorna 0 para execução sem pendências novas, 1 para falhas de coleta,
2 para erro de configuração e 130 para interrupção. Ao retomar, consulte também
os estados persistidos: uma resposta terminal já existente é apenas pulada.

## Consolidar e avaliar

Após a coleta real:

```bash
python consolidar.py
cp analise/reais/avaliacao_pendente.csv analise/reais/avaliacoes_humanas.csv
# Preencher avaliacoes_humanas.csv conforme gabarito/README.md.
python consolidar.py --avaliacoes analise/reais/avaliacoes_humanas.csv
```

O primeiro comando gera `consolidado.json`, `consolidado.csv` e um formulário
com campos humanos vazios. A comparação lado a lado inclui resposta, padrão,
local e justificativa esperados. Nenhuma palavra na resposta é usada para inferir
automaticamente a classificação. Apenas linhas humanas completas permitem
calcular `decisao_correta` e `padrao_coincide`. Local e justificativa são julgados
por pessoas. “Inconclusivo” mantém os dois campos comparativos nulos.
Linhas incompletas permanecem pendentes; IDs duplicados/desconhecidos e campos
inconsistentes são rejeitados. O formulário gerado é renovado a cada consolidação;
preencha uma cópia com outro nome para preservar o trabalho humano.

O hash do código no gabarito precisa coincidir com o código coletado. Se revisar
um cenário, revise o gabarito e seu `code_sha256` antes de congelar a nova versão.
Use `sha256sum cenarios/C01.java` para obter o hash. O hash e o estado do gabarito
utilizado também ficam registrados na análise. O script não calcula métricas
científicas ou maioria por repetição antes da avaliação: as contagens geradas
indicam apenas o estado operacional da avaliação.

## Protocolo do piloto e limites

Antes da coleta do artigo, revisar independentemente os quatro cenários, resolver
divergências sobre o gabarito e congelar fontes, contextos, prompts e parâmetros
em um commit. O código não afirma que essa validação já ocorreu. Registrar a
versão congelada junto ao artigo. O coletor jamais lê o diretório `gabarito/`.

P2 adiciona informações verdadeiras sobre a manutenção dos casos positivos;
portanto mede o efeito de fornecer contexto, e não apenas uma mudança de redação.
Os quatro casos sintéticos e as repetições não permitem generalização para
sistemas reais. Respostas repetidas não constituem novos cenários independentes.
O gabarito é uma hipótese revisável e a coincidência do nome de um padrão não
substitui a avaliação de aplicabilidade, localização e justificativa.

APIs e disponibilidade podem mudar. Confira `returned_model` e o envelope antes
de incluir cada resposta na análise; aliases podem mudar de versão. Se o modelo
solicitado estiver indisponível ou houver redirecionamento, registre a ocorrência
e revise o protocolo, sem substituir silenciosamente o modelo.

Referências de integração: [Gemini generateContent](https://ai.google.dev/api/generate-content),
[controle de raciocínio Gemini](https://ai.google.dev/gemini-api/docs/thinking),
[API Groq](https://console.groq.com/docs/api-reference),
[modelos Groq](https://console.groq.com/docs/models) e
[rate limits Groq](https://console.groq.com/docs/rate-limits).
Os valores suportados devem ser confirmados novamente quando a coleta real for executada.

## Migração do Gemini em 25/11/2026

Após oito erros HTTP 404 informando indisponibilidade do Gemini 2.5 Flash para novos usuários, o modelo foi alterado para `gemini-3.8-flash`. O parâmetro `thinkingBudget=1024` foi substituído por `thinkingLevel=low`. Os registros antigos foram preservados; o modelo e os parâmetros novos produzem IDs distintos. As respostas Groq existentes continuam reutilizáveis na retomada. Esta mudança deve constar do protocolo do artigo. Testes reais de disponibilidade ficam em `respostas/disponibilidade/`, fora dos registros experimentais.

## Ampliação para 24 cenários (03/12/2026)

Leia [o inventário e o procedimento de conclusão](analise/INVENTARIO_2026-12-03.md). A extensão C05–C24 e seus gabaritos ainda aguardam revisão humana e congelamento; nenhuma chamada real deve ser iniciada antes disso. A coleta preserva as respostas anteriores e, após a revisão, `python3 coletar.py --repeticoes 3` cobre a matriz completa. `python3 extrair.py` extrai campos declarados pelo modelo para revisão manual.

## Cenários preparados para revisão humana

A extensão C05–C24 foi reescrita para variar os problemas de design. Consulte [REVISAO_CENARIOS.md](REVISAO_CENARIOS.md) antes da rodada de revisão. Os 24 cenários compilaram e executaram localmente e 23 testes passaram. Os novos gabaritos permanecem `PENDENTE_VALIDACAO_HUMANA`; os controles C19–C24 têm 40–48 linhas, exceção justificada no relatório. Não iniciar coleta antes da revisão e do congelamento.

## Retomada após limites de API (04/12/2026)

O coletor passou a respeitar `google.rpc.RetryInfo.retryDelay` no corpo JSON,
interromper chamadas de um provedor após cota diária esgotada e espaçar chamadas
Gemini em pelo menos 13 segundos (`--intervalo-gemini`). Essas mudanças são
operacionais; os prompts, cenários, modelos e parâmetros de geração congelados
permanecem os mesmos. `--lote-coleta` registra a rodada em cada nova tentativa.

Para retomar células incertas, `--retry-uncertain` implica nova chamada mesmo
quando não se sabe se a anterior foi processada remotamente; o histórico é
preservado. Chaves são lidas do ambiente; após mudar o `.env`, exporte novamente
os valores para substituir os antigos.

`python3 retomar_coleta.py --lote IDENTIFICADOR_UNICO` executa primeiro Groq e
consolida em `analise/reais/groq/`, depois Gemini e consolida em
`analise/reais/gemini/`. O progresso e a situação final ficam em
`analise/RETOMADA_IDENTIFICADOR_UNICO.json`. O término é anunciado no log com
`RETOMADA FINALIZADA: concluida` ou `encerrada_com_pendencias`. Esgotar a nova
cota diária encerra a etapa Gemini com pendências, sem tentar as demais células.
A extração e a consolidação não substituem a avaliação humana das respostas.

Para projetos adicionais autorizados pela equipe, carregue as respectivas chaves
em variáveis de ambiente distintas e execute, por exemplo:
`python3 retomar_projetos.py --lote IDENTIFICADOR_UNICO --chaves-env GEMINI_PROJETO_1 GEMINI_PROJETO_2`.
Os argumentos são nomes de variáveis, nunca as chaves. Cada projeto recebe um lote
próprio e usa a retomada normal; cota diária esgotada suspende aquele lote. O
andamento conjunto fica em `analise/PROJETOS_IDENTIFICADOR_UNICO.json`. O uso de
projetos diferentes deve constar da descrição da coleta no artigo.

## Avaliação após a coleta concluída

As 288 células atuais foram auditadas e preparadas em
[`analise/avaliacao_final/`](analise/avaliacao_final/). Consulte
[`LEIA_ME_AVALIACAO.md`](analise/avaliacao_final/LEIA_ME_AVALIACAO.md) para distribuir
os três blocos de 32 respostas da repetição 1. O
[`RELATORIO_PRELIMINAR.md`](analise/avaliacao_final/RELATORIO_PRELIMINAR.md) documenta
métricas automáticas, denominadores, alternativas condicionais e casos de revisão.

Reprodução local, sem APIs: `python3 preparar_avaliacao.py`. Os formulários humanos
começam vazios e não são sobrescritos depois de preenchidos. A auditoria mantém
hashes dos arquivos originais e usa somente as 288 células atuais; os oito erros
históricos do Gemini 2.5 ficam fora dos resultados. Notas de justificativa e
julgamentos de localização continuam dependentes de avaliação humana.

Para iniciar a revisão pela equipe, use o
[guia rápido da avaliação humana](analise/avaliacao_final/GUIA_RAPIDO_AVALIACAO.md),
que reúne o passo a passo, a rubrica, a divisão das planilhas e os links dos resultados.
