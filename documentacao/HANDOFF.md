# Handoff compartilhado — 2026-12-07

Leia STUDIO.md, STATUS.md e ROADMAP.md. Nenhuma decisão necessária à continuidade depende da conversa.

1. Ative `.venv` ou use `.venv/bin/python`. Instalação: `uv sync --frozen --python /usr/bin/python3`; uv.lock fixa dependências. Binários externos estão nos relatórios de ambiente.
2. Confira `python3 scripts/sync_skills.py --check`: 48 skills por agente, 96 links. `scripts/check_client_skills.py` confere a descoberta nos dois clientes. Skills de terceiros ficam em `shared-skills/vendor/`, sem modificação, com lock de hashes. Preserve conflitos e configurações locais.
3. Consulte `knowledge-search`, HOME e notas relevantes antes de adicionar técnicas ou ferramentas. `knowledge-check` e `knowledge-maturity` verificam a base; `rag-search` é o piloto de RAG textual, híbrido com `embeddinggemma:300m` no Ollama; sem o modelo, usa BM25 e avisa. Resultados e próximos passos em RAG_STRATEGY.
4. Para projetos existentes, execute status/validate/plan e leia os dez arquivos. Os cinco `demo-*` são fixtures sem aprovação. As quatro `proposta-*` foram aprovadas e exportadas localmente; mudanças em storyboard, timeline ou assets exigem nova aprovação. Essa aprovação não autoriza publicação.
5. `.venv/bin/python -m unittest discover -s testes -v` é a verificação do núcleo. VALIDACAO.md descreve o último resultado e os limites; não trocar testes mock por alegação de validação remota.
6. `projetos/e-se-um-real-por-segundo` teve a r3 aprovada e exportada, com a voz Eduardo e 34,8s. O áudio veio do modelo de testes: antes de uso comercial, confirmar a licença, gerar no modelo pago e pedir nova aprovação. O player do VS Code não reproduz AAC: para revisar nele, gerar uma cópia com áudio MP3. Não baixar modelos grandes ou ativar despesas sem autorização.
7. Voz remota: o usuário preenche `FISH_API_KEY` e/ou `ELEVENLABS_API_KEY` no `.env` local. Depois, `voice-status`, `voice-list` e `voice-estimate`; `voice-generate` só após autorização de custo, voz e texto. `fonte/montar.py` do Reel lê `voz.json` e recusa falas maiores que a cena.
8. Edição por fala: siga `workflows/talking-head/`; com câmera parada, use também `multi-angle-editing`. Próximo passo é uma gravação real do usuário e um demonstrativo de `tutorial-em-passos` para aprovação. `catalogo.json` e previews de efeitos são gerados por `effect-previews`; mude o código, não o catálogo.
9. Vozes locais: o usuário quer testar Chatterbox e VoiceStudio no outro computador. Siga a seção de vozes locais em INTEGRACOES, confirme os downloads com ele e compare com a voz Eduardo usando o mesmo roteiro.
10. Novos ângulos na GPU de 12 GB do usuário: siga [VARIOS_ANGULOS](VARIOS_ANGULOS.md). Faltam os dados do PC e o sim para o download de 35 a 40 GB; o PR 8 espera o primeiro teste real.

## Decisões e cuidados

MASTER_PROMPT preserva o original como prefixo integral e anexa as extensões. `master-prompt-provenance.json` registra hashes. MOTION_GRAPHICS_PROMPTS foi preservado; os quatro originais foram separados com crédito @o.bonatti.

Não sobrescrever produção existente. `checkpoint` preserva PROJECT/TASKS/DECISIONS/storyboard, mas atualiza STATUS/HANDOFF gerados. Em falha, conferir lock/PID e recuperar journal com recover. Assets e previews são ignorados pelo Git; para outra máquina transportar mídia separadamente e validar hashes.

O driver NVIDIA responde, com 4 GiB de VRAM, validado com Three.js no Chrome/Vulkan, sem teste de modelos de IA. Relatórios de ambiente anteriores registram a falha antiga. Runtimes isolados ficam em `ferramentas/vendor/`, fora do Git; em outra máquina, reinstale pelos scripts de `ferramentas/` e `scripts/`. Não atualizar o FFmpeg do sistema nem executar setup upstream com reset automático.

O Blender renderiza em CPU sem denoiser; a causa do antigo frame preto está em INTEGRACOES. O renderer CPU de motion usa geometria própria, não materiais físicos. Análise de vídeo só extrai evidências e cortes candidatos; câmera, estética e áudio exigem interpretação explícita.

Maturidade: corpus pequeno, sem métricas reais de dificuldade/tokens, recomendação de continuar texto. Atualize estratégia/relatório ao concluir cada fase ou crescer a base. Nenhum cron ou plugin comunitário foi instalado.
