# Auditoria e execução dos runtimes leves — 2026-12-07

O commit e os checksums são a referência reproduzível; instalação não atualiza
`/usr/bin`, não usa sudo e não altera ambientes de agentes. Binários, modelos e
checkouts ficam ignorados pelo Git. Os instaladores próprios estão em `scripts/`.

## Whisper.cpp

Release1.9.6 / commit `96ec4d9823e9d0211944172da35f9f29134af990`. Antes da
compilação foram lidos CMakeLists principal, examples/cli, examples, ggml/ggml-src,
git-vars, build-info, LICENSE e o downloader de modelos. O downloader upstream não
foi executado: o lock próprio fixa conteúdo e tamanho por SHA256. O código C++ e
ggml são compilados como publicados; nenhuma correção foi aplicada ao source.

O ramo de download OpenMP inspecionado é específico para Clang/Windows e foi
explicitamente desabilitado. Flags do build próprio: CPU, CUDAOFF, CURL OFF,
OpenMPOFF, OpenMP_FETCHOFF, testes/servidor OFF, cache OFF, libs estáticas, duas
tarefas de compilação. Primeiro build encontrou ccache apontando para `/run`
somente leitura; desabilitar ccache resolveu sem alterar o sistema. CMake gera
`bindings/javascript/package.json` como artefato normal de configuração; isso não
foi editado manualmente. O CPU usado suporta AVX2.

Arquivos de release sem `.git` podem herdar metadata Git do repositório pai nos
logs do ggml. Esse texto não identifica o commit upstream compilado: a origem
é fixada pelo archive SHA256 no lock e pelo commit completo acima. O binário
reporta versão1.9.6. Não atribuir `d4dca36` do primeiro log ao projeto Whisper.

Tiny multilíngue77.691.713bytes tem SHA256 proveniente do LFS oficial
ggerganov/whisper.cpp; Python/PyTorch não foram instalados. A URL do modelo usa
`main`, mas qualquer mudança no conteúdo é rejeitada pelo SHA256 fixado.

## yt-dlp

Release2026.12.06 Linuxx86_64,41.146.552bytes. SHA256 conferido contra metadata da
release GitHub. A release binária oficial contém runtime próprio, permitindo
manter Python3.10 do estúdio. Não foi executado updater ou instalador upstream.
Revisão documental incluiu flags usadas, formatos de release, requisitos JS e
licenças. Binário executado com configuração pessoal ignorada, sem shell, sem
playlist e timeout. Origem externa de teste não foi presumida: a mídia é
procedural/autoral, servida exclusivamente em127.0.0.1. Original e download
foram comparados por SHA256. Extractors remotos não foram validados.

## Real SFX

Repositório Clipwing/skills, commit `edbefcbc3474869e6cc1e8a7ca583b0efd0dab7e`.
Foram materializados45scripts/readmes (~1,2MB), com git-blobSHA1 e SHA256 em
`real-sfx-source.lock.json`. Não foram instalados uisfx, biblioteca externa, venv,
YAMNet, embeddings ou modelos. A skill nativa não foi vinculada a nenhum agente:
o frontmatter upstream tem problema YAML e não foi alterado.

A inspeção do caminho exercitado incluiu mix.py, common.py, picker.py, search.py,
beats.py, levels.py, tonal.py, verify.py e build_index.py: imports, chamadas
subprocess, carregamento de config/índice, seleção explícita de arquivos, filtros,
outputs e cleanup temporário. Não há eval/exec ou shell nesse caminho. Chamadas
opcionais de análise/modelos e comandos npm não foram ativados. O teste usa
REAL_SFX_CONFIG/INDEX/TASTE apontando para diretório temporário, cues com arquivos
explícitos próprios, sem execução de scripts de projetos arbitrários. Esta é uma
auditoria de escopo de execução, não certificação de segurança de todos os modos.

FFmpeg4.4.2 falhou de fato no filtro `alimiter latency=1`. A compensação não foi
removida nem o source modificado. Foi extraído FFmpeg7.0.2 do wheel oficial
imageio-ffmpeg0.6.0 manylinuxx86_64,29.498.237bytes, com SHA256 PyPI verificado.
Somente o binário e seus arquivos de licença foram extraídos; não houve instalação
do pacote Python. Build declara GPL e version3; o wrapper Python do wheel é BSD2,
mas isso não muda os termos do FFmpeg embarcado. Um PATH privado foi passado
apenas aos subprocessos desse experimento. FFmpeg4.4.2 do sistema foi preservado.

O teste criou vídeo autoral2s/48frames e dois cliques sintéticos, cues nos frames12
e36. mix.py gerou MP4 e WAV separados; verify.py encontrou ambos com deslocamento
medido0ms, sem cues inválidos, e a decodificação completa passou. Sintetizar a
fixture não transforma Real SFX em sintetizador nem valida seleção de Foley real.
Não houve audição, aprovação artística ou autorização de produção definitiva.

Provas: `documentacao/essential-tools-live.json`,
`documentacao/whisper-tiny-synthetic-experiment.json`,
`documentacao/real-sfx-live.json`, testes específicos e comandos dos instaladores.
