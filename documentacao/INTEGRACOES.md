# Integrações externas

Pesquisa documental em **2026-12-07**. Este catálogo identifica projetos e contratos oficiais; não equivale a um teste de produção. O manifesto em `ferramentas/manifest.json` separa presença no ambiente, pesquisa, implementação e validação.

O host tem Python 3.10.12, Node 24.21.0, FFmpeg/FFprobe 4.4.2 e yt-dlp 2022.04.08. Há aproximadamente 2 GiB livres e 7,5 GiB de RAM; a RTX 3050 Mobile tem 4 GiB de VRAM e o driver NVIDIA 595.112.07 responde, sem carga validada na GPU. Esses dados justificam começar com composição em CPU. Pesos, browsers e ambientes externos serão compartilhados, nunca duplicados por produção.

## Política de instalação

Instalar cada ferramenta em ambiente isolado. Antes de executar: fixar release/commit, ler licença, pacote, scripts de instalação e ações de rede; registrar revisão, checksum e dependências resolvidas no manifesto. Não rodar comandos `curl | sh`, atualizações automáticas nem instaladores upstream que alterem outros projetos. Os comandos abaixo são interfaces documentadas, **não foram todos executados**. Versão não resolvida significa instalação pendente, nunca autorização para usar `latest` silenciosamente.

Dependências leves do núcleo são instaladas pelo procedimento do README. Checkout externo deve ficar em `ferramentas/vendor/<nome>/`, ignorado pelo Git, sem alterações no código de terceiros. Adaptadores e conversores de timeline pertencem ao núcleo do estúdio. Só marcar uma integração como validada depois de gerar/importar um artefato real, inspecioná-lo e registrar o resultado e a versão.

## Voz e transcrição

### Fish Audio

Serviço TTS/ASR: chave `FISH_API_KEY` em ambiente, sem SDK obrigatório para REST. `POST https://api.fish.audio/v1/tts`, autenticação Bearer, cabeçalho `model` explícito e JSON com `text`, `reference_id`, `format`. A referência de voz é um ID real da conta; envio direto de amostras exige MessagePack. Documentação recomenda `s3-pro`; existe `s3-pro-free` para desenvolvimento sujeito a fair use. Há divergência entre páginas sobre o modelo padrão: o adaptador sempre deve enviá-lo. [Contrato TTS](https://docs.fish.audio/api-reference/endpoint/openapi-v1/text-to-speech).

O recurso “AI Coding” é uma coleção oficial de skills, não um novo motor: `fish-audio-sdk`, `fish-audio-api`, `fish-audio-agents`. O quickstart documenta `npx skills add https://docs.fish.audio`; inspecionar e fixar a versão do instalador e os arquivos antes de usar. [Coding Assistants](https://docs.fish.audio/developer-guide/resources/agent-quickstart).

Preço de referência: `s3-pro` US$15/milhão de bytes UTF-8; `s3-pro-free` US$0 sob limites; `drama-3` US$50/milhão fora de promoção. Contar bytes, não caracteres. Estimar cada requisição e registrar autorização antes do serviço pago. [Preços](https://docs.fish.audio/developer-guide/models-pricing/pricing-and-rate-limits.md). API é serviço sujeito aos termos da conta; isso não concede licença aos pesos do [Fish Speech local](https://github.com/fishaudio/fish-speech). Validação pendente de chave, voz autorizada, orçamento e inspeção do áudio. Alternativa: ElevenLabs ou narração fornecida pelo usuário.

**Comandos (Fish e ElevenLabs):** `voice-status`, `voice-list`, `voice-estimate` e `voice-generate`, descritos no [README dos adaptadores](../core/studio/adapters/README.md). Em 2026-12-07 a busca pública de vozes da Fish foi executada de verdade, sem chave; o saldo da Fish também foi consultado. Síntese real executada na Fish: 21 falas em três vozes licenciadas; na ElevenLabs, ainda não. **Cobrança inesperada:** com `model: s3-pro-free`, o saldo caiu de US$ 0,997120 para US$ 0,978805, exatamente o preço do `s3-pro` para 1.221 bytes. O cabeçalho foi conferido e a causa é desconhecida; o débito aparece com atraso. Depois, 391 bytes em `s3-pro` debitaram US$ 0,01173, o dobro da tabela. Os dois casos são compatíveis com um adicional de US$ 15 por milhão de bytes para vozes licenciadas, hipótese não confirmada na documentação. Um terceiro teste, de 390 bytes em `s3-pro-free`, debitou os US$ 0,00585 previstos por ela. O estúdio agora soma esse adicional à estimativa. `voice-list --provider fish --licensed` mostra só vozes cujos direitos a Fish declara ter obtido do titular: 35 em português nessa data. O [plano gratuito](https://fish.audio/plan/) limita o uso a projetos pessoais e não comerciais, e `s3-pro-free` é para testes. Não foi confirmado se crédito avulso de API dá direito comercial. Entre as vozes em português mais usadas da Fish há nomes de pessoas reais e personagens: não usar sem direito comprovado. O `drama-3` está em promoção até 2026-12-14, mas a estimativa usa o preço cheio.

### ElevenLabs

No plano gratuito, vozes da Voice Library não podem ser usadas pela API. Os [termos](https://elevenlabs.io/terms-of-use) (seção 1(c), atualizados em 2026-10-09) limitam o plano gratuito a uso não comercial; a licença comercial começa no Starter. Não há confirmação de que assinar depois libere áudios gerados no gratuito: gerar a versão comercial já no plano pago. Em 2026-12-07, chave, saldo e lista de vozes foram consultados de verdade; a conta gratuita tem 21 vozes prontas, todas rotuladas em inglês. Síntese ainda não testada. [Preços](https://elevenlabs.io/pricing/api).


REST `POST https://api.elevenlabs.io/v1/text-to-speech/{voice_id}` com `xi-api-key`, JSON `text` e `model_id`. SDKs oficiais existem, mas REST evita dependência para a primeira integração. Vozes são referenciadas por ID; **não há ID confirmado para “Mario - Excited”** neste ambiente. Consultar a biblioteca da conta antes de selecionar. [Introdução](https://elevenlabs.io/docs/overview/intro), [endpoint TTS](https://elevenlabs.io/docs/api-reference/text-to-speech/convert).

A página comercial consultada anuncia TTS v4/v3 a US$0,08/1.000 caracteres e Flash/Turbo a US$0,04/1.000; confirmar plano, modelo, impostos e termos antes de cada orçamento. Créditos e direitos comerciais dependem da contratação; não confundir licença de SDK com licença de voz. [Preços API](https://elevenlabs.io/pricing/api). Testes reais de TTS, alinhamento, STT e SFX pendentes; alternativa Fish Audio. Clonagem requer amostras e consentimento do titular, guardados fora do Git.

### Vozes locais: VoiceStudio e Chatterbox

Alternativas sem tarifa à Fish e à ElevenLabs, guardadas por decisão do usuário em 2026-12-07 para o outro computador dele, com mais memória. **Nada foi instalado nem sintetizado:** o cliente e o servidor passaram em testes com voz simulada. A Fish com a voz Eduardo continua como padrão.

| | Chatterbox pt-BR | VoiceStudio |
|---|---|---|
| O que é | Modelo de voz feito para português do Brasil | Aplicativo com vários motores de voz |
| Uso comercial | Sim: código e pesos MIT | Depende do motor: `voxcpm2` sim (Apache-2.0); `omnivoice`, o padrão do aplicativo, **não** (CC-BY-NC) |
| Clonagem | Sim, por um WAV curto | Sim, por perfis criados no aplicativo |
| Espaço | Cerca de 3,2 GB de pesos, mais o PyTorch | Cerca de 10 GB, mais 5 GB do VoxCPM2 |
| Placa de vídeo | Requisito não publicado; medir no teste | 8 GB ou mais recomendados; CPU funciona, mais lenta |
| Observação | Marca d'água inaudível em todo áudio | O aplicativo é AGPL-3.0 |

Nos dois, a qualidade em português brasileiro ainda precisa ser ouvida. Antes de instalar, o Chatterbox pode ser ouvido na [demonstração oficial](https://huggingface.co/spaces/ResembleAI/Chatterbox-Multilingual-TTS-pt-br); não envie gravações privadas, pois ela roda no servidor deles. Clonar exige autorização do titular da voz. Não clonar a voz Eduardo a partir dos áudios da Fish sem direito comprovado.

**Instalar o Chatterbox no outro computador.** Requer FFmpeg, uv e autorização para os downloads. O ambiente é separado do `.venv`:

```bash
uv venv ferramentas/vendor/chatterbox --python 3.11
uv pip install --python ferramentas/vendor/chatterbox/bin/python "chatterbox-tts @ git+https://github.com/resemble-ai/chatterbox@ab55923c27757c90cfcc407baa57dc25a7d25217"
ferramentas/vendor/chatterbox/bin/python scripts/chatterbox_server.py --download --voices-dir /pasta/privada/vozes
```

Depois do primeiro uso, omita `--download`. Sem placa NVIDIA, use `--device cpu`. Cada WAV da pasta vira uma voz com o nome do arquivo (letras sem acento, números, `-` e `_`); `default` é a voz que acompanha o modelo. Cada fala tem até 300 caracteres. O pacote fixa PyTorch 2.6, que pode não reconhecer placas NVIDIA mais novas que ele.

**Instalar o VoiceStudio no outro computador.** Em 2026-12-07, a conta original `debpalash` estava fora do ar no GitHub e o [espelho](https://github.com/VoiceStudio-Labs/VoiceStudio), indicado pelo [site do autor](https://voicestudio.sh/blog/repo-mirror), tinha sido criado no mesmo dia. Antes de instalar, confirme que a situação foi esclarecida. Siga o [guia de Linux](https://github.com/VoiceStudio-Labs/VoiceStudio/blob/main/docs/install/linux.md), instale o motor VoxCPM2 pelo catálogo de modelos e crie o perfil de voz no aplicativo. A API local responde em `127.0.0.1:3900` sem chave; a instalação por Docker pode exigir chave, que o adaptador não envia.

**Usar com o estúdio:**

```bash
python3 -m studio voice-status --provider chatterbox
python3 -m studio voice-list --provider chatterbox
python3 -m studio voice-generate projetos/NOME --provider chatterbox --script falas.json --voice-id default --output-dir .cache/NOME/voz-local
```

Troque por `--provider voicestudio` para o outro. `--max-usd` e `--allow-paid` não se aplicam, mas a aprovação do projeto continua obrigatória. A licença dos pesos aparece em `voice-estimate` e fica em `voz.json`. O adaptador só fala com o próprio computador. Se o estúdio estiver em uma máquina e a voz em outra, abra um túnel, por exemplo `ssh -L 3901:127.0.0.1:3901 usuario@outro-pc`.

**Falta testar:** instalação, memória usada, tempo por fala, pronúncia e comparação às cegas com a Fish usando o mesmo roteiro.

### Whisper

Transcrição local funcional usa agora [whisper.cpp](https://github.com/ggml-org/whisper.cpp), release **1.9.6**, commit `96ec4d9823e9d0211944172da35f9f29134af990`, compilada em CPU com CMake/Ninja/GCC e duas tarefas. A versão Python [openai/whisper](https://github.com/openai/whisper) continua não instalada: a alternativa C++ evita PyTorch neste host. Código e pesos Whisper são MIT; o tiny multilíngue convertido ocupa **77.691.713 bytes**. Não usar `.en` para português. Source, modelo e binário yt-dlp têm checksums no lock `ferramentas/essential-tools.lock.json`; recursos ficam ignorados em vendor/models.

```bash
python3 scripts/install_essential_tools.py --download --build --tool whisper-cpp
python3 -m studio transcribe audio-local.wav /tmp/transcricao-nova --language pt
python3 scripts/validate_essential_tools.py --download-cc0 --report /tmp/prova-nova.json
```

O adaptador `whisper_cpp_transcribe` normaliza áudio via FFmpeg para mono16kHz, executa CPU2threads sem downloads e entrega JSON normalizado/bruto, TXT, SRT e VTT em diretório novo. Modelo padrão passa por SHA256 antes da execução; `--model` aceita checkpoint ggml local explícito. O tempo limite é configurável, com teto600s, e o áudio inicial fica limitado a100MiB/600s. Não há tarifa de API.

**Teste real mínimo:** a [pronúncia “bom dia” de André Koehne, CC0](https://commons.wikimedia.org/wiki/File:Pt-br_(Koehne)-bom_dia.mp3), 40.367bytes/2,496s, retornou “Bom dia!”, idioma pt, WER normalizada0 para **duas palavras**, em0,855s; formatos e timestamps foram conferidos objetivamente. Prova em `essential-tools-live.json`. Isso não valida acurácia geral, diarização nem alinhamento por palavra. Um experimento separado com eSpeakPT11,6s falhou com WER1,4286 (`whisper-tiny-synthetic-experiment.json`); revisão humana das transcrições permanece obrigatória. Nenhum áudio foi ouvido pelo agente. Alternativas: modelo maior mediante recursos/autorização, áudio/transcrição do usuário ou ASR remoto com orçamento.

## Direção e motion graphics

### Lemo-Opuscar

Repositório indicado confirmado: [lemomo-ai/lemo-opuscar](https://github.com/lemomo-ai/lemo-opuscar). Biblioteca de estilos e ferramentas de render por código; plugin Claude e pasta `plugin/skills/lemo-opuscar/` portável para outros agentes. Release documental observada: v2.0.0. Licenças são granulares: código MIT, Markdown/prompts CC BY-NC 4.0, demos CC BY 4.0 com exceções e materiais de terceiros. Há permissão adicional para produzir filmes próprios, inclusive comerciais; revenda da biblioteca exige análise específica. [LICENSE](https://github.com/lemomo-ai/lemo-opuscar/blob/main/LICENSE).

Inspeção estática do [setup.sh](https://raw.githubusercontent.com/lemomo-ai/lemo-opuscar/main/plugin/skills/lemo-opuscar/scripts/setup.sh) revelou Node20+, Python3.11+/uv e FFmpeg7+, instalação de Chromium, npm/pip e atualização de clones gerenciados com `git reset --hard`. Não executado. FFmpeg4.4.2 do host não satisfaz o preflight upstream. Próximo passo: checkout isolado fixado em commit, sem atualização automática; renderer mínimo antes dos pacotes de voz/música. Não converter o roteiro de instalação em instrução para o agente executar sem revisão. Alternativa atual: renderer FFmpeg próprio; nenhuma fidelidade de estilo validada ainda.

### Open Higgsfield Skills

Repositório indicado confirmado: [mojomast/open-higgsfield-skills](https://github.com/mojomast/open-higgsfield-skills). Skills e scripts Python stdlib roteiam para workflows API do ComfyUI; nomes como `flux3-klein-stills` são nomes de skills, não prova da existência de um modelo com o mesmo nome. O upstream declara diversos workflows apenas verificados estaticamente. A demo documentada usou cerca de 99 GB em modelos e GPU de 96 GB. Não instalar esse conjunto no host atual. [Estado upstream](https://github.com/mojomast/open-higgsfield-skills).

Licença base MIT; arquivos derivados, modelos e workflows mantêm licenças próprias. [Licença](https://github.com/mojomast/open-higgsfield-skills/blob/main/LICENSE), [terceiros](https://github.com/mojomast/open-higgsfield-skills/blob/main/THIRD_PARTY_LICENSES.md). Próximo teste: escolher uma única rota, auditar scripts/nodes/weights, converter para nossa timeline e executar em servidor compatível autorizado. Alternativa: direção e storyboard próprios + composição determinística; sem afirmar equivalência ao pipeline generativo.

### HyperFrames

Projeto correto: [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes), Apache-2.0. HTML/animações buscáveis → vídeo via CLI/browser/FFmpeg. Comandos documentados: `hyperframes init my-video`, `hyperframes preview`, `hyperframes render`; a execução via `npx` baixa pacotes, por isso preferir binário local instalado em versão fixa. O [pacote CLI consultado](https://raw.githubusercontent.com/heygen-com/hyperframes/main/packages/cli/package.json) declara versão 0.10.17, Node>=22.19 e Puppeteer. O Node do host atende. A versão 0.10.17 está fixada em `ferramentas/browser-motion/` e gerou um clipe de 48 frames a 24fps, 480×270 ([evidência](motion-web-test.json)). Local não requer assinatura; cloud e geração de mídia podem custar. Próximo teste: composição de produção em resolução de entrega; alternativa FFmpeg procedural ou Blender.

### Piper

[Piper](https://github.com/OHF-Voice/piper1-gpl) 1.9.0, GPL-3.0, TTS local em CPU. Ambiente isolado em `ferramentas/vendor/piper-1.9.0`; voz `pt_BR-faber-medium` (61 MB, dados CC0) em `ferramentas/models/piper`, SHA-256 do modelo `75e913eb463db0b6ac7ddf68d3e4c9ac19ace36dc3b710a81039b448352b8ffc`.

```bash
uv venv --python /usr/bin/python3 ferramentas/vendor/piper-1.9.0
uv pip install --python ferramentas/vendor/piper-1.9.0/bin/python --only-binary=:all: piper-tts==1.9.0
ferramentas/vendor/piper-1.9.0/bin/python -m piper -m ferramentas/models/piper/pt_BR-faber-medium.onnx -i fala.txt -f fala.wav
```

**Executado:** sete falas do projeto `e-se-um-real-por-segundo`; Whisper tiny transcreveu a mixagem com pequenas trocas. Sem audição humana. Pouco controle emocional.

## Edição, inspeção e referências

### FFmpeg e FFprobe

Disponíveis em 4.4.2 no host; não substituídos. Interfaces oficiais: `ffprobe -v error -show_format -show_streams -of json entrada.mp4`; filtros de `trim`, `atrim`, `concat`, `overlay`, `amix`, `loudnorm`, `subtitles` e render H.264/AAC. A disponibilidade de filtros/encoders deve ser consultada no binário, não deduzida pela versão. [FFmpeg](https://ffmpeg.org/ffmpeg.html), [FFprobe](https://ffmpeg.org/ffprobe.html), [filtros](https://ffmpeg.org/ffmpeg-filters.html).

Sem tarifa de API para execução local. FFmpeg é LGPL ou GPL conforme build; o instalado declara `--enable-gpl` e libx264. Uso como processo separado evita incorporar bibliotecas ao código do estúdio; eventual redistribuição exige conservar as licenças aplicáveis. [Licença oficial](https://ffmpeg.org/legal.html). Teste de integração: fixture sintética → timeline → MP4 → decode/ffprobe/medição de áudio; relatório final do núcleo documenta o resultado. Alternativa para montagem futura: Blender/HyperFrames, preservando timeline comum.

### yt-dlp

Projeto [yt-dlp/yt-dlp](https://github.com/yt-dlp/yt-dlp). O executável Linux x86_64 oficial **2026.12.06** foi instalado isoladamente em `ferramentas/vendor/yt-dlp-2026.12.06/yt-dlp_linux`, com41.146.552bytes e SHA256 conferido contra metadata da release. O runtime embarcado evita alterar o Python3.10 do núcleo; `/usr/bin/yt-dlp`2022.04.08 foi preservado. O código principal é Unlicense; dependências embarcadas mantêm suas licenças. [Instalação oficial](https://github.com/yt-dlp/yt-dlp/wiki/Installation).

```bash
python3 scripts/install_essential_tools.py --download --tool yt-dlp
python3 scripts/validate_essential_tools.py --report /tmp/prova-yt-dlp-nova.json
```

Adaptadores selecionam o binário fixado ou override explícito `YT_DLP_BIN`, ignoram configurações pessoais e playlists, usam timeout e nunca usam shell. Metadados não baixam mídia; `ytdlp_download(..., authorized=True)` exige fonte/direito de uso confirmados, limite de tamanho e diretório novo. HTTPS é o padrão; somente testes locais podem habilitar HTTP via `allow_loopback=True` em127.0.0.1/localhost/::1.

**Validado:** CLI versão real, extractor generic, metadata e download autorizado de MP4 sintético autoral de1s servido apenas em127.0.0.1; os27.059bytes baixados têm o mesmo SHA256 da origem. Relatório `essential-tools-live.json` e testes `testes/test_essential_tools.py`. O sandbox restringe sockets; a prova completa foi executada com permissão para loopback. Isso não valida extractors YouTube/TikTok/Instagram, cookies, DRM ou mudanças de plataforma. Não há tarifa do software. Conteúdos de terceiros continuam exigindo autorização e licença; alternativa: mídia local fornecida pelo usuário.

### Openverse

API oficial: [api.openverse.org/v1](https://api.openverse.org/v1/). Consulta pública `GET /v1/audio/?q=door&license=cc0&page_size=3` e busca de imagens; autenticação opcional amplia limites. Retorna autor, URL original, licença, atribuição e duração. Cada asset exige conferir licença na fonte e registrar atribuição; licença MIT do serviço não licencia o catálogo inteiro. Respeitar 429, paginação e termos; não varrer o catálogo. Sem assinatura para consulta pública; disponibilidade de arquivos externos varia. Teste previsto: consultar até três itens sem baixar áudio e validar metadata. Alternativa: biblioteca local com proveniência. O Openverse busca imagens/áudio; vídeos são links externos, não um motor de download. [Sobre](https://openverse.org/about).

## Geração visual e 3D

### ComfyUI

Projeto oficial atual: [Comfy-Org/ComfyUI](https://github.com/Comfy-Org/ComfyUI), GPL-3.0. Instalação manual usa ambiente isolado, PyTorch compatível com driver, dependências fixadas e `python main.py`; manter bind local por padrão. [Manual](https://docs.comfy.org/installation/manual_install). API: `GET /system_stats`, `GET /object_info`, `POST /prompt`, `GET /history/{prompt_id}`, `/ws`; aceitar somente workflows API revisados. [Rotas oficiais](https://docs.comfy.org/development/comfyui-server/comms_routes).

Versão 0.3.26 instalada em perfil CPU por `ferramentas/comfyui/install-local.sh`. Executado apenas um job sem modelo (EmptyImage → SaveImage, [evidência](comfyui-palette-test.json)); não comprova geração por IA. Bloqueios atuais: disco e VRAM de 4 GiB. Usar `extra_model_paths.yaml` para pesos compartilhados quando houver instalação viável. Custom nodes executam Python de terceiros e precisam auditoria própria. Teste futuro: um job curto com modelo, seed/revisões registrados, artefato verificado. Não há tarifa no servidor local; cloud pode ser pago. Alternativa: importar assets prontos e renderizar em CPU.

### FLUX

Fabricante: [Black Forest Labs](https://help.bfl.ai/articles/7655484417-what-flux-models-are-available); não escolher modelo a partir do nome de skill de terceiros. Para stills locais, FLUX.2 [klein] 4B é Apache2.0; 9B e dev têm restrições comerciais próprias. [Licenças por variante](https://help.bfl.ai/articles/9272590838-self-serve-dev-license-overview-pricing). Documentação declara aproximadamente 13 GB VRAM para klein4B e 24 GB para 9B; estes valores não comprovam compatibilidade de variantes quantizadas. [Requisitos e API](https://help.bfl.ai/articles/7592221790-how-do-i-generate-quickly-with-flux-2-klein).

Não há pesos baixados. Integrar inicialmente por workflow ComfyUI fixado; API BFL é alternativa paga, com tarifa dependente da variante/resolução (klein4B a partir de US$0,014/imagem na consulta). Teste futuro: keyframe com seed, referência de personagem, licença/checksum e revisão visual. Alternativas leves: arte autoral, recursos licenciados, composição vetorial e Blender.

### LTX

Fabricante Lightricks: [LTX-Video](https://github.com/Lightricks/LTX-Video) aponta para [LTX-2](https://github.com/Lightricks/LTX-2) nas versões atuais. Código de inferência LTX-2 é Apache2.0; pesos LTX2.3/2.5 têm licenças Community próprias, não OSI. O [requisito oficial LTX2.5](https://docs.ltx.io/open-source-model/getting-started/system-requirements) indica Python3.12+, CUDA12.7+, GPU32GB+ VRAM, RAM32GB e 100GB livres; variantes quantizadas necessitam validação separada. O host não atende a RAM, disco nem VRAM (4 GiB).

Instalação, modelos e teste adiados. Preferir uma rota ComfyUI I2V isolada e aprovada; converter saída para asset com frames/FPS/proveniência. Local tem custo de hardware/energia; API/cloud têm preço variável e exigem orçamento. Teste futuro: clip curto, continuidade de personagem, ausência de artefatos e sincronização, sem prometer lip sync apenas por existir saída de áudio. Alternativa: animação procedural/controlada.

### Blender

[Blender](https://www.blender.org/download/) é GPL e gratuito, com [requisitos Linux](https://www.blender.org/download/requirements/) publicados de 8GB RAM mínimo, 32GB recomendado, SSE4.2 e APIs gráficas compatíveis. O host tem RAM próxima do mínimo total e bem menos disponível. Versão 3.0.1 isolada por `ferramentas/blender/install-local.sh`. **Problema resolvido:** o frame saía preto porque o Cycles liga o denoiser por padrão e este pacote não inclui OpenImageDenoise; a luz já era zero no EXR. `blender_product_scene.py` consulta `_cycles.with_openimagedenoise`, desliga o recurso e rejeita frames uniformes. Os avisos de cor não causavam o preto; Filmic segue indisponível. API Python é específica da versão; não presumir compatibilidade de scripts antigos. Teste futuro: cena com câmera, objeto animado e luz, importar MP4/frames para timeline. Alternativa: Three.js para cenários leves ou prévias procedurais; render CPU pode ser lento.

### Three.js

Projeto [mrdoob/three.js](https://github.com/mrdoob/three.js), MIT, biblioteca JavaScript 3D. Usar pacote `three` em versão exata com lock npm e browser com WebGL2; Node sozinho não comprova render. A API e exemplos mudam por revisão. Para nosso adaptador, tempo deve ser calculado do frame, sem depender de relógio real; exportar câmera/movimentos e frames/clip com a mesma taxa da timeline. Versão 0.187.0 fixada em `ferramentas/browser-motion/`; gerou um clipe de 24 frames a 12fps, 480×270 ([evidência](motion-web-test.json)). Teste futuro: cena de produção com câmera e materiais. Sem tarifa local; Chromium/headless tem consumo adicional. Alternativa: Blender Python.

## Sound design

### Real SFX

Projeto confirmado: [Clipwing/skills, skills/real-sfx](https://github.com/Clipwing/skills/tree/edbefcbc3474869e6cc1e8a7ca583b0efd0dab7e/skills/real-sfx). Commit fixado `edbefcbc3474869e6cc1e8a7ca583b0efd0dab7e`;45scripts/readmes (~1,2MB) materializados com SHA256/git-blobSHA1 no lock `ferramentas/real-sfx-source.lock.json`. É um motor de seleção/processamento/mixagem de gravações, não sintetizador. A fixture própria usa cliques sintéticos apenas para testar a engenharia. README upstream declara scripts MIT; bibliotecas de áudio mantêm termos próprios. A skill nativa não foi instalada nos agentes devido ao frontmatter YAML defeituoso; código de terceiros foi preservado.

```bash
python3 scripts/install_real_sfx.py --download
python3 scripts/install_essential_tools.py --download --tool ffmpeg-test
python3 scripts/validate_real_sfx.py --report /tmp/prova-real-sfx-nova.json
```

**Compatibilidade verificada:** FFmpeg4.4.2 falhou no `alimiter latency=1`. O teste passou com FFmpeg7.0.2 privado, extraído do wheel imageio-ffmpeg0.6.0 de29,5MB com SHA256 oficial PyPI. O binário é GPLv3-enabled; a licença BSD2 do wrapper não substitui a licença do FFmpeg. Não substituímos `/usr/bin/ffmpeg`. O PATH privado afeta apenas o experimento e o pacote Python imageio não foi instalado. Auditoria em `ferramentas/ESSENTIAL_AUDIT.md`.

**Executado:** mix.py com cues explícitos gerou MP4 e WAV separados a partir de vídeo autoral2s/48frames e dois cliques próprios nos frames12/36. verify.py mediu deslocamento0ms para ambos, bad0 e perda mono0dB; a decodificação do MP4 passou. Relatório `real-sfx-live.json` e teste `testes/test_real_sfx.py`. Config/índice/taste são isolados por variáveis REAL_SFX_* em pasta temporária. Nenhuma biblioteca externa, uisfx, YAMNet ou modelo foi instalada.

Para uso real, prepare cues revisados com `video`, `keep_audio` e lista de `{t,file,role,anchor,gain_db}`, usando arquivos locais licenciados. O upstream oferece `python scripts/mix.py cues.json --out preview.mp4`, seguido de `verify.py` no cue sheet resolvido e stem SFX. O teste não certifica seleção automática de Foley, naturalidade, mixagem de voz/música ou audição. Conversor universal de timeline para cues e selftest completo upstream permanecem pendentes. Alternativa atual: eventos de áudio nativos na timeline FFmpeg do estúdio.

### Earshot

Projeto identificado: [Leonxlnx/earshot](https://github.com/Leonxlnx/earshot), MIT; versão 1.0.0 no [pyproject consultado](https://raw.githubusercontent.com/Leonxlnx/earshot/main/pyproject.toml), Python>=3.10. Base gera SFX procedural em CPU sem pesos; `earshot make "a soft success sound" -o success.wav` e `earshot doctor` são comandos documentados. Base traz NumPy/SciPy/Numba/SoundFile/soxr; upstream estima ~350MB instalado. Extra `listen` adiciona PyTorch e dois modelos (~1,1GB download/~2,2GB disco), portanto não habilitar neste host. `EARSHOT_OFFLINE=1` impede downloads.

Não instalado. Fixar commit e lock em ambiente isolado; teste previsto: gerar WAV de 0,5–1s e medir clipping/duração/sample rate antes de cadastrar na biblioteca. Análise por CLAP/AST é inferência, não prova de que um agente ouviu a trilha. Custos locais de CPU; extra LLM opcional pode consumir API. Alternativa atual: sinais sintéticos de teste ou gravações licenciadas + FFmpeg; sinais de teste não equivalem a sound design final.

## Distribuição

### Instagram Skills

[sergebulaev/instagram-skills](https://github.com/sergebulaev/instagram-skills) 1.0.36, commit `449b17944f3731b6702a66315dda1f723272a06f`, MIT. Nove skills de texto e planejamento; exceção à pasta `ferramentas/vendor/` por serem instruções pequenas que precisam acompanhar o Git. Código revisado: sem chaves, `publish()` devolve um bloco para postagem manual. A rede só é usada com `PUBLORA_API_KEY` + `INSTAGRAM_PLATFORM_ID` (publicação), `APIFY_TOKEN` (leitura) ou `PIXFARO_TOKEN` (imagens). `INSTAGRAM_SKILLS_CUSTOM_POSTER` executa o comando indicado: não definir sem revisão.

Os scripts de memória usam só a biblioteca padrão. O módulo `lib` precisa de `requests`, executado isoladamente:

```bash
PYTHONPATH=shared-skills/vendor/instagram-skills uv run --no-project --with requests python -c 'import lib; print(lib.active_backend())'
```

**Executado:** descoberta nos dois clientes, parser de URL e retorno manual de `publish()` sem credenciais. **Pendente:** Publora, Apify e Pixfaro reais, e avaliação de textos em português. O exemplo acima não carrega `.env`; exporte as variáveis necessárias.

## Critérios de avanço

1. Rodar os testes locais do núcleo e guardar relatório em `documentacao/VALIDACAO.md`.
2. Resolver versão/checksum e auditar a ferramenta selecionada antes da instalação.
3. Satisfazer espaço/RAM/runtime, ou registrar servidor remoto autorizado; não comprar cloud por iniciativa própria.
4. Rodar teste pequeno com entrada conhecida, medir saída e revisar qualidade; registrar resultado sem confundir mock com serviço real.
5. Só então ligar o adaptador ao pipeline e promover seu estado no manifesto. APIs pagas continuam pendentes até credencial, orçamento e aprovação concretos.


## Validação executada nesta implementação

FFmpeg/FFprobe passaram em renders reais, cortes de mídia, mixagem, sincronização por frames, legendas e render parcial. Os quatro workflows motion também produziram MP4s. Fish Audio/ElevenLabs possuem adaptadores e testes de contratos/guardas, sem geração remota real. Whisper.cpp passou no teste humano PT mínimo de duas palavras e yt-dlp passou em metadata/download de fixture local autorizada; escopos e limitações estão descritos acima. Openverse passou numa consulta pública real de um resultado de áudio, sem download de mídia; evidência em `openverse-live-test.json`. Esses resultados atualizam o estado documental inicial acima; o manifesto e `VALIDACAO.md` registram o escopo preciso.


A expansão posterior validou ainda o motor Real SFX com fixture sintética autoral e FFmpeg7 privado. Earshot permanece conforme seu estado próprio no manifesto; nenhuma validação de um motor implica validação de outro.
