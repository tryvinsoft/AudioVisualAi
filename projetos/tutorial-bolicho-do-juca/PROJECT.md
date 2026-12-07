# Tutorial: Bolicho do Juca

## Ideia original

Sátira em estética própria de jogo de mundo aberto: Juca abre uma casa de apostas clandestina de corrida de capivara e acaba preso. Pedido do usuário: vídeo na zoeira, voz Eduardo, gírias gaúchas, no fim ele vai preso.

## Briefing

Vídeo de teste, vertical, cerca de 47s, humor, público geral com sabor gaúcho. Sem publicação prevista e sem chamada comercial. Voz escolhida: "gaucho" (Fish), por ter sotaque. Final pedido: ele é preso.

## Reproduzir

As falas da Fish foram aparadas e aceleradas com FFmpeg (`silenceremove` no fim, `atempo=1.12`) antes do alinhamento. Na raiz, com `F=projetos/tutorial-bolicho-do-juca/fonte`: `.venv/bin/python $F/voz.py VOZ` (Piper, ou só alinha se a pasta já tiver os WAV de `voice-generate`), `python3 $F/audio.py AUDIO` (requer numpy), `node $F/render.mjs VIDEO.mp4` e `.venv/bin/python $F/montar.py VOZ AUDIO VIDEO.mp4 REVISAO`.
