# Bolota e a lua da poça

## Ideia original

História infantil narrada: um tatu-bola acha que a lua caiu na poça, quebra o reflexo tentando salvá-la e descobre que basta respirar e esperar a água parar.

## Briefing

Pedido do usuário: vídeo infantil contado como história, com tema e estética livres e originais, sem a identidade da tryvinsoft. O objetivo principal é evoluir a base de conhecimento do estúdio. Escolhas do agente, sujeitas à aprovação: público de 3 a 6 anos com um adulto por perto, hora de dormir, 16:9 para TV e tablet, cerca de 2 minutos. Sem publicação prevista, marca ou chamada comercial.

Mensagem: quando tudo está agitado, respirar e esperar ajuda a enxergar. Fato por trás da história: o reflexo se desfaz com a água em movimento e volta quando ela para.

## Reproduzir

Na raiz, com `F=projetos/bolota-e-a-lua-da-poca/fonte`: `.venv/bin/python $F/voz.py VOZ` (Piper, ou só mede se a pasta já tiver os WAV de `voice-generate`), `python3 $F/audio.py AUDIO` (requer numpy), `node $F/render.mjs VIDEO.mp4` e `.venv/bin/python $F/montar.py VOZ AUDIO VIDEO.mp4 REVISAO [GANHO_VOZ_DB]`. `voice-generate` espera uma lista simples de textos: extraia o campo `texto` de `narracao.json`.
