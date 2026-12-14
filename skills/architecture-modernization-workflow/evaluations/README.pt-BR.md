# Verificação sintética de modernização

Execute `python3 -m unittest discover -s skills/architecture-modernization-workflow/evaluations -p 'test_*.py'`.
Os testes montam entradas de planejamento com produtores reais de grafo e
métricas das referências Java e Go #27 e contratos #44/#45. Verificam designs
equivalentes e #41, entrada independente sem alvo, escopo/hash/requisitos
incompatíveis, restrições de negócio ausentes ou conflitantes mesmo com
aprovação de execução, candidatos bloqueados, JSON
inválido e ausência de autorização de execução/baseline. O avaliador não
executa código alvo.

O script exclusivo de revisão `reviewer/verify_synthetic.py` exige opções
explícitas e usa apenas arquivos fixos de referência em cópias temporárias.
Para Java, executa a suíte funcional inalterada e a evidência ArchUnit legada
esperada, faz uma pequena refatoração que preserva comportamento e executa os
mesmos testes funcionais e regra ArchUnit separada que passa. Regressões
funcionais e arquiteturais deliberadas devem falhar com os diagnósticos
esperados. Identidades de fonte/teste, métricas léxicas e versões reais são
registradas.

Para Go, executa a suíte funcional inalterada antes e depois de uma pequena
refatoração, compara o achado inicial com
`reviewer/go-baseline-expectation.json`, captura um baseline temporário
somente com `--review-baseline`, verifica resolução, bloqueia nova violação e
mantém evidência desconhecida como incompleta. Também introduz uma regressão
funcional deliberada. Uma opção não autentica aprovação humana; nenhum baseline
de projeto real é criado ou flexibilizado.

Java exige Java 17/Maven aprovados e dependências provisionadas. Go desativa
downloads de dependências e toolchain. Todo código executado é sintético e
temporário. Não inclua `reviewer/` em futuras entradas de benchmark visíveis
a agentes; um checkout completo pode expor a solução. Os testes não
demonstram eficácia de modelos.
