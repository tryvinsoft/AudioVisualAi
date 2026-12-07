---
id: style-sheets
titulo: Folhas de estilo
tipo: guia
categoria: folhas-de-estilo
descricao: Dezenove folhas para escolher ritmo, corte, legenda, motion, som e narrativa.
tags:
- folhas-de-estilo
- identidade-visual
- ritmo
ferramentas:
- Python
fontes:
- ../biblioteca/folhas-de-estilo
- https://fernandods.com.br/centraldeMateriais/motion/
criado_em: '2026-12-07'
ultima_revisao: '2026-12-07'
versao: 1.0.0
status: experimental
dependencias:
- ref-fernando-ds
projetos: []
testes:
- testes/test_editing.py
limitacoes:
- Valores são direção inicial do estúdio, sem dado de retenção.
agente_responsavel: claude
folhas:
- cinematografico
- comercial-ecommerce
- comercial-saas
- curiosidades
- documentario-animado
- e-se
- historia-infantil
- institucional
- lancamento-de-produto
- podcast-cortes
- pov
- produto-3d
- reels-educativo
- storytelling
- talking-head
- tecnologia
- tutorial-de-software
- tutorial-em-passos
- video-explicativo
identidades:
- estudio-noturno
- feira-de-cor
- neutro-grafite
- papel-e-tinta
- sertao-de-papel
- tryvinsoft
- tryvinsoft-claro
skills:
- style-learning
- brand-style-guide
---

# Folhas de estilo

A **folha** diz como editar; a **identidade** diz de quem é o vídeo. Os JSON em `biblioteca/folhas-de-estilo/` e `biblioteca/estilos-visuais/` são a fonte operacional; esta nota ajuda a escolher. Ajuste por produção com `--set secao.campo=valor`.

Todas estão em `experimental`: passam na validação, mas só `tutorial-em-passos` foi usada numa edição completa, com gravação sintética. Nenhuma tem demonstrativo aprovado.

## Vídeo cinematográfico

`cinematografico` · 1920×1080 · `workflows/universal.json`

Criar atmosfera por imagem, luz e som. Planos duram até a informação emocional chegar. Pausa máxima de 2 s, plano de até 25 s, até 1 inserções por minuto.

- **Gancho:** Uma imagem com pergunta.
- **Componentes:** `titulo-fixo`

## Comercial de e-commerce

`comercial-ecommerce` · 1080×1920 · `workflows/motion-graphics/ecommerce-commercial`

Vender um produto com oferta comprovada. Rápido, com parada obrigatória na oferta. Pausa máxima de 0.25 s, plano de até 2.5 s, até 20 inserções por minuto.

- **Gancho:** O produto já em uso no primeiro frame.
- **Componentes:** `contador`, `cartao-informativo`, `etiquetas-empilhadas`, `cartoes-comparacao`

## Comercial de SaaS

`comercial-saas` · 1920×1080 · `workflows/motion-graphics/software-advertisement`

Vender um software mostrando o que ele faz. Batidas curtas no problema e plano contínuo na demonstração. Pausa máxima de 0.3 s, plano de até 5 s, até 16 inserções por minuto.

- **Gancho:** Mostrar a tarefa repetida que o público odeia.
- **Componentes:** `janela-de-app`, `cursor-selecao`, `maquina-de-escrever`, `contador`, `transformacao`

## Vídeo de curiosidades

`curiosidades` · 1080×1920 · `workflows/reels`

Abrir uma pergunta e responder com uma surpresa verdadeira. Pergunta, pista, pista, resposta. Pausa máxima de 0.3 s, plano de até 3.5 s, até 14 inserções por minuto.

- **Gancho:** Fato estranho visível antes da explicação.
- **Componentes:** `marca-texto`, `contador`, `rotulo-rastreado`, `transformacao`, `grafico-linha`

## Documentário animado

`documentario-animado` · 1920×1080 · `workflows/motion-graphics/editorial-documentary`

Contar um fato com arquivo, mapas e colagem. Planos longos que revelam por camadas, com aceleração antes da virada. Pausa máxima de 0.9 s, plano de até 14 s, até 6 inserções por minuto.

- **Gancho:** Uma imagem de arquivo com um detalhe que contradiz o esperado.
- **Componentes:** `cartao-informativo`, `grafico-linha`, `grafico-barras`, `contador`, `marca-texto`

## Formato “E se?”

`e-se` · 1080×1920 · `workflows/universal.json`

Levar uma hipótese às consequências. Cada marco é maior e chega mais depressa; pausa antes da virada. Pausa máxima de 0.35 s, plano de até 6 s, até 16 inserções por minuto.

- **Gancho:** A hipótese acontece na tela enquanto é dita.
- **Componentes:** `contador`, `transformacao`, `grafico-linha`, `cartoes-comparacao`

## História infantil narrada

`historia-infantil` · 1920×1080 · `workflows/universal.json`

Contar uma história curta e calma para crianças de 3 a 6 anos. Uma ação por ideia e pausas para a criança responder. Pausa máxima de 3 s, plano de até 16 s, até 3 inserções por minuto, sem legenda queimada. Estrutura e checklist em [[storytelling/HISTORIA-INFANTIL]].

- **Gancho:** Algo que a criança percebe antes do personagem.
- **Componentes:** `titulo-fixo`; visual em [[experimentos/teatro-de-papel]]

## Apresentação institucional

`institucional` · 1920×1080 · `workflows/universal.json`

Apresentar uma organização com fatos e pessoas. Constante e seguro, sem pressa artificial. Pausa máxima de 0.8 s, plano de até 12 s, até 5 inserções por minuto.

- **Gancho:** Uma pessoa atendida ou um trabalho em andamento.
- **Componentes:** `cartao-informativo`, `contador`, `grafico-linha`, `titulo-fixo`

## Lançamento de produto

`lancamento-de-produto` · 1920×1080 · `workflows/universal.json`

Revelar algo novo e deixar claro o que muda. Tensão crescente, silêncio e revelação. Pausa máxima de 0.4 s, plano de até 5 s, até 12 inserções por minuto.

- **Gancho:** Detalhe irreconhecível com som marcante.
- **Componentes:** `palavras-cineticas`, `titulo-fixo`, `contador`, `transformacao`

## Podcast e cortes

`podcast-cortes` · 1080×1920 · `workflows/podcast`

Extrair um trecho que se sustenta sozinho. O ritmo é o da conversa; reação vale tanto quanto a fala. Pausa máxima de 0.8 s, plano de até 9 s, até 3 inserções por minuto.

- **Gancho:** Frase forte do próprio trecho, sem mudar o sentido.
- **Componentes:** `cartao-informativo`, `audio-mensagem`, `marca-texto`

## Vídeo POV

`pov` · 1080×1920 · `workflows/universal.json`

Fazer o público viver uma ação pelos próprios olhos. Tempo quase contínuo; cortes em piscada, porta ou giro. Pausa máxima de 1.2 s, plano de até 20 s, até 2 inserções por minuto.

- **Gancho:** Começar no meio da ação.
- **Componentes:** `audio-mensagem`, `titulo-fixo`

## Apresentação de produto 3D

`produto-3d` · 1920×1080 · `workflows/motion-graphics/product-3d`

Mostrar forma, material e detalhe de um produto. Contemplativo, com uma revelação por plano. Pausa máxima de 1 s, plano de até 10 s, até 4 inserções por minuto.

- **Gancho:** Silhueta que ainda não revela o objeto.
- **Componentes:** `titulo-fixo`, `rotulo-rastreado`, `contador`

## Reels educativo

`reels-educativo` · 1080×1920 · `workflows/reels`

Entregar um aprendizado útil em menos de um minuto. Uma informação por vez, sem introdução. Pausa máxima de 0.3 s, plano de até 4 s, até 16 inserções por minuto.

- **Gancho:** Erro comum mostrado nos primeiros dois segundos.
- **Componentes:** `titulo-fixo`, `lista-progressiva`, `contador`, `marca-texto`, `grafico-barras`, `barra-de-comentario`

## Storytelling

`storytelling` · 1080×1920 · `workflows/talking-head`

Contar uma história com mudança real de estado. Cenas com respiração; a pausa antes da virada é conteúdo. Pausa máxima de 0.9 s, plano de até 12 s, até 3 inserções por minuto.

- **Gancho:** Abrir numa cena concreta, sem anunciar a moral.
- **Componentes:** `lista-progressiva`, `titulo-fixo`, `colagem-de-imagens`

## Talking head

`talking-head` · 1080×1920 · `workflows/talking-head`

Opinião ou explicação de uma pessoa para a câmera. Respira com a fala: acelera no argumento e desacelera na conclusão. Pausa máxima de 0.45 s, plano de até 6 s, até 8 inserções por minuto.

- **Gancho:** A primeira frase é a tese, sem saudação.
- **Componentes:** `contador`, `cartoes-comparacao`, `marca-texto`, `cartao-informativo`, `lista-progressiva`

## Vídeo de tecnologia

`tecnologia` · 1080×1920 · `workflows/reels`

Explicar ou avaliar uma tecnologia. Rápido na novidade e lento no teste. Pausa máxima de 0.35 s, plano de até 5 s, até 14 inserções por minuto.

- **Gancho:** Resultado do teste ou limite inesperado.
- **Componentes:** `janela-de-app`, `grafico-barras`, `ranking`, `contador`, `cartoes-comparacao`, `maquina-de-escrever`

## Tutorial de software

`tutorial-de-software` · 1920×1080 · `workflows/tutorial`

Mostrar uma tarefa real numa interface. Segue a ação do cursor, com pausa depois de cada resultado. Pausa máxima de 0.7 s, plano de até 25 s, até 10 inserções por minuto.

- **Gancho:** Mostrar o resultado final funcionando.
- **Componentes:** `passo-numerado`, `janela-de-app`, `cursor-selecao`, `teclado`, `maquina-de-escrever`

## Tutorial em passos

`tutorial-em-passos` · 1080×1920 · `workflows/tutorial`

Ensinar uma tarefa falada em 3 a 5 passos numerados. Algo novo a cada um ou dois segundos, sempre ligado à frase; nada parado por mais de três. Pausa máxima de 0.35 s, plano de até 5 s, até 20 inserções por minuto.

- **Gancho:** Título com a promessa inteira desde o primeiro frame e o resultado pronto visível.
- **Componentes:** `passo-numerado`, `pasta-animada`, `janela-de-app`, `maquina-de-escrever`, `fluxograma`, `barra-de-comentario`

## Vídeo explicativo

`video-explicativo` · 1920×1080 · `workflows/universal.json`

Tornar um conceito abstrato compreensível. Uma ideia por vez, com pausa após cada definição. Pausa máxima de 0.6 s, plano de até 10 s, até 12 inserções por minuto.

- **Gancho:** Pergunta que o público já fez.
- **Componentes:** `fluxograma`, `transformacao`, `cartao-informativo`, `grafico-barras`, `contador`

## Identidades neutras

- `estudio-noturno`: Escuro e nítido para tecnologia.
- `feira-de-cor`: Claro e vibrante para varejo e curiosidades.
- `neutro-grafite`: Ponto de partida sóbrio, sem marca.
- `papel-e-tinta`: Editorial claro para documentário e história.

## Marca da casa

- `tryvinsoft`: fundo escuro, versão principal.
- `tryvinsoft-claro`: fundo claro.

Logos, fonte e regras em [MARCA.md](../../biblioteca/marcas/tryvinsoft/MARCA.md).

Marcas de clientes ficam na própria produção, pela skill `brand-style-guide`.

Conexões: [[analise-de-referencias/APRENDER-ESTILO]] · [[efeitos-visuais/BIBLIOTECA]] · [[direcao-de-arte/SISTEMAS-VISUAIS]] · [[tecnicas-de-edicao/CORTES-DE-FALA]] · [[publicidade/CLAIMS-E-CONTINUIDADE]] · [[HOME]].
