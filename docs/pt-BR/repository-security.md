# Checklist de segurança do repositório

Ações manuais do mantenedor, não ativadas por este arquivo:

- Proteger main com PR obrigatório, CI aprovado, bloqueio de force push e exclusão. Não exigir aprovação independente enquanto houver apenas um mantenedor.
- Habilitar reportes privados, grafo de dependências, alertas Dependabot, secret scanning e push protection quando disponíveis.
- Token padrão de workflows somente leitura; impedir aprovação de PRs por Actions. Restringir actions e fixar SHAs completos revisados.
- Exigir autorização humana para ações não confiáveis e envio externo de dados. Não executar código de PR não confiável com pull_request_target.
- Usar email noreply do GitHub em commits futuros se desejado. Verificar configurações e CI antes de concluir a fundação.
- Adicionar CodeQL ou equivalente quando houver código compatível.

## Automação de segurança

| Verificação | Execução | Cobertura |
| --- | --- | --- |
| Detecção de segredos | PRs e pushes para `main` | O Gitleaks verifica o histórico Git acessível com valores mascarados e regras padrão. |
| Dependency Review | PRs para `main` | O grafo de dependências do GitHub indica novas vulnerabilidades conhecidas. Severidade moderada ou superior reprova a verificação. |
| Auditoria de workflows | PRs e pushes para `main` | O zizmor audita os workflows offline. As verificações que exigem a API do GitHub são omitidas. |
| OpenSSF Scorecard | Pushes para `main`, semanalmente e execução manual em `main` | Avaliação informativa do repositório. Consulte o log da execução. |

Cada workflow concede somente `contents: read`. Os workflows de PR usam runners hospedados pelo GitHub e o evento `pull_request`. O checkout descarta as credenciais. O Dependency Review usa o token nativo e o resumo do job. O Scorecard usa o token nativo para leituras da API do GitHub e dispensa PAT, OIDC e envio de SARIF. As verificações funcionam em repositórios públicos sem serviços pagos.

### Política de Actions e atualizações

Mantenha a exigência de SHAs completos. Com as actions oficiais do GitHub permitidas, dispense entradas na lista de permissões. Se outra política bloquear essas actions, permita apenas `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1` e `actions/dependency-review-action@bbc44d14a204704ccc493733616cd1e93a0321ec` em **Settings → Actions → General**. Ambas usam a licença MIT. Mantenha o grafo de dependências habilitado e aprove execuções de PRs externos conforme a política do repositório.

Os workflows baixam artefatos Linux x86-64 versionados e verificam o SHA-256 antes de extraí-los. As versões revisadas são [Gitleaks 8.30.1 (MIT)](https://github.com/gitleaks/gitleaks/releases/tag/v8.30.1), [zizmor 1.33.1 (MIT)](https://github.com/zizmorcore/zizmor/releases/tag/v1.33.1) e [Scorecard 5.7.0 (Apache-2.0)](https://github.com/ossf/scorecard/releases/tag/v5.7.0). Ao atualizar, revise a versão de origem, o código executado pela action e suas permissões. Atualize as versões e os hashes verificados em conjunto.

### Verificação local

Na raiz do repositório, instale as versões revisadas das CLIs para sua plataforma e execute:

```bash
python3 scripts/check_gitleaks.py "$(command -v gitleaks)"
gitleaks git --redact .
zizmor --offline --no-config .github/workflows
scorecard --repo=https://github.com/audisionunes/architecture-engineering-kit --show-details
```

O teste do Gitleaks verifica uma entrada limpa e gera um token fictício do GitHub em um diretório temporário. No CI, a verificação também desconsidera a configuração e as exceções locais do Gitleaks. A cobertura se limita aos commits alcançáveis pelo checkout e às regras disponíveis. O Dependency Review depende do CI do GitHub e cobre dependências que o GitHub consegue identificar e associar a avisos. O Scorecard avalia o estado do repositório publicado no GitHub. Dados restritos na API e limites de requisições podem afetar os resultados.
