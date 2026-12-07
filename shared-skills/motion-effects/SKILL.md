---
name: motion-effects
description: Seleciona, aplica e cria efeitos programáticos da biblioteca do estúdio, com parâmetros, preview e teste; use para texto, cards, gráficos, máscaras, transições, câmera e rastreamento em vídeo.
---

Leia `STUDIO.md` e `conhecimento/efeitos-visuais/BIBLIOTECA.md`. O registro em `core/studio/effects/` é a fonte única; `catalogo.json` e previews são gerados.

```bash
python3 -m studio effect-list --category texto
python3 -m studio effect-show contador
python3 -m studio effect-render contador saida.mp4 --options '{"ate": 30, "sufixo": "%"}'
python3 -m studio effect-render texto-atras saida.mp4 --source video.mp4 --matte mascara.mp4 --options '{"texto": "FOCO"}'
python3 -m studio track-object video.mp4 --box 0.4,0.3,0.6,0.5 --output trajetoria.json
```

Na produção, o efeito é um evento da timeline, com cores vindas da identidade:

```json
{"id": "valor", "kind": "motion-graphic", "start_frame": 90, "end_frame": 150,
 "params": {"effect": "contador", "options": {"ate": 30, "sufixo": "%"}}}
```

Escolha pela função, não pela novidade: veja `exemplos` e `limitacoes` na ficha. Efeitos de profundidade exigem `matte_asset`, uma máscara alinhada à imagem já cortada e reenquadrada. O estúdio não gera essa máscara por padrão; não baixe modelo de recorte sem autorização. Rastreamento perde o objeto em oclusão, giro ou mudança forte de escala: confira a confiança e os frames.

Para criar um efeito:

1. Procure um existente que resolva com outros parâmetros.
2. Escreva uma função pura de frame, contexto e opções no módulo adequado, registrada com `@effect` e com exemplos e limitações reais. Aleatoriedade usa semente fixa.
3. Se a ideia veio de alguém, preencha `inspired_by` com autor e URL, e implemente do zero.
4. Rode `effect-previews --force`, olhe o preview e execute `python3 -m unittest testes.test_effects`.

`testado` quer dizer que o efeito roda e altera a imagem em cena sintética. O acabamento em gravação real é avaliado em cada produção.
