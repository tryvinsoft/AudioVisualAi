---
name: cinematic-transitions
description: Planeja e implementa transições de motion design motivadas por objeto, gesto, câmera, forma ou ritmo, preservando continuidade entre cenas.
---

Leia `STUDIO.md` e o storyboard da produção. Use `shared-skills/video-editor/SKILL.md` para timeline e `shared-skills/rendering/SKILL.md` para previews; esta skill especializa a passagem entre composições.

Escolha o vínculo narrativo: um produto continua no plano seguinte, um gesto revela informação, uma forma encontra outra ou a câmera atravessa camadas. Descreva o estado final da cena anterior e o estado inicial da próxima com posição, escala, direção, velocidade, luz e foco. Um match cut depende da correspondência observada, não do nome aplicado ao efeito.

Escolha máscara, recorte, paralaxe, movimento de objeto ou câmera conforme esse vínculo. Defina em frames antecipação, aceleração, cruzamento e acomodação. Preserve a trajetória e a velocidade percebidas na passagem; quebras deliberadas precisam de motivo narrativo. Use sobreposição de ações sem comprometer leitura ou continuidade do produto.

Edite a configuração `motion` das cenas `source: motion` em timeline.json. Verifique suporte real a máscara, easing, blur e perspectiva no adaptador. Não registre uma transição como implementada se o renderer só faz corte. Efeitos 3D precisam do backend adequado; o campo genérico de evento na timeline não cria essa capacidade.

Prepare preview das duas cenas e da passagem completa. Um render isolado de somente um lado pode esconder descontinuidade. Inspecione frames imediatamente antes, durante e depois do corte: forma, centro de atenção, direção, silhueta, fundo, reflexos e exposição. Confirme SFX e acentos musicais nos marcos visuais sem excesso de volume.

Registre o motivo da escolha e a implementação editável para reutilização. Use `motion-design-review` para decidir se a passagem facilita a narrativa e se mantém legibilidade, evitando adotar o mesmo efeito em todas as cenas.
