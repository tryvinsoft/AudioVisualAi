# Roadmap da agência multiagentes

Cada fase termina em PR com testes, documentação e `knowledge-check`. Um agente só passa de `planned` para `active` em `agency.json` depois de concluir uma tarefa real, com evidência registrada. [Auditoria](AGENCIA_AUDITORIA.md) · [Arquitetura](AGENCIA_ARQUITETURA.md).

## Fases e critérios de aceitação

### Fase 1: auditoria e arquitetura

- [x] Auditoria, arquitetura, riscos, decisões e backlog escritos.
- [x] Contratos e permissões validados por testes, com exemplo fictício de ponta a ponta.
- [x] Integrações sem requisitos declaradas como desativadas, com motivo.
- [ ] Usuário revisou o plano e respondeu às decisões abertas.

### Fase 2: operação e inteligência de mercado

Dois PRs: **2A**, fila e marcas; **2B**, Espião.

- Interromper o processo em cada ponto de gravação e retomar não perde nem duplica tarefa.
- Dois processos disputando a mesma tarefa: só um a recebe.
- Duas marcas de teste não leem documentos nem credenciais uma da outra.
- Todo gasto passa pelo mesmo teto, inclusive `tts-generate`.
- Um dossiê orgânico real da tryvinsoft, com pelo menos dez referências verificáveis, e um de anúncios, com consulta assistida à Biblioteca de Anúncios.
- Três roteiros originais ligados aos dossiês, lidos e avaliados pelo usuário.
- Texto externo com instruções maliciosas continua sendo dado nos testes.
- Painel mostra tarefas, aprovações e custos lidos do banco.

### Fase 3: produção audiovisual

- Um roteiro aprovado vira briefing, produção e preview sem redigitar dados.
- O Revisor roda em sessão separada e encontra defeitos plantados num vídeo de teste, com o frame certo.
- Uma reprovação volta ao Editor, gera nova versão e para no limite de tentativas.
- Um vídeo real passa pelo ciclo, com critérios de som avaliados pelo usuário.
- Calendário editorial no painel.

### Fase 4: distribuição

- Publicar exige aprovação da mídia, do texto, da conta e do horário exatos; alterar qualquer um invalida.
- Queda simulada depois do envio resulta em `uncertain`, sem segundo post.
- Um post real, autorizado pelo usuário, com recibo e link.
- Adaptador da Meta testado com servidor simulado e, havendo credenciais, com campanha real criada pausada.
- Nenhum teste consegue ativar campanha ou aumentar orçamento sem aprovação e teto.

### Fase 5: inteligência de performance

- Métricas reais de pelo menos cinco publicações, cada número com origem e data.
- Relatório não declara vencedor com amostra insuficiente; o critério é definido antes do teste.
- Um experimento controlado do início ao fim, com hipótese, variação única e decisão.
- Um aprendizado aceito aparece como entrada da tarefa seguinte do Espião ou do Social Media.

### Fase 6: conhecimento e evolução

- Busca filtrada por marca, sem piorar a avaliação atual do RAG.
- Consultas reais da operação acrescentadas a `rag_eval.json`.
- Mudança de instrução testada contra casos anteriores antes do merge.
- Autonomia maior só com processos restritos, política aprovada e histórico das fases anteriores.

## Backlog

Esforço relativo: P, M ou G. A ordem é a de execução.

| ID | Fase | Item | Esforço | Depende de |
|---|---|---|---|---|
| A01 | 2A | Cadastro de marcas e pasta `operacao/<marca>/`; tryvinsoft como primeira | P | Fase 1 |
| A02 | 2A | Fila SQLite: criar, reservar, concluir, repetir, cancelar, retomar | G | A01 |
| A03 | 2A | Eventos, custos e teto por marca; corrigir `tts-generate` | M | A02 |
| A04 | 2A | Aprovação geral por conteúdo, mantendo a de storyboard | M | A02 |
| A05 | 2A | Credenciais por marca e capacidade | M | A01 |
| A06 | 2A | Painel inicial somente leitura | M | A02 |
| A07 | 2A | Testes automáticos no GitHub, sem mídia pesada | P | — |
| B01 | 2B | Registro de referência a partir de URL, com evidência e marcação de não confiável | M | A02 |
| B02 | 2B | Adaptador da YouTube Data API, desativado sem chave | M | A05 |
| B03 | 2B | Ficha de consulta assistida para Instagram, TikTok, Trends e Biblioteca de Anúncios | M | B01 |
| B04 | 2B | Dossiês em JSON e página legível, com indícios de escala explicados | M | B01 |
| B05 | 2B | Skill do Espião e do Director; roteiros ligados ao dossiê | M | B04 |
| C01 | 3 | Roteiro para briefing e calendário editorial | M | B05 |
| C02 | 3 | Briefing para produção existente (`init`, `edit-init`, `motion-init`) | M | C01 |
| C03 | 3 | Revisor: medições automáticas, avaliação do agente e pendências humanas | G | C02 |
| C04 | 3 | Ciclo de correção com limite | M | C03 |
| C05 | 3 | Variações, thumbnails e adaptação de formato | M | C02 |
| C06 | 3 | Atualizar `universal.json` ao estado real e às dependências corretas | P | — |
| D01 | 4 | Registro de envio externo, conferência e recibo | M | A04 |
| D02 | 4 | Publicação por Buffer e pacote manual | M | D01 |
| D03 | 4 | Gestor de Tráfego: plano, regras, testes A/B e fadiga | G | D01 |
| D04 | 4 | Adaptador da Marketing API: ler, criar pausado, ativar com teto | G | D03, credenciais |
| E01 | 5 | Importar métricas do Buffer, CSV e Meta | M | D02 |
| E02 | 5 | Analista: comparação, experimento e relatório | G | E01 |
| E03 | 5 | Aprendizado até a próxima tarefa e o Vault | M | E02 |
| F01 | 6 | RAG por marca e avaliação com consultas reais | M | E03 |
| F02 | 6 | Execução restrita por agente nos dois clientes | G | Fase 4 |
| F03 | 6 | Avaliação de mudanças de instrução | M | E03 |

## Riscos

| Risco | Efeito | Tratamento |
|---|---|---|
| Conteúdo externo com instruções escondidas | Ação indevida | Espião sem publicação ou gasto; dado marcado; aprovação humana |
| Sessão com terminal livre contorna permissões | Controle só aparente | Declarar o limite; F02 antes de autonomia |
| Falha de rede após envio | Post ou cobrança em dobro | Estado `uncertain`, conferência e chave única |
| Plataformas restringem dados ou mudam a API | Dossiê incompleto | Fontes declaradas, lacunas explícitas, consulta assistida |
| Métrica pública lida como causa do sucesso | Decisão errada | Fato separado de hipótese; experimento na Fase 5 |
| Nota alta com vídeo ruim | Revisão vira formalidade | Defeitos plantados, calibração com o usuário, som com revisão humana |
| Semelhança excessiva com a referência | Direitos autorais | Nota de originalidade e bloqueio crítico |
| Vazamento entre clientes | Quebra de confidencialidade | Pastas, credenciais e busca por marca; cliente fora deste repositório |
| Voz com licença de teste em anúncio | Uso irregular | Licença conferida como requisito da revisão |
| RAM de 7,5 GiB e GPU de 4 GiB | Lentidão ou falha | Um render por vez; pesquisa e texto em paralelo |
| Sete agentes com pouco volume | Custo sem retorno | Ativar por fase, só com tarefa real |
| Duas máquinas operando a fila | Estado divergente | Uma máquina por vez e retrato para transferência |

## Decisões abertas para o usuário

| Pergunta | Recomendação | Necessária em |
|---|---|---|
| Qual marca começa? | Só a tryvinsoft até fechar um ciclo completo | 2A |
| Criar chave gratuita da YouTube Data API? | Sim; sem ela, a coleta é assistida | 2B |
| Quais concorrentes e referências acompanhar? | Três a cinco nomes indicados pelo usuário | 2B |
| Onde guardar dados de clientes? | Repositório privado separado por cliente | Antes do primeiro cliente |
| Publicar por Buffer? | Sim, pois o canal já está ligado | 4 |
| Conta de anúncios, aplicativo Meta e teto mensal | Definir ao chegar na fase | 4 |
