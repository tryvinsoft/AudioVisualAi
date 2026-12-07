---
name: camera-director
description: "Define enquadramentos, lentes, trajetórias e cortes motivados numa produção; use quando a câmera precisa revelar informação, acompanhar ação ou criar imersão."
---

Leia roteiro, Story Bible, storyboard e geometria disponível. Defina o que cada plano revela, a posição do observador e o foco da atenção. Escolha distância, altura, lente/campo de visão e duração pelo objetivo; não adicionar pan/zoom por preenchimento.

Descreva trajetória, alvo, easing, pontos de parada e transição em frames, mantendo escala e coordenadas do cenário. Diferencie zoom óptico de dolly, paralaxe de câmera real e órbita de simples rotação do produto. Confira eixo da ação, direção de tela, olhar e continuidade entre planos. POV mantém câmera nos olhos do personagem e movimentos ligados ao corpo/ação.

Para cada plano, produza keyframes de início/meio/fim e teste aproximações, clipping, oclusão, foco e legibilidade. Não usar DOF para ocultar informação essencial. Movimentos e eventos de som devem compartilhar marcos temporais com a ação.

Use o backend real disponível ou importe clip/frames produzidos por ele. O estudo CPU suporta seu subconjunto de perspectiva/movimento; isso não implementa qualquer trajetória declarada em params. Eventos camera na timeline exigem adaptador: não descartar movimento não suportado para obter um render aparentemente concluído. Registre fonte, parâmetros e revisão em storyboard/decisões; mudanças relevantes atualizam o storyboard antes da aprovação final.
