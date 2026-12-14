# Harness de avaliação de skills

[English](README.md)

Modo: Assess. Este MVP offline exporta tarefas sintéticas delimitadas e pontua
resultados externos revisados por uma pessoa. Não executa modelos, não é um
runtime de agentes, não impõe isolamento e não comprova eficácia de modelos.
A plataforma hospedeira controla modelos, orquestração, permissões, isolamento
e segurança ([estratégia #52](https://github.com/audisionunes/architecture-engineering-kit/issues/52),
[requisito de segurança #53](https://github.com/audisionunes/architecture-engineering-kit/issues/53)).
Não exige provedor nem serviço pago. Use dados sintéticos ou explicitamente autorizados.

## Preparar tarefas equivalentes com isolamento

Use uma revisão imutável e revisada. Mantenha `reviewer/`, o repositório
original, testes de aceitação ocultos, rótulos esperados e soluções fora do
sistema de arquivos, contexto, ferramentas e rede acessíveis ao agente. Um
checkout completo contém respostas, inclusive outros avaliadores já existentes.
A plataforma deve impor essa separação: nomes de arquivos e verificações do
exportador não impedem vazamentos, contaminação no treinamento anterior,
acesso por busca ou exfiltração. Verifique os fluxos reais de dados e não
execute código não confiável sem autorização separada e isolamento aprovado.
Os destinos devem ser diretórios novos sob um diretório privado e confiável,
fora do checkout.

```sh
python3 harnesses/skill-evaluation/export.py --case java --condition baseline --output /private/work/java-baseline
python3 harnesses/skill-evaluation/export.py --case java --condition skill-assisted --output /private/work/java-assisted
python3 harnesses/skill-evaluation/export.py --case go --condition baseline --output /private/work/go-baseline
python3 harnesses/skill-evaluation/export.py --case go-alt --condition skill-assisted --output /private/work/go-alt-assisted
```

Prepare as duas condições para cada caso. A lista fixa inclui apenas arquivos
de código necessários, texto da tarefa e, na condição assistida, a skill
existente Architecture Review. Tarefa e código têm os mesmos bytes nas duas
condições; a skill é a única orientação adicional exportada. O exportador
confere hashes SHA-256 dos arquivos contra `reviewer/inputs.json`, rejeita
destinos existentes e links simbólicos e grava `manifest.json` com os hashes
exportados. Confira o manifesto contra os bytes efetivos após transporte e
antes do acesso do agente; proteja os manifestos de entrada e revisão. Hashes
identificam conteúdo, mas não autenticam o checkout, contexto ou revisor.
`go-alt` é um caso negativo. Rótulos e justificativas ficam em
`reviewer/cases.json` e nunca são exportados. O exportador renomeia o módulo
original dessa fixture para não revelar a resposta e registra hashes dos bytes
resultantes. Testes e verificações
arquiteturais ficam fora do espaço do agente; suas identidades congeladas estão
em `reviewer/acceptance.json`. Preserve os testes originais mesmo se uma
proposta os modificar ou apagar; remover uma aresta do grafo não comprova
comportamento. A asserção ArchUnit legada espera uma violação e não é gate aprovado.

## Registrar e avaliar

O [contrato completo](contract.md) é canônico em inglês. No lado do revisor,
registre o protocolo versionado, rótulos, identidades das entradas e dos
testes congelados. Registre saídas externas, modelo, ferramentas, configurações,
permissões, revisão, repetição e identidade dos artefatos. Uma pessoa deve
avaliar cada afirmação contra evidências independentes; caminho exato ou rótulo
declarado pelo agente não comprovam correção. Registre separadamente as
observações dos testes funcionais e arquiteturais, incluindo indisponibilidade.
O scorer não executa nem autentica esses resultados. Verifique testes
protegidos e saídas efetivas antes de decidir sobre aceitação.

O exemplo é inteiramente sintético e deve permanecer do lado do revisor:

```sh
python3 harnesses/skill-evaluation/evaluate.py --input harnesses/skill-evaluation/reviewer/synthetic-example.json
python3 -m unittest discover -s harnesses/skill-evaluation -p 'test_*.py'
```

O avaliador usa o leitor limitado de políticas existente e rejeita chaves JSON
duplicadas e dados inválidos ou incompatíveis com saída 2, sem JSON parcial.
Apresenta resultados individuais, contagens, grupos comparáveis, tamanhos de
amostra, execuções ausentes/inválidas/excluídas, faixas e variância amostral
quando definida. `null` significa indisponível, não zero. Os testes sintéticos
verificam o harness; não medem desempenho de um modelo.

Precisão é VP/(VP+FP) e recall VP/(VP+FN); denominador zero produz `null`.
O revisor pode reconhecer evidência alternativa, justificando a decisão.
Uma afirmação duplicada para o mesmo achado conta uma vez como VP e depois
como FP. Afirmações desconhecidas não são FP; achados esperados sem
correspondência são FN. Execuções inválidas ou excluídas não entram nas
agregações. Compare apenas o mesmo caso e contexto de modelo, ferramentas,
configuração, permissões e revisão, após verificar a equivalência das
entradas. Igualdade de metadados não prova causalidade.

Registre fatores de confusão e não invente resultados financeiros, de
produtividade ou eficácia. A [#46](https://github.com/audisionunes/architecture-engineering-kit/issues/46)
é responsável pelo experimento de produtividade e desenho completo de quatro
condições. Os campos de tempo, tokens, intervenções, correção e regressões
devem dizer `unavailable` quando não medidos.
