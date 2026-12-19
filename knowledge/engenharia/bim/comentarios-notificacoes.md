# Comentários no modelo 3D (BCF) e notificações de andamento

> VTX-157 · 2026-12-16 · Padrão e exemplo (aceite do mestre). Base:
> domínio BIM/IFC (`conhecimento/bim-ifc.md` no repositório privado `SamAlencar/plataforma-projetos`),
> [versionamento de modelos IFC](versionamento-ifc.md) (identidade por
> GlobalId, VTX-151) e a skill IFC no navegador (`.cursor/skills/ifc-web/`,
> VTX-144). Política executável pura em `core/comentarios_bcf.py`, testes
> sintéticos em `tests/test_comentarios_bcf.py`. Sem ferramenta paga, sem
> texto de norma e sem dado pessoal: identificadores de usuário/projeto
> são opacos e o envio real de e-mail é do projeto que adotar o padrão.

## 1. Princípio

Comentário sobre o modelo não é texto solto: é um **tópico BCF**
(BIM Collaboration Format, buildingSMART) ancorado em **elemento**
(GlobalId IFC) e em **vista** (câmera + seleção), preso a uma **versão
do modelo**. Quem abre o tópico em outra ferramenta ou numa versão
posterior enxerga o mesmo elemento, do mesmo ângulo, e sabe em que
versão a observação foi feita. Notificação é consequência do evento no
tópico, nunca um canal paralelo sem registro.

## 2. Anatomia do tópico

| Campo | Regra |
|---|---|
| `guid` | UUID do tópico; é a identidade no intercâmbio BCF. |
| `projeto_id` / `modelo_versao` | Obrigatórios; a versão ancora a observação (VTX-151). |
| `titulo` / `descricao` | Título curto e acionável; sem dado pessoal no título (ele vai para e-mail e lista). |
| `autor_id` / `atribuido_id` | Identificadores opacos; atribuído é quem deve agir. |
| `prioridade` | `baixa`, `normal`, `alta` ou `critica`. |
| `estado` | Máquina de estados da seção 4. |
| `ancora_global_ids` | Ao menos um GlobalId IFC válido (22 caracteres); duplicados são removidos. |
| `vista` | Câmera em perspectiva: posição, direção, vetor cima e campo de visão (0–180°, exclusivo). Direção nula ou paralela ao vetor cima é recusada. |
| `rotulos` | Textos livres curtos (disciplina, pavimento, sistema). |
| `comentarios` | Lista ordenada; cada um com `guid`, autor, texto e instante. GUID repetido é recusado (idempotência). |

Validação é **fail-closed**: tópico sem âncora, sem vista válida ou com
GlobalId malformado não é criado — melhor recusar na escrita do que
arquivar um comentário que ninguém consegue localizar no modelo.

## 3. Mapeamento para BCF-XML (`markup.bcf`)

| Padrão VTX | BCF-XML |
|---|---|
| `guid`, estado | `Topic/@Guid`, `Topic/@TopicStatus` (`Open`, `In Progress`, `Resolved`, `Closed`) |
| `titulo`, `prioridade`, `rotulos` | `Title`, `Priority`, `Labels/Label` |
| `autor_id`, `atribuido_id`, `descricao` | `CreationAuthor`, `AssignedTo`, `Description` |
| comentários | `Comment/@Guid`, `Date`, `Author`, `Comment` |
| `ancora_global_ids` | `Viewpoints/ViewPoint/VisualizationInfo/Components/Selection/Component/@IfcGuid` |
| `vista` | `PerspectiveCamera` (`CameraViewPoint`, `CameraDirection`, `CameraUpVector`, `FieldOfView`) |

`serializar_markup_bcf` emite esse subconjunto com escape de texto do
usuário. Snapshot (imagem da vista), planos de corte e BCF-API são
extensões do projeto adotante, não requisito deste padrão; o arquivo
`.bcfzip` completo (markup + viewpoint + snapshot) segue o mesmo
mapeamento quando o projeto precisar intercambiar com ferramenta
externa.

## 4. Estados e transições

```text
aberto ──► em_andamento ──► resolvido ──► fechado
  ▲            │                │             │
  └────────────┴────────────────┴─────────────┘  (reabertura: → aberto)
```

- `aberto → em_andamento | resolvido | fechado`
- `em_andamento → aberto | resolvido | fechado`
- `resolvido → aberto | fechado` (quem confere fecha; quem discorda reabre)
- `fechado → aberto` (única saída; tópico fechado **não** aceita
  comentário novo sem reabertura, para o histórico não crescer depois
  do encerramento)
- Qualquer outra transição é erro explícito, nunca ajuste silencioso.

## 5. Notificações de andamento

Eventos notificáveis: `topico_criado`, `comentario`, `estado_alterado`,
`mencao` e `atribuicao`. Canais: `plataforma` (caixa de entrada do
projeto) e `email`.

Regras (todas em `decidir_notificacoes`, testadas):

1. **Autor não é notificado do próprio ato.**
2. **Opção de sair é respeitada sempre**: `opt_out_total` ou
   `opt_out_topico` bloqueiam os dois canais; `opt_out_email` bloqueia
   só o e-mail e mantém a plataforma. Nem menção nem atribuição furam
   o opt-out — quem saiu, saiu; a atribuição continua visível no tópico.
3. **Idempotência por `(evento_id, usuario_id, canal)`**: repetir a
   decisão com as entregas existentes não gera duplicata, então retry
   de fila/webhook é seguro.
4. **Conteúdo mínimo no e-mail**: título do tópico, evento e link para
   a plataforma; nunca o texto completo do comentário nem anexo do
   modelo (o dado fica atrás do login do projeto).
5. **Digest opcional do projeto**: eventos `comentario` podem ser
   agrupados por tópico numa janela curta; `mencao`, `atribuicao` e
   `estado_alterado` para `resolvido`/`fechado` são imediatos. O
   agrupamento é decisão de produto do adotante, registrada no projeto.

Quem recebe: autor do tópico, atribuído, comentaristas anteriores e
mencionados — a lista é montada pelo projeto a partir do tópico; a
política só decide canal/opt-out/idempotência sobre a lista dada.

## 6. Exemplo completo (sintético)

Tópico sobre uma parede fictícia, com um comentário, resolvido e
serializado — o mesmo exercício dos testes:

```python
from core.comentarios_bcf import (
    comentar, criar_topico, decidir_notificacoes, serializar_markup_bcf, transicionar,
)

topico = criar_topico(
    guid="11111111-2222-4333-8444-555555555555",
    projeto_id="projeto-sintetico",
    modelo_versao="v3",
    titulo="Parede P-12 sem abertura prevista",
    autor_id="usuario-a",
    atribuido_id="usuario-b",
    prioridade="alta",
    ancora_global_ids=["0u$3Kf2mP9xQwErTyUiOpA"],  # GlobalId fictício de 22 caracteres
    vista={
        "posicao_camera": [10.0, -6.0, 4.0],
        "direcao_camera": [-1.0, 0.6, -0.3],
        "vetor_cima": [0.0, 0.0, 1.0],
        "campo_de_visao": 55.0,
    },
    rotulos=["arquitetura", "pavimento-2"],
)
comentar(
    topico,
    guid="aaaaaaaa-bbbb-4ccc-8ddd-eeeeeeeeeeee",
    autor_id="usuario-b",
    texto="Abertura incluída na v4; conferir o vão livre.",
    criado_em="2026-12-16T10:00:00-03:00",
)
transicionar(topico, "em_andamento")
transicionar(topico, "resolvido")
entregas = decidir_notificacoes(
    evento_id="evt-1",
    evento="estado_alterado",
    autor_id="usuario-b",
    destinatarios=[
        {"usuario_id": "usuario-a", "canais": ["plataforma", "email"]},
        {"usuario_id": "usuario-c", "canais": ["plataforma", "email"], "opt_out_email": True},
    ],
)
# entregas: usuario-a nos dois canais; usuario-c só na plataforma.
markup = serializar_markup_bcf(topico)  # TopicStatus="Resolved", seleção com o GlobalId
```

## 7. Checklist de adoção no projeto

- [ ] Tópico só é criado com GlobalId válido, vista válida e versão do modelo.
- [ ] Estados seguem a máquina da seção 4; fechado não recebe comentário.
- [ ] Notificação respeita opt-out total/do tópico/do e-mail e não avisa o autor.
- [ ] Entrega é idempotente por `(evento_id, usuario_id, canal)` com retry seguro.
- [ ] E-mail leva título/evento/link, sem texto completo nem anexo.
- [ ] Exportação BCF usa o mapeamento da seção 3; importação valida o mesmo contrato.
- [ ] Nenhum dado pessoal em título, rótulo ou identificador de usuário.

## 8. Limites

- Padrão e política pura: **nenhum e-mail é enviado** por este pacote e
  nenhuma conta/provedor é contratado; o transporte é do projeto.
- Visualizador real, seleção integrada e snapshot dependem da VTX-144
  (renderização no navegador) e da VTX-152 (prova visual/desempenho).
- Intercâmbio com ferramenta de cliente real (arquivo `.bcfzip` aberto
  fora da VTX) não foi exercitado; o subconjunto serializado é o
  `markup.bcf` da seção 3, conferido por teste de parse.
- Persistência, permissão por papel e RLS são do projeto adotante
  (padrão multi-inquilino próprio); aqui só a política de decisão.

## Fontes

- buildingSMART, BCF-XML (repositório e esquema): https://github.com/buildingSMART/BCF-XML
- buildingSMART, BCF-API: https://github.com/buildingSMART/BCF-API
- Domínio e identidade: bim-ifc.md (`conhecimento/bim-ifc.md` no repositório privado `SamAlencar/plataforma-projetos`)
  e [versionamento-ifc.md](versionamento-ifc.md) neste repositório.
