# Atualização de dependências com Dependabot

## Objetivo

Manter dependências e GitHub Actions atualizados sem dispensar revisão independente. A configuração normativa está em `.github/dependabot.yml`.

## Agrupamento

- **pip:** atualizações minor/patch em um grupo e major em outro.
- **npm:** atualizações minor/patch agrupadas; cada atualização major permanece em PR individual, conforme o padrão vigente desde o PR #222.
- **GitHub Actions:** grupos equivalentes para ações.
- Cada entrada limita a cinco PRs abertos do Dependabot. A cadência permanece semanal.

Separar major de minor/patch reduz o risco de misturar mudanças potencialmente incompatíveis com atualizações rotineiras. Os grupos são por ecossistema, não misturam pacotes Python, npm e Actions.

## Porta de qualidade, revisão e integração

1. O PR do Dependabot deve executar os workflows de CI aplicáveis ao repositório.
2. Não aprovar enquanto houver check obrigatório pendente ou vermelho; investigar falhas antes de emitir veredito.
3. A revisão independente avalia changelog, breaking changes, vulnerabilidades e impacto transitivo quando aplicável.
4. A integração ocorre somente após CI verde e veredito de aprovação na HEAD exata revisada.
5. O verificador/revisor final, distinto do produtor, executa o merge manual após os portões anteriores. O produtor não integra o próprio PR.
6. Não habilitar auto-merge nem aprovação automática.

## Limite de enforcement

A regra de CI verde é um critério operacional de aprovação. A proteção administrativa da branch principal e a exigência técnica de checks no GitHub continuam desativadas/pendentes de decisão A2; este documento e o workflow de CI não substituem branch protection. Não alterar essa configuração sem autorização explícita.

## Checklist

- [ ] Atualização agrupada no ecossistema correto; major npm em PR individual.
- [ ] CI completo verde na HEAD atual do PR.
- [ ] Major revisada separadamente; breaking changes avaliadas.
- [ ] Veredito independente registrado na HEAD exata.
- [ ] Merge manual executado pelo verificador/revisor final, nunca pelo produtor.
- [ ] Auto-merge e aprovação automática desativados.
