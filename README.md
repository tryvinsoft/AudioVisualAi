# AudioVisualAi

AI Video Production Studio: infraestrutura audiovisual modular que Codex e Claude Code operam no mesmo repositório. Skills, scripts, timeline, conhecimento e projetos são compartilhados. [STUDIO.md](STUDIO.md) contém as regras comuns; [MASTER_PROMPT.md](MASTER_PROMPT.md) preserva a especificação e extensões.

A versão inicial produz previews e montagens reais por FFmpeg, quatro estudos programáticos de motion graphics, legendas e relatórios técnicos. Ela também mantém continuidade entre agentes e um Vault Obsidian com busca textual. Animação avançada de personagens, geração FLUX/LTX, lip sync, vozes reais e qualidade publicitária final ainda exigem integrações/testes descritos no [roadmap](ROADMAP.md).

## Instalação e configuração

Requisitos do núcleo: Python 3.10+, [uv](https://docs.astral.sh/uv/getting-started/installation/), FFmpeg e FFprobe com libx264/drawtext. A implementação foi exercitada em Linux com FFmpeg 4.4.2. O lock fixa dependências Python e checksums; binários externos dependem do ambiente documentado pelo doctor.

```bash
uv sync --frozen --python /usr/bin/python3
source .venv/bin/activate
python3 -m studio doctor
python3 scripts/sync_skills.py
python3 scripts/sync_skills.py --check
python3 -m unittest discover -s testes -v
```

Em outros sistemas, substitua `/usr/bin/python3` pelo Python 3.10+ disponível. Se o cache padrão do uv estiver protegido, use `--cache-dir /tmp/ai-video-studio-uv-cache`. O instalador não baixa modelos, não instala clientes de agente e não altera FFmpeg do sistema. Skills usam symlinks; consulte [instalação e limites](documentacao/SKILLS.md) para destinos explícitos e conflitos. Reinicie/abra uma sessão do cliente para conferir descoberta.

Copie `.env.example` para `.env` local se útil e exporte somente as variáveis necessárias; o núcleo não lê `.env` automaticamente. Não inclua chaves, amostras privadas ou modelos no Git. TTS remoto bloqueia chamadas por padrão e só pode ser ativado após autorização de custo; veja [adaptadores](core/studio/adapters/README.md). Nenhuma chave é necessária para os testes locais.

## Usar com Codex e Claude Code

Abra o cliente na raiz deste repositório. Codex recebe `AGENTS.md`; Claude recebe `CLAUDE.md`, que importa as regras centrais. As skills vêm da mesma pasta `shared-skills/`, exposta em `.agents/skills/` e `.claude/skills/`. Codex pode invocar `$video-director`; Claude, `/video-director`.

Exemplo de tarefa para qualquer agente: “Leia STUDIO, consulte o conhecimento e retome projetos/minha-producao usando o estado do repositório”. A troca de cliente preserva documentos e scripts; conversas privadas e memórias internas não são o mecanismo de continuidade. Transportar o projeto para outra máquina exige também copiar mídia ignorada pelo Git.

## Iniciar e continuar uma produção

```bash
python3 -m studio init minha-producao --title "Minha produção" --idea "Ideia ou briefing"
python3 -m studio status projetos/minha-producao
python3 -m studio plan projetos/minha-producao
python3 -m studio validate projetos/minha-producao
python3 -m studio checkpoint projetos/minha-producao --agent codex --stage briefing --summary "Briefing registrado; referências pendentes" --next "Pesquisar referências e desenvolver roteiro"
```

Na próxima sessão, execute status e leia os dez arquivos de continuidade antes de trabalhar. Use `--agent claude` ao registrar trabalho desse cliente. Atualize TASKS, DECISIONS e documentos criativos manualmente; STATUS/HANDOFF são gerados pelo checkpoint. Uma etapa registrada não significa que todas as suas tarefas foram aprovadas. [Arquitetura e recuperação](documentacao/ARQUITETURA.md).

Para testar a infraestrutura sem recursos externos:

```bash
python3 -m studio demo meu-teste
python3 -m studio render projetos/meu-teste
python3 -m studio render projetos/meu-teste --scene s02
```

O comando retorna o caminho do MP4, QC e legendas. Cada saída tem nome único. Inspecione com `python3 -m studio probe CAMINHO.mp4` e `python3 -m studio qc CAMINHO.mp4`. O teste sintético contém títulos móveis e um tom, sem narração; não é demonstração da qualidade criativa final.

Apresente o storyboard e receba autorização humana antes da produção definitiva. Só depois registre-a com `approve PROJETO --by human --reference "referência à autorização recebida"`. `render PROJETO --final` exige aprovação atual. Modificar storyboard, timeline ou catálogo invalida a autorização; `approve --revoke` registra revogação. Nunca preencha esse comando com aprovação presumida.

## Motion graphics e referências

```bash
python3 -m studio motion-select --idea "Comercial de software com interface animada"
python3 -m studio motion-init meu-motion --title "Estudo de interface" --idea "Comercial de software" --duration 2 --fps 24 --width 320 --height 180
python3 -m studio motion-prepare projetos/meu-motion
```

Sem overrides, cada workflow usa o formato/duração de referência. Para um estudo leve, os overrides acima reduzem a carga. Escolha explícita com `--template editorial-documentary|ecommerce-commercial|software-advertisement|product-3d`. Fontes editáveis estão em `timeline.json`, `scenes[].motion`; [templates](workflows/motion-graphics/README.md) descrevem direção, sequência, entradas e limites. Os [quatro prompts originais](referencias/prompts/motion-graphics/README.md) mantêm autoria e crédito de @o.bonatti. Previews são estudos sintéticos, sem marcas, funcionalidades ou fatos históricos reais.

```bash
python3 -m studio reference-analyze referencia-local.mp4 --output-dir /tmp/analise-referencia
python3 -m studio add-asset projetos/minha-producao clip.mp4 --id tomada --kind video --source "Arquivo próprio" --license "original"
```

A análise gera frames, contact sheet, cortes candidatos e propostas de storyboard/timeline; interpretação artística e áudio continuam pendentes. O importador preserva o original e copia até 100 MiB. Para marcas, preencha [BRAND.md](modelos-de-projetos/BRAND.md) com evidências e recursos autorizados.

## Editar uma gravação falada

```bash
.venv/bin/python studio.py style-list
.venv/bin/python studio.py transcribe gravacao.mp4 transcricao
.venv/bin/python studio.py edit-init minha-edicao --title "Minha edição" --video gravacao.mp4 --transcript transcricao/transcript.json --source "Gravação própria" --license "Própria" --sheet tutorial-em-passos
.venv/bin/python studio.py render projetos/minha-edicao
```

O resultado é uma proposta com storyboard, motivos e pendências. O [workflow de fala](workflows/talking-head/README.md) explica cada etapa. Efeitos: `effect-list` e [previews](biblioteca/efeitos-visuais/).

Gravou com uma câmera parada? `angle-plan` calcula vários ângulos por recorte e `edit-init --angles` monta com eles. `refilm-plan` prepara trechos e prompts para refilmagem por IA, sem enviar nada; com `--engine local`, prepara para uma GPU própria de cerca de 12 GB, ainda sem teste real. O guia [Vários ângulos](documentacao/VARIOS_ANGULOS.md) compara os caminhos. Detalhes na skill [multi-angle-editing](shared-skills/multi-angle-editing/SKILL.md).

## Conhecimento e Obsidian

Abra a pasta `conhecimento/` como Vault no Obsidian e comece por [HOME](conhecimento/HOME.md). Os arquivos também funcionam sem Obsidian. [Configuração e avaliação de plugins](documentacao/OBSIDIAN.md); nenhum plugin comunitário é obrigatório.

```bash
python3 -m studio knowledge-search "iluminação produto 3D" --limit 5
python3 -m studio knowledge-check
python3 -m studio knowledge-maturity --output documentacao/knowledge-maturity.json
```

Consulte antes de implementar, reutilize técnicas/erros e registre resultados depois dos testes. Notas têm YAML, status de evidência e links. Templates ficam no Vault; Canvas complementa a timeline. Busca é textual e local. `--record` registra apenas métricas locais de consulta de forma explícita; tokens/dificuldade não são inventados. O piloto de RAG textual (`rag-search`, `rag-index`, `rag-status` e `rag-eval`) está descrito na [estratégia](documentacao/RAG_STRATEGY.md); Graph RAG e multimodal continuam planejados.

## Adicionar ferramentas e skills

Consulte o [catálogo oficial pesquisado](documentacao/INTEGRACOES.md) e `ferramentas/manifest.json`. Fixe versão/commit/licença, revise scripts, isole dependências e implemente adaptador em core/studio. Execute teste real antes de marcar integração validada; mock não valida um fornecedor ao vivo. Não baixe pesos grandes nem ative serviço pago sem autorização.

As nove skills `ig-*` cobrem legenda, carrossel, hashtags e planejamento para Instagram em modo rascunho. [Uso e limites](documentacao/SKILLS.md#skills-de-instagram-terceiros).

Crie uma skill concreta em shared-skills/NOME/SKILL.md com name/description, registre dependências/estado/testes no manifesto e execute sync/check. Reutilize scripts do núcleo; adapte só a camada de descoberta dos agentes. [Status](documentacao/STATUS.md), [handoff](documentacao/HANDOFF.md) e [resultados de testes](documentacao/VALIDACAO.md) registram a situação atual e próximos passos.
