# Inventário e expansão — 03/12/2026

## Estado encontrado

- Repositório Git na branch `main`, remoto `origin` configurado.
- Piloto preservado: `cenarios/C01.java` a `C04.java`, `gabarito/preliminar.json`, prompts P1/P2 e os registros originais.
- Coleta real do piloto: 24 registros JSON individuais; 16 respostas válidas (8 Gemini 3 Flash Preview e 8 GPT-OSS 20B), todas na repetição 1; 8 erros HTTP 404 do antigo Gemini 2.5 Flash. Esses erros não são respostas científicas. Existem exportações JSON/CSV operacionais.
- Coleta de teste: 48 registros simulados; pasta `respostas/testes/`. Teste de disponibilidade: pasta separada `respostas/disponibilidade/`.
- Análise anterior: `consolidar.py`, gabarito preliminar, formulário humano e consolidados já gerados. Não há validação humana do gabarito ou classificação humana concluída nos arquivos inspecionados.
- Scripts: `coletar.py`, `consolidar.py`, `validar_java.sh`; testes locais em `tests/`.

## Distribuição de cenários

| Papel | Piloto | Novos | Total |
| --- | --- | --- | --- |
| Strategy | C01 | C05–C07 | 4 |
| Factory Method | C02 | C08–C10 | 4 |
| Observer | — | C11–C14 | 4 |
| Decorator | — | C15–C18 | 4 |
| Controle | C03–C04 | C19–C24 | 8 |

Os 20 novos arquivos têm entre 50 e 55 linhas, compilam isoladamente e possuem `main`. O gabarito novo está em `gabarito/extensao_preliminar.json`; o gabarito do piloto não foi reescrito. `prompts/contextos.json` foi apenas estendido para os IDs novos; os quatro contextos anteriores permanecem iguais. Os contextos de controle são descritivos e neutros.

## Situação metodológica

Todos os 20 novos gabaritos são **propostas preliminares**. O acompanhamento em `analise/acompanhamento.csv` deixa autor e revisor vazios e validação pendente, inclusive para o piloto, pois não há confirmação humana registrada. A coleta dos novos casos não foi iniciada.

Os novos exemplos foram criados como variantes estruturais dentro de cada família. Isso facilita comparação controlada, mas reduz a independência entre cenários e pode inflar a aparente consistência das respostas. Revisores devem verificar se há diversidade suficiente de domínios e problemas antes de congelar o conjunto; cenários excessivamente semelhantes devem ser revisados. Em particular, confirmar que os casos C15–C18 justificam Decorator, em vez de apenas métodos locais de formatação, e que C11–C14 justificam dependência um-para-muitos. Os controles devem ser revisados contra oportunidades GoF não previstas.

O coletor agora aceita C01–C24 por descoberta dos arquivos, oferece execução por célula, 1 a 3 repetições, retomada por ID de conteúdo, tentativas em 429/5xx e exportação JSON/CSV. Interrupções de rede deixam estado incerto e exigem `--retry-uncertain`. O modelo atual configurado é `gemini-3-flash-preview`, junto de `openai/gpt-oss-20b`.

`extrair.py` extrai literalmente os campos rotulados de respostas válidas e sinaliza ambiguidades; não decide se recomendação, local ou justificativa estão corretos. Em teste local, as 16 respostas válidas do piloto tiveram campos extraídos e os 8 erros antigos foram segregados. A classificação científica continua humana. `consolidar.py` junta os dois gabaritos preliminares apenas em memória, verifica duplicações e hashes e preserva os dados originais.

## Portão antes da coleta real

1. Revisor independente examina os 20 casos e o gabarito sem conhecer a proposta inicial. Registrar autor, revisor, data, divergências e adjudicação. Confirmar também os quatro casos do piloto se ainda não foram validados.
2. Revisar casos ambíguos ou repetitivos, atualizar hashes e contextos correspondentes e congelar arquivos e parâmetros em commit. Registrar a versão de ambos os gabaritos.
3. Só então executar a matriz de três repetições. Não incluir os oito erros Gemini 2.5 Flash em métricas. Verificar modelos efetivamente retornados e falhas antes de anotar respostas.

## Comandos após revisão e congelamento

Na pasta `repositorio/`, com `GEMINI_API_KEY` e `GROQ_API_KEY` exportadas no ambiente:

```bash
bash validar_java.sh
python3 -m unittest discover -s tests -v
python3 coletar.py --dry-run --cenario C05 --modelo gemini --prompt P1 --repeticao 1
python3 coletar.py --repeticoes 3
python3 extrair.py
python3 consolidar.py
```

`--dry-run` apenas mostra a solicitação. A execução completa prevê 288 células; 16 válidas do piloto devem ser puladas por identidade, e 272 novas respostas válidas ainda são necessárias. As oito falhas antigas permanecem como registros históricos de outro modelo. Se optar por coletar somente a extensão primeiro: `python3 coletar.py --cenario C05 C06 C07 C08 C09 C10 C11 C12 C13 C14 C15 C16 C17 C18 C19 C20 C21 C22 C23 C24 --repeticoes 3`. Repetir o comando com os mesmos parâmetros retoma sem duplicar respostas concluídas.

Para análise humana, copiar `analise/reais/avaliacao_pendente.csv` para outro nome, preencher conforme `gabarito/README.md` e passar a cópia a `consolidar.py --avaliacoes ...`. O script atual requer campos humanos completos por resposta, inclusive local e justificativa em todas as repetições; se o protocolo mantiver avaliação desses dois campos apenas na primeira repetição, ajustar o formulário antes da análise final.
