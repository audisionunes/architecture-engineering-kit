# Matriz de avaliação de riscos

[English](risk-matrix.md)

Avalie a consequência plausível e a probabilidade no horizonte definido, considerando os controles atuais. Use os limites do projeto quando disponíveis e registre-os com a justificativa.

| Impacto | Critérios |
| --- | --- |
| Baixo | Degradação local e reversível dentro das tolerâncias de serviço e recuperação. |
| Moderado | Interrupção relevante ou perda recuperável que exige intervenção, com alcance limitado. |
| Alto | Possível violação de garantia obrigatória, perda irreversível ou interrupção generalizada. |

| Probabilidade | Critérios |
| --- | --- |
| Baixa | Exige condições incomuns ou falha de múltiplos controles independentes, com evidências. |
| Moderada | Há gatilho plausível e exposição no horizonte, com algum controle eficaz ou alcance limitado. |
| Alta | Reproduzida em condições representativas ou associada a um gatilho recorrente com controles ineficazes. |

| Impacto ↓ / Probabilidade → | Baixa | Moderada | Alta |
| --- | --- | --- | --- |
| Baixo | baixa | baixa | moderada |
| Moderado | baixa | moderada | alta |
| Alto | moderada | alta | alta |

Se faltarem evidências de impacto ou probabilidade, registre a dimensão como desconhecida e deixe a prioridade sem classificação. Indique o que resolveria a incerteza. Encaminhe uma consequência plausível de alto impacto mesmo com probabilidade desconhecida.

Registre a confiança de forma independente. Use alta para evidência direta e representativa, moderada para evidência parcial ou um mecanismo claro com lacunas relevantes, e baixa para evidência indireta ou preliminar. Reaplique a matriz após definir a mitigação e mantenha a estimativa residual como provisória até a verificação.
