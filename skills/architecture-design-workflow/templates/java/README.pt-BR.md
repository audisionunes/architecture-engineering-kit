# Scaffold sintético Java de títulos

[English](README.md)

Este exemplo sintético aprovado não é arquitetura de produção. Após
provisionar dependências aprovadas, execute:

~~~sh
mvn -o -B -ntp clean test
~~~

Os testes verificam comportamento funcional e regras ArchUnit reais de
direção e ciclo nas classes importadas. Falha de teste ou build bloqueia;
este exemplo não é adaptador genérico de políticas Java nem ratchet por
achado. As versões diretas de dependências e plugins são iguais às do harness
Java existente do AEK; hashes de artefatos transitivos não estão fixados.
Consulte ADR-0001 e a documentação do fluxo de design sobre limitações.
