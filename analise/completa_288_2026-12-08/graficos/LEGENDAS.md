# Legendas para as figuras

Todas as figuras estão em PDF/SVG vetoriais e PNG a 300 dpi. Nenhuma barra representa cenários independentes quando agrega repetições. Sem intervalos de confiança ou testes inferenciais.

1. **Matrizes de confusão.** Decisão sobre oportunidade por modelo e prompt, agregando três repetições: 48 respostas positivas e 24 controles por condição. Inconclusivos preservados como terceira coluna.
2. **Precisão, recall e F1.** Métricas da classe positiva sobre as três repetições. Abstenções positivas permanecem fora da coluna negativa, mas entram no denominador do recall e do F1 principal; precisão considera apenas recomendações positivas.
3. **Famílias.** Acerto de decisão, coincidência estrita e adequação com alternativas humanas aceitas; quatro cenários positivos por padrão (12 respostas por condição), oito controles (24). Nos controles, padrão correto significa nenhum. As três alternativas Proxy aceitas afetam Gemini/P1 em Decorator.
4. **Consistência.** Número de cenários com três decisões/rótulos idênticos, por modelo e prompt (24 por condição). Consistência não é correção.
5. **Transições de decisão.** P1 nas linhas e P2 nas colunas; 72 pares por modelo, correspondentes a 24 cenários em três repetições. A análise preserva inconclusivos.
6. **Justificativas humanas.** Notas atribuídas exclusivamente às 96 respostas da primeira repetição. Não extrapolar às outras 192 respostas. Números nas barras são contagens, 24 por condição.
7. **Padrão por cenário.** Quantidade de rótulos estritamente coincidentes em três respostas por combinação. Proxy permanece divergente de Decorator; nos controles, nenhum é a referência.
