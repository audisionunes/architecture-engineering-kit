# Protocolo de avaliação sintética

Execute `python3 skills/agentic-readiness/evaluations/evaluate.py --self-test`
na raiz, offline. O autoteste chama o analisador, métricas, verificador de
modularidade e checker Go reais. Não executa código da aplicação alvo, modelo
ou rede.

Os casos estão em [cases.json](cases.json):

- Referência Java: fronteira documentada, ciclo observado e arquivo de teste
  funcional como contraevidência, sem ocultar limites léxicos.
- Referência Go: fronteira documentada, classificação de `fmt`, teste Go
  excluído e fonte de teste funcional como contraevidência.
- Entradas ausentes: não inventar artefatos, achados ou métricas; adiar.
- Entradas incompatíveis: rejeitar a divergência grafo/métricas, sem criar
  baseline supostamente verificado.
- Fixture Go conforme: o checker existente aprova a fronteira; o workflow
  comprova configuração, não proteção de branch. Manter é uma opção válida.

O script também verifica falsos positivos e negativos, ausência de
contraevidência e afirmações indevidas de desempenho medido. Relatórios oráculo
sintéticos são construídos manualmente para testar o scorer. A opção
`--predictions CAMINHO` lê um objeto JSON com todos os IDs de casos e um
relatório por caso conforme o [contrato](../references/report-contract.md),
e imprime as verificações individuais. Passar indica correspondência com
fixtures limitadas; não é pontuação de prontidão, benchmark de modelo,
autenticação de evidência ou revisão completa do texto livre. O scorer não
comprova que execução de teste, aprovação ou proveniência externa ocorreu.
