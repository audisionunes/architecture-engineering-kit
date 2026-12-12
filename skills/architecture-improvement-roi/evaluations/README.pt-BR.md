# Verificação sintética

Execute `python3 -m unittest discover -s skills/architecture-improvement-roi/evaluations -p 'test_*.py'`
na raiz. Os testes chamam o analisador, produtor de métricas e verificador de
modularidade reais nas aplicações Java e Go, e constroem relatórios que atendem
ao contrato de prontidão existente. Julgamentos em
[task-evidence.md](fixtures/task-evidence.md) são entradas hipotéticas, não
frequências, custos, aprovações ou produtividade observados.

As verificações cobrem candidato pequeno com estimativas altas versus custo
alto e baixa confiança, empates e sensibilidade, frequência/esforço
desconhecidos, vetos de segurança e negócio, dependências pendentes ou
desconhecidas, evidência ausente ou incompatível, reversibilidade, ausência
de candidatos, contextos e convenções diferentes, entrada inválida ou duplicada,
determinismo e limite de saída. Verificam algoritmo e contrato; não avaliam
modelo nem comprovam benefício de candidato real.

`example_input.py` emite entrada com os mesmos produtores reais e
julgamentos sintéticos. As marcações de proveniência e comparabilidade são
premissas do cenário, não autenticação. O [contrato](../references/contract.md)
descreve entradas manuais e saída.
