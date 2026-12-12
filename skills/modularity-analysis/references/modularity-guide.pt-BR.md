# Guia de modularidade

[English](modularity-guide.md)

Richards e Ford, *Fundamentals of Software Architecture*, segunda edição (O’Reilly, 2025), capítulo 3, seções “Modularity Versus Granularity”, “Cohesion”, “Coupling”, “Core Metrics”, “Distance from the Main Sequence” e “Connascence”. O processo de revisão e as categorias de evidência são escolhas de engenharia do AEK.

Modularidade trata do agrupamento de responsabilidades. Granularidade trata do tamanho desses agrupamentos. Mais módulos podem aumentar comunicação e coordenação; um módulo maior pode ser coeso quando suas partes mudam juntas para um mesmo propósito. Examine tarefas e evidências de mudança antes de presumir um tamanho ideal.

Ca e Ce descrevem dependências de entrada e saída. Instabilidade é a proporção de saídas observadas no acoplamento total observado. Abstração e distância da sequência principal exigem evidência de tipos indisponível na ferramenta atual. Métricas são sinais estruturais parciais, insuficientes para medir diretamente coesão, adequação ao negócio, probabilidade de defeitos ou produtividade.

Connascence descreve relações em que uma mudança em um elemento exige mudança coordenada em outro. Evidências estáticas podem revelar acordos sobre nomes, tipos, posições ou significado. Ordem, tempo, valores e identidade em execução exigem evidências adequadas ao comportamento específico. Descreva força pela dificuldade de mudança, localidade pela separação e grau pelos elementos afetados. Registre incógnitas quando a observação for insuficiente. Imports estáticos não estabelecem acoplamento dinâmico.

Em propostas novas, compare agrupamentos e contratos com requisitos explícitos, tratando diagramas como hipóteses. Em sistemas existentes, rastreie código, contratos e testes e proponha mudanças pequenas, reversíveis e que preservem comportamento. Use impactos observados e incerteza em vez de limites universais.
