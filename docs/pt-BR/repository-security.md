# Checklist de segurança do repositório

Ações manuais do mantenedor, não ativadas por este arquivo:

- Proteger main com PR obrigatório, CI aprovado, bloqueio de force push e exclusão. Não exigir aprovação independente enquanto houver apenas um mantenedor.
- Habilitar reportes privados, grafo de dependências, alertas Dependabot, secret scanning e push protection quando disponíveis.
- Token padrão de workflows somente leitura; impedir aprovação de PRs por Actions. Restringir actions e fixar SHAs completos revisados.
- Exigir autorização humana para ações não confiáveis e envio externo de dados. Não executar código de PR não confiável com pull_request_target.
- Usar email noreply do GitHub em commits futuros se desejado. Verificar configurações e CI antes de concluir a fundação.
- Adicionar CodeQL ou equivalente quando houver código compatível, e avaliar permissões antes de incluir scanners e OpenSSF Scorecard.
