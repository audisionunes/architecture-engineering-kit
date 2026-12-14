# Verificação sintética de design

Execute `python3 -m unittest discover -s skills/architecture-design-workflow/evaluations -p 'test_*.py'`.
A suíte valida duas propostas sintéticas, campos rastreáveis e alternativas.
Rejeita restrições ausentes, afirmações observadas sem evidência, regras
contraditórias, JSON inválido e chaves duplicadas. Verifica que designs sem
aprovação ou modificados, destinos existentes, checkouts Git e pais com link
simbólico não permitem geração. Confere arquivos fixos em diretórios
temporários. São testes estruturais, não experimentos com modelos.

A integração Go chama as CLIs existentes de análise, métricas, política e
fitness no scaffold sintético, captura explicitamente um baseline temporário
e verifica que uma dependência proibida retorna violação com evidência.
Nenhum baseline de produção é criado.

`verify_scaffolds.py --language java` gera explicitamente código sintético
confiável temporário e executa testes funcionais e ArchUnit. Depois introduz
uma falha funcional e uma dependência proibida, exigindo códigos não zero e
diagnósticos esperados. `--language go` executa os testes Go sintéticos
offline e verifica uma falha funcional deliberada. A violação de política Go
é verificada separadamente pela suíte unitária. Falhas de compilação ou
ferramenta não devem ser confundidas com falhas esperadas.

Use isolamento aprovado. Java pode exigir provisionamento aprovado de
dependências; Go executa sem downloads de dependências ou toolchain. Nenhum
projeto alvo é compilado. Os testes não autenticam aprovações externas, não
comprovam correção semântica para todas as entradas nem medem eficácia de
modelos.
