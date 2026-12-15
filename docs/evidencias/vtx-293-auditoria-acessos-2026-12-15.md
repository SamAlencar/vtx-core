# VTX-293 — auditoria de uso de acessos

Data: 15/12/2026

## Escopo

Incremento documental e de contrato de teste para transformar o registro mínimo existente em procedimento verificável. O trabalho é somente leitura e não consulta contas, permissões, sessões, logs reais ou credenciais.

## Entregas

- Expandido o documento de auditoria com eventos cobertos, campos mínimos, rotina mensal, critérios de avaliação, tratamento de lacunas e checklist.
- Definida minimização: identidade funcional/opaca, referências não secretas, timestamps UTC, finalidade, decisão e resultado.
- Proibida a cópia de credenciais, dados pessoais, logs brutos, IPs, conteúdo de requisições e URLs privadas para o repositório público.
- Registrados limites: consulta somente leitura; nenhuma alteração de acesso; mudanças continuam sujeitas a A2.
- Incluído exemplo JSON inteiramente sintético.
- Criado teste de contrato documental em tests/test_auditoria_acessos.py.

## Checklist

- [x] Escopo limitado a VTX-293; sem arquivos do catálogo/VTX-300.
- [x] Sem arquivos ou alterações da F13/VTX-148.
- [x] Sem tocar VTX-302, inclusive B-01 a B-03.
- [x] Sem credenciais, segredos, dados pessoais, contas reais ou logs reais.
- [x] Sem A2, custo, deploy, publicação ou alteração administrativa.
- [x] Sem alteração manual do ROADMAP.
- [ ] Testes locais — não executados nesta sessão; validação integral aguardada no CI.
- [x] CI integral verde na HEAD final exata (18/18 jobs); execução conferida após a atualização do contrato documental.
- [x] Revisão independente registrada na HEAD final exata.

## Limites e pendências

O procedimento define como registrar e revisar eventos, mas não implementa coleta automática, integração com provedores, retenção técnica, alertas ou revogação. A auditoria efetiva de permissões e logs de qualquer conta permanece fora deste incremento e exige fonte autorizada e escopo próprio. O diário de 2026-12-15 não foi alterado neste PR para manter a mudança disjunta dos PRs concorrentes VTX-300 (#375) e F13/VTX-148 (#378); atualizar após a consolidação dessas frentes. A VTX-293 permanece parcial: este incremento entrega procedimento e contrato documental, sem alegar coleta operacional ou auditoria efetiva de contas. Integração realizada pelo revisor/verificador após CI verde e veredito na HEAD exata.
