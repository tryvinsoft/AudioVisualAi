# Skills compartilhadas

`shared-skills/` é a única fonte das skills próprias. Cada diretório contém `SKILL.md` com frontmatter `name` e `description`. O manifesto registra versão, finalidade, dependências, agentes, implementação, testes e limitações. Há cinco skills de base, doze especializações de motion design e uma de curadoria do conhecimento, todas sobre o mesmo CLI e estado persistente. Uma skill implementa um procedimento; suas instruções não comprovam que todos os backends ou efeitos citados já funcionem.

A documentação oficial consultada em 7 de dezembro de 2026 confirma os caminhos do Codex `.agents/skills/` no repositório e `~/.agents/skills/` por usuário, além do suporte a symlinks de pastas. [Build skills — OpenAI](https://learn.chatgpt.com/docs/build-skills).

Para Claude Code, os caminhos são `.claude/skills/` no projeto e `~/.claude/skills/` por usuário. Pastas de skills podem ser symlinks. O campo `description` participa da seleção automática; `/nome-da-skill` permite invocação direta. [Extend Claude with skills — Anthropic](https://code.claude.com/docs/en/skills).

Usamos o subconjunto comum do formato. Não há hooks, injeção dinâmica de comandos, configurações de permissões ou ferramentas específicas de um agente nas skills compartilhadas.

## Instalar e conferir

Na raiz do repositório:

```bash
python3 scripts/sync_skills.py
python3 scripts/sync_skills.py --check
python3 scripts/sync_skills.py --agent claude --check
```

O instalador cria links relativos por skill. Ele não copia a implementação nem substitui arquivos, diretórios ou links que pertençam a outra origem. Executá-lo novamente mantém os links existentes. O modo `--check` não cria diretórios nem arquivos. As saídas são JSON; código `0` indica instalação completa, `1` indica links ausentes, conflito ou indisponibilidade e `2` indica manifesto ou fonte inválida. É possível instalar um agente mesmo se o diretório do outro estiver indisponível.

Neste ambiente, as gravações em `.agents/` são restritas pela sandbox. As 18 skills foram instaladas para Codex e Claude pelo procedimento autorizado: 36 links relativos, com `--check` completo e evidência em `documentacao/skills-installation.json`. `codex-cli 0.114.0 --version` também passou fora da sandbox. Novas skills devem passar pelo mesmo instalador e pela autorização aplicável ao diretório. Não altere permissões nem apague o mount. Conferir links e versão do executável ainda não comprova descoberta interativa da skill.

Em um checkout normal com `.agents/` gravável, basta repetir o instalador. Para um destino de usuário explicitamente escolhido, depois de obter acesso de escrita ao local:

```bash
python3 scripts/sync_skills.py --agent codex --codex-dir "$HOME/.agents/skills"
python3 scripts/sync_skills.py --agent claude --claude-dir "$HOME/.claude/skills"
```

Não usamos esses destinos fora do repositório automaticamente. Links relativos continuam dependendo da localização do checkout; mover o repositório exige conferir ou reinstalar os links de usuário. O instalador preserva destinos conflitantes, que devem ser resolvidos conscientemente. Diretórios de instalação que sejam symlinks, ou estejam dentro de symlinks, são recusados para evitar gravar em outro local silenciosamente; use o caminho real como destino explícito.

## Adicionar uma skill

1. Crie `shared-skills/nome-da-skill/SKILL.md` com nome minúsculo, números e hífens, descrição clara e instruções que executem uma tarefa concreta.
2. Use os caminhos e o CLI do estúdio a partir da raiz. Coloque scripts ou referências adicionais somente quando necessários. Registre dependências reais e eventos sem suporte.
3. Adicione a entrada no manifesto. Não registre testes como realizados antes de executá-los. Marque avaliações artísticas e descoberta dos clientes como pendentes quando for o caso.
4. Execute os testes e o instalador. Em cada cliente, confira a descoberta em uma sessão real; registre versão, resultado e limitações no manifesto.

As demais capacidades do prompt mestre serão incorporadas conforme tiverem procedimentos e integrações úteis, sem diretórios vazios que aparentem implementação.

## Motion design

As especializações usam os quatro estudos creditados a @o.bonatti, preservados em `referencias/prompts/motion-graphics/`. As instruções derivadas orientam produções originais; não transferem direitos, condições comerciais ou funcionalidades das marcas de referência.

| Skill | Uso concreto |
|---|---|
| editorial-motion-graphics | Explicativo factual com colagem, mapa e progressão documental |
| animated-maps | Regiões, trajetos, contornos e rótulos com fontes e períodos distintos |
| kinetic-typography | Texto e números com hierarquia, curvas, pausas e marcos de áudio |
| ecommerce-commercial | Produto, interação, percurso, revelação e CTA comprovado |
| software-commercial | Problema, solução e demonstração de funcionalidades reais |
| ui-animation | Cursores, digitação, componentes e mudanças de estado |
| reference-video-analysis | Extração técnica e análise observada cena a cena |
| product-3d-animation | Geometria, materiais, câmera e continuidade de produto |
| product-lighting | Rig de estúdio, reflexos, recorte e sombras de contato |
| brand-analysis | Identidade, tokens, assets, público e evidências funcionais |
| cinematic-transitions | Passagens motivadas por objeto, forma, gesto ou câmera |
| motion-design-review | Revisão artística de curvas, continuidade, marca, leitura e sincronização |

As skills de base continuam responsáveis por briefing e continuidade (`video-director`), aprovação (`storyboard`), montagem (`video-editor`), qualidade técnica (`quality-control`) e exportação (`rendering`). As especializações acrescentam critérios da tarefa sem copiar esses mecanismos.

```bash
python3 -m studio motion-select --idea "Comercial de software com demonstração de interface"
python3 -m studio motion-init campanha --title "Nossa plataforma" --idea "Recurso comprovado e mensagem" --template auto
python3 -m studio validate projetos/campanha
python3 -m studio motion-prepare projetos/campanha
```

Revise o workflow selecionado e sua justificativa. Os identificadores explícitos do CLI são `editorial-documentary`, `ecommerce-commercial`, `software-advertisement` e `product-3d`. Os nomes `software-reference-ad` e `premium-product-3d` aparecem no estudo original; não presuma que sejam aliases do CLI.

A fonte editável permanece em timeline.json. Cenas com `source: motion` possuem configuração `motion`, incluindo template, título, paleta e parâmetros realmente suportados. `motion-prepare` gera preview pelo adaptador de motion; não cria outra timeline nem aprova a produção. Para uma revisão isolada, use `python3 -m studio render projetos/campanha --scene ID`. Claims de produto precisam de fonte verificável, e a análise de marca pode partir de `modelos-de-projetos/BRAND.md`.

Para uma referência local autorizada:

```bash
python3 -m studio reference-analyze CAMINHO_DO_VIDEO --output-dir DIRETORIO_DA_ANALISE
```

Metadata, frames e contact sheet são evidências para análise. A interpretação de composição, tipografia, cor, câmera, easing e narrativa depende de inspeção real. Não trate o relatório inicial como análise audiovisual concluída. O storyboard derivado e a timeline precisam de validação e aprovação antes da produção definitiva.

Um preview procedural pode validar composição, tempo e infraestrutura. Ele não certifica mapas historicamente corretos, funcionalidades de software, materiais PBR ou modelagem tridimensional. Verifique os componentes e backends disponíveis; registre os recursos pendentes em vez de omiti-los silenciosamente. A inspeção de qualidade deve diferenciar métricas técnicas, percepção visual, percepção auditiva e aprovação humana.

## Conhecimento compartilhado

`knowledge-curator` orienta o ciclo consulta → verificação → implementação/teste → documentação e conexão. O vault único é `conhecimento/`, com índice HOME.md, contrato METADADOS.md e templates. A skill usa busca textual e filtros para abrir somente trechos e notas relevantes, preserva IDs e evidências e evita promover hipóteses a técnicas validadas.

```bash
python3 -m studio knowledge-search "motion" --status validado --category motion-graphics --limit 3
python3 -m studio knowledge-check
python3 -m studio knowledge-maturity
```

As consultas não registram uso por padrão; `--record` é uma opção explícita para avaliação. Maturidade é impressa e pode ser salva com `--output CAMINHO`. A reavaliação ocorre dentro do trabalho do estúdio ao concluir fases importantes ou observar crescimento significativo, sem tarefa agendada externa. A estratégia em `documentacao/RAG_STRATEGY.md` mantém embeddings, RAG, índices vetoriais, Graph RAG e multimodal apenas como planejamento dependente de evidência e comparação com a busca textual.

## Validação e limites

```bash
python3 -m unittest discover -s testes -p test_skills.py -v
```

Os testes exercitam links compartilhados, atualização imediata, idempotência, modo de inspeção, preservação de conteúdo e symlinks desconhecidos, destino explícito, fonte inválida, nomes inseguros e indisponibilidade parcial. O frontmatter também foi submetido ao validador local da skill `skill-creator`. Isso valida formato e instalação; não comprova decisões criativas do agente.

Na expansão de motion design, os 17 entrypoints passaram no `quick_validate.py`; os 34 links relativos de Codex e Claude foram instalados e conferidos num checkout temporário, e os 11 testes do instalador passaram. A sincronização do checkout de trabalho segue as permissões descritas acima. Esses resultados não substituem testes de renderização dos componentes ou descoberta interativa dos clientes.

Um ensaio adicional da expansão confirmou quatro seleções representativas de workflow e a criação automática de um projeto `software-advertisement`. `validate`, `motion-prepare` e `qc` passaram num preview de 48 frames a 12fps, 320×180, H.264. `reference-analyze` extraiu quatro frames, contact sheet, metadados, storyboard e timeline candidatos. A inspeção visual dos frames mostrou componentes de UI, mudança de estado e notebook procedural; não houve avaliação auditiva ou certificação de materiais 3D. approvals.json permaneceu vazio e nenhuma API paga ou exportação definitiva foi executada.

Em 7 de dezembro de 2026 foi executado um ensaio seguindo as skills de direção, renderização e qualidade num projeto temporário: criação, leitura dos dez arquivos de continuidade, planejamento, checkpoints com rótulos Codex → Claude → Codex e revisão 3. Os documentos criativos foram preservados. O preview da cena isolada produziu 48 frames a 24 fps, 640×360, H.264; `probe` e `qc` passaram. approvals.json permaneceu vazio. Não foram executadas APIs pagas, registro de aprovação ou exportação definitiva. A troca de rótulos no CLI verifica o registro persistente; a descoberta e execução pelos dois clientes continuam pendentes. Os comandos descritos nas skills foram conferidos com a CLI implementada.

No primeiro ensaio a descoberta automática estava pendente. O teste de versão do Codex fora da sandbox e a inspeção dos links passaram; eles têm alcance menor que a execução de uma skill dentro de uma sessão real. Não iniciamos sessões de inferência pagas para testar descoberta. Em cada cliente, confira as skills numa sessão interativa e registre resultado e versão no manifesto, sem confundir o teste de rótulos do CLI com a alternância real dos agentes.

Na inclusão de `knowledge-curator`, os 18 entrypoints e 36 links em checkout temporário passaram na verificação de formato e instalação. Um ensaio em cópia do vault confirmou resultados e trechos limitados, filtros por estado/categoria, ausência de log por padrão, uso optado com hash da consulta e relatório de maturidade salvo somente com `--output`. Tokens do contexto permaneceram desconhecidos e RAG permaneceu desabilitado. O escopo é recuperação textual local, sem comprovar ganho semântico ou descoberta interativa da skill.


## Instalação e descoberta atuais

O manifesto contém 33 skills. O sincronizador verificou os 66 links. A API de controle do Codex listou as 33 com origem em shared-skills e o Claude Code reconheceu os 33 comandos após inicialização. O ensaio de continuidade verificou os arquivos compartilhados. A tomada de decisões criativas pelo modelo em duas sessões consecutivas ainda exige avaliação por produção. [Resultado dos dois clientes](client-skills-test.json).

```bash
.venv/bin/python scripts/check_client_skills.py
```

## Skills de Instagram (terceiros)

Nove skills de [sergebulaev/instagram-skills](https://github.com/sergebulaev/instagram-skills) 1.0.36 (MIT, commit `449b179`) foram adicionadas, totalizando 42 skills e 84 links, reconhecidas pelos dois clientes. O pacote fica intacto em `shared-skills/vendor/instagram-skills/` porque as skills dependem de `../../references`, `lib` e `scripts`; o campo `source` do manifesto aponta para cada pasta e `instagram-skills.lock.json` guarda os hashes, conferidos em teste.

| Skill | Uso |
|---|---|
| ig-caption-writer | Legenda de post ou Reel |
| ig-carousel-planner | Carrossel slide a slide |
| ig-hook-extractor | Fórmula de gancho de um post de referência |
| ig-hashtag-strategist | 3–5 hashtags dimensionadas |
| ig-humanizer | Revisão de texto e auditoria pré-publicação |
| ig-content-planner | Plano semanal |
| ig-repurposer | Adaptação de outras plataformas |
| ig-profile-optimizer | Auditoria de perfil |
| ig-audience-insights | Nicho e perfis via Apify |

Para atualizar, revise o diff do upstream, substitua os arquivos, regenere o lock e repita os testes. Não importe o CLAUDE.md/AGENTS.md do upstream: são regras de manutenção do repositório do autor.

## Estilos e edição por fala

`style-learning`, `semantic-video-editing`, `smart-cutting`, `motion-effects` e `brand-style-guide` elevam o total a 47 skills e 94 links, reconhecidos pelos dois clientes. `brand-style-guide` parte do resultado de `brand-analysis`; `semantic-video-editing` usa `smart-cutting` e `motion-effects`. `multi-angle-editing`, para câmera parada, veio depois e leva o total a 48 skills e 96 links. A descoberta foi testada; o uso das instruções por um agente em produção real está pendente.
