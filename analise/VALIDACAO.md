# Validação local do piloto

Registro de infraestrutura em 25/11/2026. **Não contém resultados científicos.**

Ambiente observado: Linux, Python 3.12.3, javac 25.0.5.1. A compilação utilizou
`--release 11 -Xlint:all -Werror -encoding UTF-8`, separadamente para cada cenário.

| Verificação executada | Resultado observado |
| --- | --- |
| C01.java | 65 linhas; compilou e executou |
| C02.java | 87 linhas; compilou e executou |
| C03.java | 64 linhas; compilou e executou |
| C04.java | 62 linhas; compilou e executou |
| Testes unitários locais | 18 testes aprovados, sem chamadas de rede |
| Matriz simulada com uma repetição | 16 células gravadas |
| Ampliação para três repetições | 32 células acrescentadas; total 48 |
| Reexecução com três repetições | 48 células puladas; nenhuma duplicada |
| Registros após retomada | 48 IDs únicos; uma tentativa por célula |
| Exportação | 48 registros JSON e 48 linhas de dados CSV |
| Consolidação simulada | 48 registros `teste_infraestrutura_nao_avaliavel` |
| Campos de comparação científica nas simulações | Todos nulos |
| Coleta real | Não executada; pasta sem respostas reais |

Os testes exercitaram montagem das requisições REST e cabeçalhos de autenticação
com chaves fictícias, preservação de erros HTTP, rate limit, Retry-After em segundos
e data HTTP, backoff, esgotamento de tentativas, retomada, interrupção, resposta
vazia/inválida/truncada, proteção contra mistura de modos, mudanças de identidade,
ausência de gabarito no prompt, compatibilidade do hash do código e comparação
apenas após anotação humana explícita. Fixtures com anotações fictícias ficaram
em diretórios temporários removidos ao final dos testes.

As simulações persistidas estão em `respostas/testes/`; sua consolidação está em
`analise/testes/`. Elas verificam transporte simulado e persistência, não a
capacidade dos modelos de reconhecer padrões. Disponibilidade, credenciais,
cotas e respostas reais das APIs continuam sem verificação por chamada real.
O gabarito também continua preliminar, aguardando revisão humana.

Comandos reproduzíveis, a partir de `repositorio/`:

```bash
bash validar_java.sh
python3 -m unittest discover -s tests -v
python3 coletar.py --simular --repeticoes 1
python3 coletar.py --simular --repeticoes 3
python3 coletar.py --simular --repeticoes 3
python3 consolidar.py --entrada respostas/testes
```

Como a pasta já contém as simulações, repeti-las agora pula todas as células.
Para observar novamente a progressão 16 → 48 em uma pasta nova, use o mesmo
`--saida respostas/testes_nova_rodada` nos três comandos de coleta e
`--entrada respostas/testes_nova_rodada --saida analise/testes_nova_rodada`
na consolidação.
