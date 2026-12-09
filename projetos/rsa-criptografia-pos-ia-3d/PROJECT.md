# RSA e a criptografia pós-IA (3D)

## Ideia original

Pedido do usuário em 2026-12-09 20:43 UTC, ao aprovar a versão 2D: "tbm queria uma versão 3d estilo animação". Mesmo roteiro, fatos e narração da produção `rsa-criptografia-pos-ia`.

## Briefing

Reel vertical 1080×1920, 66,1s, mesma narração Eduardo (Fish) da r2 2D e mesmos tempos. Estilo de animação 3D: um cadeado com rosto, o "Cadeado", protagoniza a explicação e reage ao alerta (tranquilo, assustado com a sirene, aliviado na calma). Objetos 3D originais: blocos R S A, esferas p e q, chave pública e privada, documento da NSA, cones de aviso, celular, servidor, linha do tempo e chevrons da tryvinsoft. Sem logo da Cloudflare nem capturas do X.

## Fatos e fontes

Os mesmos de `projetos/rsa-criptografia-pos-ia/PROJECT.md`. Nada novo aparece aqui.

## Reproduzir

Na raiz. `fonte/tempos.json` é cópia do alinhamento da produção 2D (voz Eduardo em `projetos/rsa-criptografia-pos-ia/media/voz-r2-ajustada`); se a voz mudar, rode `voz.py` lá e copie o arquivo.

```bash
Q=projetos/rsa-criptografia-pos-ia-3d
ferramentas/vendor/piper-1.9.0/bin/python $Q/fonte/audio.py MUSICA.wav
node $Q/fonte/render.mjs VISUAL.mp4
.venv/bin/python $Q/fonte/montar.py projetos/rsa-criptografia-pos-ia/media/voz-r2-ajustada MUSICA.wav VISUAL.mp4 r1
.venv/bin/python -m studio render $Q
```
