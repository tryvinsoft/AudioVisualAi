# RSA e a criptografia pós-IA

## Ideia original

Pedido do usuário em 2026-12-09: "o ceo da cloudflare falou no X sobre o RSA" e "acho que podemos falar o que é o RSA e como funciona e como impacta". Explicativo da tryvinsoft.

## Briefing

Reel vertical 1080×1920, cerca de 50 a 60s, para quem usa internet e não é da área. Mensagem: o RSA protege boa parte da internet; o alerta é sério, mas não há prova pública de quebra; atualizar e migrar é o caminho. Tom explicativo, semiformal, sem alarmismo. Nada será publicado sem autorização.

Visual próprio da tryvinsoft (`identidade.json`): tipografia cinética, cadeado, dois primos que se multiplicam, chave pública e privada, cartões de citação. Sem logo da Cloudflare, sem capturas de posts do X: as citações aparecem como texto, com autor, onde e quando.

## Fatos e fontes

Conferidos em 2026-12-09 por busca na web (Notebookcheck, Cybernews, The Intercept, OfficeChai, Forklog) e no briefing da sessão do projeto. Nada além disso aparece no vídeo.

- 2/dez/2026: a NSA orientou os sistemas de segurança nacional a acelerar a migração para criptografia pós-quântica (CNSA 2.0), citando descobertas de empresas de IA de fronteira que afetam sistemas criptográficos em uso. Declaração conjunta ONCD/NSA/CISA: os avanços "não representam uma ameaça imediata e generalizada". Apoio de Amazon, Anthropic, Apple, Cloudflare, Google, Microsoft, OpenAI e Oracle.
- 3/dez/2026, Matthew Prince no X: "Do not ignore this. Do not underestimate it."; "Yes, we were briefed on something. Yes, it's a big deal."; sobre quais sistemas, "Assume anything that uses RSA or Elliptic Curve cryptography."; sobre o RSA-2048, "There are things worse than that" (post depois apagado); depois, "We're not doomed". Sugeriu o nome "criptografia pós-IA".
- Não há prova pública de que RSA ou curvas elípticas foram quebrados.
- Cloudflare, blog "Project Quantum Leap" (3/dez): meta de ser totalmente pós-quântica antecipada de 2029 para 2027; 73% das conexões humanas já usam criptografia pós-quântica; certificados ainda são RSA/curva elíptica.
- A explicação do RSA (produto de dois primos como parte da chave pública; fatorar é inviável na prática) é simplificada de propósito.

Fontes: https://notebookcheck.net/Do-not-ignore-this-Cloudflare-CEO-urges-move-off-RSA-and-elliptic-curve-encryption-now.1466377.0.html · https://cybernews.com/security/encryption-warning-cloudflare/ · https://theintercept.com/2026/12/03/nsa-ai-cybersecurity-encryption/ · https://officechai.com/ai/there-are-things-worse-than-cracking-rsa-2048-dont-underestimate-us-government-guidance-to-move-to-post-quantum-cryptography-cloudflare-ceo-matthew-prince/

## Reproduzir

Na raiz. A r2 usa a voz Eduardo em `media/voz-r2-ajustada` (origem em `voz-r2-original` e `voz-r2-correcao`); com os WAV já na pasta, `voz.py` só alinha.

```bash
P=projetos/rsa-criptografia-pos-ia
.venv/bin/python $P/fonte/voz.py $P/media/voz-r2-ajustada
ferramentas/vendor/piper-1.9.0/bin/python $P/fonte/audio.py MUSICA.wav
node $P/fonte/render.mjs VISUAL.mp4
.venv/bin/python $P/fonte/montar.py $P/media/voz-r2-ajustada MUSICA.wav VISUAL.mp4 r2
.venv/bin/python -m studio render $P
```
