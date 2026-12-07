---
id: tech-motion-design
titulo: Movimento determinístico e composição
tipo: tecnica
categoria: motion-graphics
descricao: Técnica operacional derivada dos estudos de motion, com limites explícitos de validação.
tags:
- motion-graphics
ferramentas:
- FFmpeg
- Pillow
fontes:
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Values/easing-function/cubic-bezier
- https://docs.blender.org/manual/en/latest/render/cycles/render_settings/motion_blur.html
criado_em: '2026-12-07'
ultima_revisao: '2026-12-07'
versao: 1.0.0
status: experimental
dependencias: []
projetos: []
testes: []
limitacoes:
- Aplicação local e acabamento precisam de evidência por produção; consultar relatório do estúdio.
agente_responsavel: codex
---

# Movimento determinístico e composição

Estado: **mecânica documentada; aplicação local experimental até haver evidência no relatório de validação**. Exemplos práticos são os quatro specs em `workflows/motion-graphics/`. Não transformar acabamento de referência em alegação de qualidade do baseline.

Tempo vem do frame: `t = frame/fps`, progresso local normalizado e limitado ao intervalo `[0,1]`. Animar pelo relógio real cria resultados dependentes de velocidade da máquina. Um seek para o mesmo frame deve produzir os mesmos pixels para as mesmas entradas/seed. Testar primeiro, meio, fim e fronteiras de cena, não apenas se o MP4 existe.

Easing altera a distribuição do movimento no tempo. `linear` preserva velocidade; curvas de aceleração/desaceleração acomodam entradas e saídas. Para Bézier cúbica, `x` representa o tempo e `y` o progresso; é preciso resolver `x(u)=t` antes de usar `y(u)`. Aplicar `y(t)` diretamente não reproduz a curva CSS. A MDN documenta as restrições dos controles x em `[0,1]` e curvas que podem produzir overshoot. [Bézier](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Values/easing-function/cubic-bezier), [timing](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/animation-timing-function).

O baseline pode usar smoothstep `3p²−2p³` para partida/chegada suaves; é uma escolha matemática do estúdio, não equivalência exata a `ease-in-out` CSS. Não aplicar overshoot em tudo: um produto pesado, um cursor e um marcador têm intenções distintas. Registrar duração/easing por elemento quando o contrato do renderer permitir.

Paralaxe desloca camadas em velocidades distintas para sugerir profundidade; não cria geometria. Em colagens, manter foreground/background em peças independentes, usar sombras coerentes e reservar contraste para informação principal. Uma câmera 2,5D precisa manter texto legível e rota do olhar clara. Descrever como 2,5D, sem declarar cenário tridimensional navegável.

Máscara revela/esconde parte de um elemento; animar sua fronteira permite que um botão vire moldura da próxima cena. Match cut mantém correspondência perceptiva de forma/posição/escala entre dois planos. No e-commerce, preservar o mesmo ID de produto entre card, anúncio, caixa e hero. Testar frames dos dois lados do corte para detectar salto inesperado ou troca de SKU.

Contadores derivam do estado e do frame, não de incrementos acumulados a cada chamada do renderer. Rotas e áreas de mapa ficam em camadas separadas: uma linha percorrida não prova controle territorial. O arquivo `biblioteca/mapas-animados/synthetic-map.json` é **fictício**; produção cartográfica exige dados, projeção, época e fontes verificadas.

Motion blur físico integra movimento durante a exposição. O manual Blender mede shutter em frações de frame e explica limites por engine; superamostrar instantes de um frame no baseline é uma aproximação temporal com custo proporcional ao número de amostras. Blur espacial uniforme não equivale ao efeito físico. [Motion blur Blender](https://docs.blender.org/manual/en/latest/render/cycles/render_settings/motion_blur.html).

Experimento reutilizável: comparar um movimento rápido com 1 e 3 amostras, medir se a duração/FPS não mudam, verificar silhueta e ghosting, comparar quadro de repouso. Registrar tempo/memória, resolução e hashes. Não afirmar benefício estético sem inspeção; para leitura/hero estável pode ser melhor reduzir blur. Áudio continua ancorado ao frame do evento, sem atrasá-lo pelo blur.

QC de motion combina evidência técnica e julgamento: continuidade entre planos, leitura em tela pequena, movimento motivado, ausência de quadros vazios e estabilidade do encerramento. Não quantificar retenção ou eficácia de campanha sem dados de público.


Conexões no Vault: [[efeitos-visuais/BIBLIOTECA]] · [[tecnicas-de-edicao/EDICAO-SEMANTICA]] · [[product-animation/GEOMETRIA-E-LUZ]] · [[animacao-de-interface/ESTADOS]] · [[prompts/01-editorial-documentary]] · [[HOME]].
