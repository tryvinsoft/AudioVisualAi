# Decisões técnicas — 2026-12-07

1. **Núcleo independente de fornecedor:** CLI Python e formatos abertos compartilhados. Alternativa rejeitada: pipelines separados por agente, que divergiriam em estado e ferramentas.
2. **Começar em CPU:** i5-12500H, RAM total 7,5 GiB, disco inicial 3,3 GiB livre; RTX 3050 Mobile detectada, driver falha e VRAM desconhecida. Sem pesos, browsers ou instalações volumosas. Não alterar o driver/sistema nesta tarefa.
3. **Reutilizar FFmpeg 4.4.2:** filtros disponíveis foram consultados e exercitados. Não substituir `/usr/bin` para satisfazer Lemo. Requisitos upstream de FFmpeg7+/Python3.11+ e novas versões de yt-dlp ficam isolados e pendentes.
4. **Dependências mínimas:** jsonschema, Pillow e PyYAML em `.venv`, com versões/checksums em uv.lock. Não incluir SDK de agente ou de TTS só para efetuar REST.
5. **Skills por symlink:** fontes únicas em shared-skills, formato comum name/description. Instalação preserva conflitos e relata indisponibilidade. Diretório Codex protegido exigiu execução autorizada do sincronizador fora da sandbox; links foram criados, sem alterar permissões.
6. **Continuidade explícita:** manifest/checkpoints mais documentos humanos; lock, journal e escrita atômica. Criatividade e tarefas não são sobrescritas pelo checkpoint. Recuperação de falha foi testada por interrupção simulada.
7. **Frames inteiros e eventos declarativos:** precisão compartilhada e seleção parcial de cenas. FPS racional e adaptadores avançados permanecem pendentes; schema não implica backend existente.
8. **Aprovação por versão concreta:** hash de storyboard/timeline/catalogo e referência humana; alterações invalidam o registro. Testes de aprovação usam apenas fixtures temporárias, claramente identificadas; demos do repositório continuam sem aprovação.
9. **Motion leve e editável:** quatro composições CPU com técnicas programáticas e geometria projetada. Nenhuma campanha real, geografia histórica ou funcionalidade de marca foi inventada. PBR/DOF físicos não são alegados sem Blender executado.
10. **Vault único, RAG futuro:** conhecimento/ é Obsidian + Markdown/Git com YAML e pesquisa textual. Não instalar plugins comunitários, embeddings ou índices vetoriais. Reavaliar por evidência de uso/recuperação e a cada fase; volume de notas não basta.
11. **Conteúdo e serviços externos:** scripts de setup de terceiros foram inspecionados, mas não executados. Fish/ElevenLabs têm contratos mock testados e guardas de custo; geração real permanece pendente de autorização, chave e voz. Não adivinhar ID Mario - Excited.
12. **Skills de Instagram como pacote intacto:** sergebulaev/instagram-skills foi fixado por commit e hashes em `shared-skills/vendor/`, e o instalador aceita `source` restrito a `shared-skills/`. Alternativas rejeitadas: reescrever caminhos internos (dificulta atualização) e instalar o plugin separadamente em cada cliente (versões divergentes). Publicação permanece manual até autorização e credenciais.
13. **Voz remota com teto e sem cobrança dupla:** `voice-generate` exige aprovação atual, `--max-usd` e `--allow-paid`, registra cada fala ao recebê-la e reaproveita as já pagas. O `.env` só é lido quando indicado por `--env-file`, e apenas as variáveis de voz. Alternativa rejeitada: SDKs dos fornecedores, desnecessários para REST.
14. **Folha separada da identidade:** a folha define edição e a identidade define marca, ambas com schema. Alternativa rejeitada: um arquivo por combinação, que multiplicaria cópias.
15. **Efeitos em Python e Pillow sobre frames:** uma implementação serve à CLI e à timeline, sem dependência nova e com resultado reproduzível. HyperFrames, Three.js e Blender continuam para cenas que pedem navegador ou 3D. Custo: composição em CPU, limitada a 1080p.
16. **Áudio decide onde cortar, texto decide o quê:** tempos de palavra do Whisper tiny erraram até 1 s e são realinhados à fala medida.
17. **Regras para menções explícitas, agente para sentido:** o plano registra motivo e descarte de cada inserção. Alternativa rejeitada: chamar um modelo dentro do núcleo.
17a. **Vários ângulos por recorte como padrão, IA só preparada:** o recorte é grátis, mantém fala e rosto reais e roda no host. A refilmagem por IA custa por segundo, envia o rosto a terceiros e pode alterar a pessoa; fica pronta em arquivos e depende de autorização.
18. **`software-commercial` aponta para o workflow existente**, em vez de criar outra versão.
19. **RAG textual antecipado:** por decisão do usuário, o piloto começou antes dos sinais de necessidade da decisão 10. Índice SQLite/FTS5 derivado e embeddings por Ollama local, sem dependência nova. Alternativa adiada: banco vetorial dedicado, sem necessidade demonstrada no volume atual. Busca híbrida com `embeddinggemma:300m` adotada após comparar três modelos: 45 de 54 acertos entre os cinco primeiros, contra 29 do BM25.
20. **Vozes locais por um contrato único:** VoiceStudio e Chatterbox usam `/v1/audio/speech` em loopback. O Chatterbox roda em ambiente próprio, com um servidor pequeno, para não levar PyTorch ao núcleo. Só entram modelos com licença dos pesos conferida. Alternativa rejeitada: usar o motor ativo do VoiceStudio, que pode ser o não comercial.

## Agência multiagentes — 2026-12-07

Contexto em [AGENCIA_AUDITORIA](AGENCIA_AUDITORIA.md). As decisões 21 a 25 e 28 já têm código; as demais orientam as próximas fases e podem mudar com a revisão do usuário.

21. **Agente é papel, não processo próprio:** permissões, entradas e saídas ficam em `workflows/agencia/agency.json`; Claude Code ou Codex executa. Alternativa rejeitada: framework de agentes ou SDK no núcleo, que prenderia o estúdio a um fornecedor e duplicaria as skills. Consequência: nada roda sozinho até existir execução agendada e restrita.
22. **Um schema para todos os contratos:** tipos compartilhados em `agency.schema.json`, validados por nome. Alternativa rejeitada: um arquivo por contrato, com definições repetidas.
23. **Referência por versão e hash:** um documento alterado vira nova versão e não herda revisão ou aprovação. Estende a decisão 8.
24. **Sem campo para métrica privada de concorrente:** o schema recusa gasto, receita, conversão e ROAS de terceiros, em vez de confiar só na instrução.
25. **Resultado externo desconhecido para o fluxo:** `uncertain` exige conferência e nunca repete sozinho. Alternativa rejeitada: repetição automática, que poderia duplicar post ou cobrança. Estende a decisão 13.
26. **SQLite para a fila, JSON para os documentos:** transações e chave única sem serviço novo; arquivos continuam legíveis e versionáveis. Alternativas rejeitadas: Redis, Celery ou Temporal, desnecessários em uma máquina; só arquivos, que tornam frágil a disputa por tarefas.
27. **Coleta assistida onde não há API permitida:** a API da Biblioteca de Anúncios não cobre anúncios comerciais só do Brasil, e a Research API do TikTok exclui uso comercial. Alternativa rejeitada: raspagem como padrão, pelo risco de violar termos e pela fragilidade.
28. **Critério não avaliado impede aprovação:** o Revisor não recebe nota presumida para som ou outro aspecto que não percebe.
29. **Buffer antes das APIs de publicação:** o canal já está ligado e dispensa aplicativo próprio. Custo: só o Claude alcança o conector; o recibo no repositório mantém a continuidade.
30. **Remotion não entra agora:** não há uso no repositório e HyperFrames, Three.js e o motor próprio atendem. Reavaliar diante de um caso concreto, conferindo a licença.
31. **Autonomia cresce por evidência:** padrão assistido; níveis superiores dependem de processos restritos, política aprovada e histórico.
