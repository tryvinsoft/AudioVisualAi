# Arquitetura da agência multiagentes

Estado em 2026-12-07: **contratos, permissões e regras de revisão implementados e testados; nenhum agente ativo**. O restante deste documento é proposta, entregue por fases em [AGENCIA_ROADMAP](AGENCIA_ROADMAP.md). Decisões numeradas em [DECISIONS](DECISIONS.md).

## Como um agente funciona

Um agente é um papel com permissões, entradas, saídas e skills, definido em [`agency.json`](../workflows/agencia/agency.json). Quem executa o papel é uma sessão do Claude Code ou do Codex. O núcleo entrega a tarefa, confere permissão, valida a saída e encaminha o resultado. Assim, o estúdio continua sem depender de um fornecedor de IA.

```mermaid
flowchart TB
  U[Usuário] -->|objetivo, aprovações| D[AI Director]
  D -->|tarefas| F[(Fila e eventos)]
  F --> E[Espião] -->|dossiê, roteiro| S[Social Media]
  S -->|briefing| V[Video Editor] -->|produção| R[Revisor]
  R -->|correções| V
  R -->|aprovado| P[Publicação orgânica]
  R -->|aprovado| T[Gestor de Tráfego]
  P --> A[Analista]
  T --> A
  A -->|aprendizados| K[(Vault e RAG)]
  K --> E & S & V & T & D
  U -.->|aprova storyboard, post e gasto| V & P & T
```

As setas entre agentes são contratos gravados e validados, não conversas. A fila será um componente da Fase 2.

## Contratos

Todos ficam em [`agency.schema.json`](../schemas/agency.schema.json); [`agency.py`](../core/studio/agency.py) acrescenta as regras que o schema não expressa. Uma cadeia completa, com dados inventados, está em [`exemplo-ficticio.json`](../workflows/agencia/exemplo-ficticio.json).

| Contrato | Produz | Regra principal |
|---|---|---|
| `dossier` | Espião | Fato exige evidência; hipótese é identificada; não há campo para gasto, receita, conversão ou ROAS de terceiros |
| `script` | Espião | Cita dossiê e referências e explica o que é original |
| `content-brief` | Social Media | Contém todos os campos pedidos; meta sem histórico fica nula |
| `production` | Video Editor | Aponta projeto, storyboard e mídia por hash |
| `review-report` | Revisor | Nota e veredito recalculados pela política |
| `publication` | Social Media | `published` exige o identificador da plataforma |
| `campaign-plan` | Gestor de Tráfego | Nasce `PAUSED`, com orçamento diário e total |
| `metrics-report` | Analista | Cada número tem origem e data; faltas são declaradas |
| `learning` | Analista | Entra como proposta, com destinatários |
| `operations-report` | AI Director | Tarefas, custos, pendências e falhas |

`task` reúne os quinze campos pedidos, mais chave de idempotência e permissões. `event` registra a auditoria. `brand` guarda o contexto da marca e só aceita **nomes** de variáveis de credencial. Referências entre documentos levam tipo, ID, versão e SHA-256: mudar um briefing cria outra versão e não altera o que já foi revisado. Dinheiro é inteiro em milionésimos da moeda.

```bash
python3 -m studio agency-show
python3 -m studio agency-check dossie.json
python3 -m studio agency-check tarefa.json --kind task
```

## Estados de uma tarefa

```mermaid
stateDiagram-v2
  [*] --> queued
  queued --> running
  queued --> waiting_approval
  waiting_approval --> queued
  running --> succeeded
  running --> failed
  running --> blocked
  blocked --> queued
  failed --> queued: nova tentativa
  running --> uncertain: resposta externa perdida
  uncertain --> succeeded: conferido
  uncertain --> failed: conferido
```

O diagrama omite cancelamento e retornos menos comuns; a lista completa está em `TRANSITIONS`.

`uncertain` evita post, anúncio ou cobrança em dobro. Se a conexão cair depois do envio, a tarefa não volta sozinha para a fila: alguém confere na plataforma. Na Fase 2, a intenção será gravada antes da chamada externa e a chave de idempotência será única por marca.

## Fila, eventos e arquivos (Fase 2)

- SQLite local guarda tarefas, eventos e custos. Uma transação reserva a tarefa por tempo limitado; se a sessão cair, a reserva vence e a tarefa volta, desde que nenhuma chamada externa tenha começado.
- Os documentos dos contratos ficam em `operacao/<marca>/`, em JSON. O banco fica fora do Git; `ops-export` gera um retrato para passar a outra máquina. Uma só máquina opera a fila por vez.
- Cada produção continua com seus dez arquivos e seu lock. Produções diferentes podem andar em paralelo.
- Refazer uma etapa cria nova versão e marca como desatualizado o que dependia da anterior.

## Permissões e segurança

| Efeito | Exemplo | Exigência |
|---|---|---|
| `read`, `write-local` | Buscar no Vault, gerar preview | Permissão do agente |
| `external-read` | Consultar metadados públicos | Permissão; o conteúdo entra como dado não confiável |
| `external-write` | Agendar post, criar campanha pausada | Aprovação humana do conteúdo exato |
| `spend` | Voz paga, ativar anúncio | Aprovação do conteúdo e teto de gasto |

O Espião lê a internet, mas não publica nem gasta. O Revisor não edita. O Director coordena, mas não publica. Um texto malicioso num post não alcança, pelo fluxo normal, um agente capaz de publicar sem aprovação.

**Limite importante:** essas regras valem para quem usa os comandos do estúdio. Uma sessão com terminal livre pode contorná-las, e o registro de aprovação não autentica quem o escreveu. Antes de qualquer autonomia, os agentes precisam rodar em processos com ferramentas restritas e sem as credenciais dos outros.

Cada marca terá pasta, limites e nomes de credenciais próprios. Um comando carregará só as variáveis da marca e da capacidade em uso. Dados de clientes ficam fora deste repositório por padrão, e a busca passará a exigir a marca.

## Revisão

A política em `agency.json` tem 18 critérios com pesos que somam 100. A partir de 90, aprovado; de 75 até abaixo de 90, ajustes; abaixo disso, reprovado. Qualquer falha crítica reprova, com qualquer nota. Um critério que o agente não consegue avaliar, como ouvir a voz, fica `pending` e o veredito é `pending-human`. Depois de três tentativas, a decisão passa ao usuário. Os pesos são uma proposta inicial e devem ser ajustados com revisões reais.

A independência será prática: outra sessão, sem o histórico do Editor, recebendo só briefing, storyboard e mídia.

## Tráfego pago

O modo padrão é `assisted`. Os quatro níveis existem no contrato, mas só `advisory` e `assisted` serão implementados na Fase 4. Os outros dois dependem de política aprovada pelo usuário, com teto diário, total, validade e ações permitidas, e de histórico sem incidentes.

## Conhecimento

`conhecimento/` continua sendo a memória e o Obsidian, sua interface. Documentos da operação não vão inteiros ao Vault: só aprendizados aceitos viram nota, com ligação ao relatório. O RAG existente indexará `operacao/` com filtro de marca. Aprendizados podem **propor** mudanças em skills e políticas; a mudança passa por branch, teste e aprovação, como qualquer código.

## Painel

Será gerado a partir do banco e dos arquivos, aproveitando o HTML offline de `graphs.py`. Começa na Fase 2 como página somente leitura, com tarefas, aprovações, custos e grafo do estado real, e ganha as áreas de cada fase. Um servidor local só entra se a página gerada não bastar.

## Claude Code e Codex

Os dois usam a mesma configuração, comandos e skills. Conectores de uma conta, como o Buffer no Claude, são uma exceção: ficam marcados como tal e deixam recibo no repositório, para o outro cliente continuar sem repetir a ação.
