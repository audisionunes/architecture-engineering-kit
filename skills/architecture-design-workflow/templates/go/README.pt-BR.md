# Scaffold sintético Go de títulos

[English](README.md)

Este exemplo sintético aprovado não é arquitetura de produção. Os testes
funcionais usam o toolchain Go local, sem downloads:

~~~sh
GOTOOLCHAIN=local GOPROXY=off GOSUMDB=off GOWORK=off go test ./...
~~~

Após revisar `policy.json`, use um checkout confiável do AEK para gerar o
grafo de produção schema 2 e avaliar a regra. Configure `AEK_ROOT` com esse
checkout e `DESIGN_EVIDENCE_DIR` com um diretório fora deste scaffold:

~~~sh
python3 "$AEK_ROOT/plugins/dependency-analyzer/analyzer.py" . > "$DESIGN_EVIDENCE_DIR/graph.json"
python3 "$AEK_ROOT/harnesses/architecture-policy/engine.py" --graph "$DESIGN_EVIDENCE_DIR/graph.json" --policy policy.json --date 2026-12-12
~~~

A data fixa serve apenas a esta reprodução sintética. Na aplicação real use
relógio UTC confiável. A política deve retornar 0 nesta fixture; evidência
desconhecida retorna 2 e violação retorna 1. Crie ou atualize um baseline de
fitness apenas pelo fluxo separado e explicitamente revisado do AEK. Consulte
ADR-0001 e a documentação do fluxo de design sobre limitações.
