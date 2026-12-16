# Padrões de projeto e DDD

> VTX-016 · Fase F2 · Base de Conhecimento. Guia de decisão para modelar o domínio e selecionar padrões de implementação nos projetos da VTX. A arquitetura do sistema (estilos, C4 e ADRs) está em [Arquitetura de software](arquitetura-de-software.md); requisitos e rastreabilidade, em [Engenharia de requisitos](../processos/engenharia-de-requisitos.md); convenções de implementação e revisão, em [Padrões de código](padroes-de-codigo.md).

## 1. Princípios de uso

- **O domínio dirige o desenho:** regras e nomes vêm do problema e de conversas com especialistas, não da estrutura do framework ou do banco.
- **Linguagem ubíqua:** cada contexto mantém glossário versionado, usado em histórias, código, testes e documentação. Termos ambíguos são resolvidos antes de virarem nomes de tipos ou campos.
- **Simplicidade primeiro:** VTX adota monólito modular como ponto de partida. DDD tático e abstrações são proporcionais à complexidade real; CRUD, landing page e protótipo simples não precisam de agregados ou camadas extras.
- **Padrão responde a uma força observada:** nomear um padrão no PR explica a decisão, mas não é objetivo em si. Não criar interfaces, fábricas ou eventos apenas para parecer arquitetural.
- **Fronteiras explícitas:** dependências apontam para dentro; domínio não importa aplicação, framework, ORM ou provedor externo. Integrações atravessam portas e adaptadores.

## 2. DDD estratégico: dividir o problema

1. **Descoberta e glossário:** registre termos, definição, sinônimos a evitar, exemplos e dúvidas. Vocabulário deve ser validado por quem conhece o processo; hipótese de agente permanece hipótese.
2. **Subdomínios:** classifique cada parte como **núcleo** (diferencia o produto), **suporte** (necessário, não diferenciador) ou **genérico** (capacidade comum, como identidade, e-mail ou pagamento).
3. **Eventos do negócio:** faça Event Storming leve. Escreva fatos no passado (por exemplo, “Solicitação atribuída”), ator, política e consequência. Separe comando (“atribuir solicitação”) de evento (“solicitação atribuída”).
4. **Contextos delimitados (bounded contexts):** agrupe modelo, linguagem e regras coerentes. O mesmo termo pode ter significados distintos em contextos diferentes; não force um modelo universal.
5. **Mapa de contextos:** registre quem fornece/consome informação e a relação (parceria, cliente-fornecedor, conformista, linguagem publicada ou camada anticorrupção). Contrato ou dependência relevante deve ser explícito; decisão difícil de reverter vai para ADR conforme [Arquitetura](arquitetura-de-software.md).

Resultado mínimo: glossário, subdomínios, contextos com responsabilidade e mapa das integrações. Não produza diagramas extensos para domínio pequeno.

## 3. DDD tático: modelar dentro do contexto

| Elemento | Responsabilidade | Regra prática |
|---|---|---|
| **Entidade** | Identidade contínua | Igualdade por identidade, não por todos os atributos |
| **Objeto de valor** | Conceito definido por atributos | Imutável; valida invariantes na criação |
| **Agregado** | Fronteira de consistência transacional | Raiz protege invariantes; acesso externo pela raiz; outro agregado por ID |
| **Repositório** | Recuperar/persistir agregados | Interface orientada ao domínio; implementação na infraestrutura |
| **Serviço de domínio** | Regra que não pertence a entidade/objeto de valor | Sem estado; nome da linguagem ubíqua |
| **Evento de domínio** | Fato ocorrido no modelo | Imutável; passado; identificável quando houver deduplicação |
| **Serviço de aplicação** | Orquestrar caso de uso | Coordena portas/transação; não concentra regra de negócio |

**Limites de agregado:** escolha a menor fronteira que precisa permanecer consistente numa transação. Não carregue grafos inteiros; outros agregados são referenciados por ID. Invariantes que atravessam agregados exigem processo eventual, reserva, compensação ou coordenação explícita — não uma transação distribuída implícita.

**Persistência e eventos:** grave estado do agregado e mensagem da Outbox na mesma transação local. Um publicador entrega pelo menos uma vez; consumidores devem ser idempotentes e deduplicar por identificador. Não prometa “exactly once” de ponta a ponta.

## 4. Padrões de projeto: catálogo orientado ao problema

| Padrão | Use quando | Evite quando |
|---|---|---|
| **Strategy** | Política varia (plano, regra ou modalidade) e precisa ser selecionada | Há uma única regra estável |
| **State** | Estados possuem comportamento e transições válidas distintas | Enum e validação simples resolvem |
| **Adapter** | Provedor/legado precisa ser traduzido para contrato interno | Domínio passa a depender do SDK externo |
| **Factory / Factory Method** | Construção tem validações ou escolha relevante | Construtor simples basta |
| **Builder** | Objeto de teste/configuração tem muitas opções relacionadas | Há poucos campos obrigatórios |
| **Decorator** | Acrescentar métrica, cache ou retry sem alterar componente | Camada só repassa chamadas ou oculta efeitos |
| **Facade** | Simplificar subsistema com várias operações | Fachada vira “Deus objeto” |
| **Command** | Ação precisa ser enfileirável, auditável ou repetível | Chamada direta expressa o caso de uso |
| **Observer / eventos** | Notificar interessados sem acoplamento síncrono | Ordem/consistência exigem chamada síncrona |
| **Chain of Responsibility** | Validadores independentes formam sequência configurável | Condição linear é mais legível |
| **Repository** | Persistência de agregados deve ser isolada do domínio | CRUD trivial sem regra não justifica abstração |
| **Unit of Work** | Operações compartilham transação local | Framework já oferece transação simples |
| **Outbox** | Estado e publicação precisam sobreviver a falha entre banco e broker | Não há evento externo nem requisito de entrega confiável |
| **Circuit Breaker / Retry** | Falhas transitórias exigem política explícita | Retry mascara erro permanente ou repete operação não idempotente |

Escolha apenas o padrão necessário para resolver o problema atual. Registre no PR: força observada, alternativa simples considerada e custo introduzido.

## 5. Organização recomendada no código

Para módulo com regras relevantes:
- domain/: entidades, objetos de valor, agregados, eventos e políticas puras.
- application/: casos de uso, portas requeridas e coordenação transacional.
- infrastructure/: ORM, repositórios concretos, filas, e-mail e SDKs externos.
- presentation/: HTTP, CLI, UI e conversão de entrada/saída.

A estrutura física varia por linguagem/framework; a regra é a direção das dependências. Domínio deve ser testável sem rede, banco ou inicialização de framework. Não imponha quatro pastas a CRUD simples.

## 6. Exemplo sintético aplicado à VTX

Cenário fictício: produto SaaS de suporte técnico recebe solicitações de equipes de clientes. Não representa cliente, dado ou operação real.

**Vocabulário:** Solicitação é o pedido rastreável; Equipe é o grupo responsável; PrazoResposta é duração de política, não data; Atribuição é mudança de responsável. Evite usar “chamado”, “ticket” e “tarefa” como sinônimos sem definição.

**Contextos e subdomínios:**
- **Atendimento (núcleo):** ciclo de vida, prioridade e atribuição.
- **Organização (suporte):** equipes e membros habilitados.
- **Notificações (genérico):** envio por provedor externo, atrás de Adapter.

**Modelo tático:** Solicitação é agregado cuja raiz controla transições aberta → atribuída → em atendimento → resolvida; transições inválidas são recusadas. SolicitaçãoId e PrazoResposta são objetos de valor. O agregado referencia EquipeId, sem carregar o agregado Equipe. SolicitaçãoAtribuida é evento de domínio.

Exemplo Python ilustrativo, sem framework ou persistência:

\`\`\`python
from dataclasses import dataclass
from enum import StrEnum
from uuid import UUID


class Estado(StrEnum):
    ABERTA = "aberta"
    ATRIBUIDA = "atribuida"


@dataclass(frozen=True)
class PrazoResposta:
    minutos: int

    def __post_init__(self) -> None:
        if self.minutos <= 0:
            raise ValueError("prazo deve ser positivo")


@dataclass(frozen=True)
class SolicitacaoAtribuida:
    solicitacao_id: UUID
    equipe_id: UUID


class Solicitacao:
    def __init__(self, identificador: UUID, prazo: PrazoResposta) -> None:
        self.id = identificador
        self.prazo = prazo
        self.estado = Estado.ABERTA
        self.equipe_id: UUID | None = None
        self._eventos: list[object] = []

    def atribuir(self, equipe_id: UUID) -> None:
        if self.estado is not Estado.ABERTA:
            raise ValueError("somente solicitação aberta pode ser atribuída")
        self.equipe_id = equipe_id
        self.estado = Estado.ATRIBUIDA
        self._eventos.append(SolicitacaoAtribuida(self.id, equipe_id))
\`\`\`

O caso de uso carrega o agregado por uma porta SolicitaçãoRepository, chama atribuir, persiste estado e Outbox na mesma transação e só então confirma. O publicador entrega SolicitaçãoAtribuida; consumidor solicita notificação por Notificador, cuja implementação concreta é Adapter. Se o prazo variar por plano, Strategy seleciona a política; se for único, mantenha regra direta.

**Consistência:** raiz impede atribuição fora do estado aberto; objeto de valor rejeita prazo não positivo; equipe é referenciada por ID; evento representa fato ocorrido; persistência/publicação ficam fora do domínio.

## 7. Quando não usar DDD tático

- CRUD administrativo, site institucional, landing page ou PoC com poucas regras: use estrutura simples e nomes consistentes; mantenha glossário se houver vocabulário relevante.
- Uma interface com uma implementação hipotética não é abstração útil por si só. Crie porta quando há fronteira real (infraestrutura, teste, variação ou política).
- Não transforme cada tabela em agregado nem cada verbo em serviço.
- Não transforme bounded contexts automaticamente em microsserviços. Comece com módulos no mesmo deploy; extraia serviço somente com necessidade comprovada e ADR.
- Não use eventos para tudo: chamada direta é melhor quando o fluxo exige resposta imediata e não há desacoplamento útil.

## 8. Checklist de aplicação

- [ ] Problema, especialistas, glossário e dúvidas registrados; hipóteses não viraram fatos.
- [ ] Subdomínios classificados e núcleo identificado.
- [ ] Contextos delimitados têm responsabilidade, vocabulário e fronteiras explícitas.
- [ ] Relações entre contextos e contratos externos estão no mapa; decisões relevantes têm ADR.
- [ ] Agregados pequenos protegem invariantes; referências externas são por ID.
- [ ] Domínio não depende de framework, ORM, rede ou SDK externo.
- [ ] Eventos são fatos; Outbox e consumidores consideram entrega repetida/idempotência.
- [ ] Cada padrão resolve força observada; alternativa simples e custo foram considerados.
- [ ] Se o projeto é simples, a dispensa de DDD tático foi registrada.
- [ ] Testes cobrem invariantes e transições pela interface pública do domínio.

## Fontes

- Evans, E., *Domain-Driven Design Reference* (2015, CC-BY): https://www.domainlanguage.com/ddd/reference/
- Fowler, M.: [Bounded Context](https://martinfowler.com/bliki/BoundedContext.html), [Ubiquitous Language](https://martinfowler.com/bliki/UbiquitousLanguage.html), [DDD Aggregate](https://martinfowler.com/bliki/DDD_Aggregate.html), [Value Object](https://martinfowler.com/bliki/ValueObject.html).
- Microsoft, [Using tactical DDD to design microservices](https://learn.microsoft.com/en-us/azure/architecture/microservices/model/tactical-ddd).
- DDD Crew, [Context Mapping](https://github.com/ddd-crew/context-mapping); Brandolini, A., [Event Storming](https://www.eventstorming.com/).
- Refactoring.Guru, [Padrões de projeto](https://refactoring.guru/pt-br/design-patterns).
