# VTX-030 — calibração da estimativa: acompanhamento de 2026-12-15

Parcial nomeada. O aceite da VTX-030 no backlog mestre é: "estimativa
calibrada contra o prazo real do incremento 1 do med-hub, com erro de no
máximo 30%". Em 2026-12-15 esse prazo real ainda não existe, porque o
incremento não foi aceito. Este registro fecha tudo o que é fechável agora —
método, estimativa congelada, janela exata e conferência automatizada — e
nomeia o que falta, sem fabricar calibração.

## Fatos conferidos na main `29cbfa93` (reverificados na main `22dc58ce` na revisão)

- Estimativa registrada em `knowledge/gestao/estimativas.md` §3 (05/12/2026):
  16 dias corridos (P85) após o A2 da VTX-197, faixa otimista de 4 a 16 dias.
- A2 da VTX-197 respondido em 2026-12-11 (`aprovacao.respondido_em` no
  diário `backlog/2026-12-11.yaml`; evidência
  `docs/decisoes/2026-12-11-decisoes-samuel.md`).
- Repositório do piloto gerado por bootstrap em 2026-12-12 com CI verde
  (diário `backlog/2026-12-12.yaml`, VTX-197).
- Histórias do incremento em 2026-12-15: VTX-245 (HU-01) `em andamento`,
  VTX-246 (HU-04) `a fazer`, VTX-247 (HU-02) `a fazer`. Nenhum aceite de
  incremento nem retrospectiva do incremento registrados.

## Conferência reproduzível

`python scripts/calibracao_estimativa.py --hoje 2026-12-15` devolve:

```json
{
  "estimado_dias": 16,
  "inicio_a2": "2026-12-11",
  "data_prevista": "2026-12-27",
  "janela_calibrada": {
    "dias_reais": [13, 22],
    "aceite_entre": ["2026-12-24", "2027-01-02"]
  },
  "dias_decorridos": 4,
  "aceite": null,
  "dias_reais": null,
  "erro": null,
  "status": "pendente",
  "historias_incremento": {
    "VTX-245": "em andamento",
    "VTX-246": "a fazer",
    "VTX-247": "a fazer"
  },
  "incremento_aceito": false
}
```

A janela é a consequência exata da regra erro = |real − estimado| ÷ real
≤ 30% com estimado = 16: 16/1,3 ≤ real ≤ 16/0,7, ou seja, real de 13 a 22
dias e aceite entre 2026-12-24 e 2027-01-02. O script falha fechado sem
`respondido_em`, com datas inválidas ou aceite no futuro, e não infere
aceite da conclusão de história: o aceite é o registro da retrospectiva.
Se em 2027-01-03 ainda não houver aceite, o estado é `vencida_sem_aceite`
(23 dias decorridos; erro mínimo 7/23 ≈ 30,4% > 30%).

## O que falta para concluir (bloqueio nomeado)

1. Aceite do incremento 1 do med-hub: VTX-245, VTX-246 e VTX-247
   concluídas, e2e da jornada cadastro → aceite → perfil e relatório de QA.
2. Retrospectiva do incremento registrando prazo real e erro, conferidos
   com `python scripts/calibracao_estimativa.py --aceite AAAA-MM-DD`.
3. Com erro ≤ 30%: VTX-030 fecha como concluída com essa evidência. Com
   erro > 30%: a retrospectiva registra qual fator errou (fração de dias
   ativos, latência de revisão ou classe de referência) e ajusta
   `knowledge/gestao/estimativas.md` §2.1; a estimativa não é tratada como
   calibrada.

Até o item 1, a VTX-030 fica `aguardando` no mestre e no diário. A
estimativa de 16 dias permanece congelada: reestimar durante a execução
destruiria a conferência. Sem custo, deploy, segredo, dado pessoal ou A2
neste pacote.
