# Da gaveta ao ar

## Ideia original

Pedido do usuário em 2026-12-07: um vídeo de teste sobre algum assunto da tryvinsoft, para ver se a ferramenta funciona. Tema escolhido pelo agente: como uma ideia parada na gaveta vira software em quatro etapas.

## Briefing

Reel vertical para quem tem uma ideia de produto e não sabe por onde começar. 30s, tom próximo. Mensagem: existe um caminho claro e você acompanha. Ação: mandar mensagem para @tryvin.soft. Nada será publicado.

## Fatos e fontes

- Etapas (Conversa, Protótipo, Desenvolvimento, Entrega), validação das telas antes do código, ciclos curtos e suporte: README público do perfil tryvinsoft no GitHub.
- O site usa outra divisão, em três etapas (Discovery, Desenvolvimento Ágil, Escala). Conferir com o usuário qual versão prevalece.
- Cores, fonte e regras do logo: Guia rápido da marca, em `identidade.json`. Frase e contato: peças de lançamento.
- A barbearia, sua tela, o código e os avisos são ilustrativos, não um cliente. O vídeo avisa na cena 5.

## Reproduzir

Na raiz, com PASTA fora do projeto. A r2 usa as falas de `voice-generate` em PASTA/voz; sem elas, `voz.py` gera com o Piper:

```bash
.venv/bin/python projetos/tryvin-da-gaveta-ao-ar/fonte/voz.py PASTA/voz
ferramentas/vendor/piper-1.9.0/bin/python projetos/tryvin-da-gaveta-ao-ar/fonte/audio.py PASTA/musica.wav
node projetos/tryvin-da-gaveta-ao-ar/fonte/render.mjs PASTA/visual.mp4
.venv/bin/python projetos/tryvin-da-gaveta-ao-ar/fonte/montar.py PASTA/voz PASTA/musica.wav PASTA/visual.mp4 r2
.venv/bin/python studio.py render projetos/tryvin-da-gaveta-ao-ar
```
