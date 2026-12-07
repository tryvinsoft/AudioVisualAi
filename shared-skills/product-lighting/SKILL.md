---
name: product-lighting
description: Desenvolve e revisa iluminação de estúdio para produtos 3D, com controle de reflexos, recorte, sombras de contato e legibilidade dos materiais.
---

Leia `STUDIO.md`, a identidade e a cena de produto. Reutilize `product-3d-animation` para geometria e pipeline; esta skill modifica o rig de luz e sua avaliação, sem duplicar o renderer.

Confirme o backend 3D disponível e trabalhe na cena editável. Defina escala do objeto, exposição, gestão de cor, material e superfície de apoio antes de avaliar luzes. Sem geometria, normais e materiais consistentes, não interprete um brilho desenhado em 2D como validação física de iluminação.

Organize uma luz principal ampla para forma e acabamento, preenchimento quando necessário e recorte para separar o produto do fundo. Posicione fontes conforme os reflexos desejados na superfície, preservando chip, logotipo, tipografia e bordas. Registre posição, orientação, tamanho, energia e cor das fontes. Não trate uma receita numérica como adequada a todos os produtos.

Faça testes isolando luzes e materiais: silhueta, acabamento difuso, reflexão especular e contato com a base. Metais, plástico, vidro e tela precisam de respostas coerentes. Controle hotspots, sombras duras não intencionais, vazamentos, ruído e reflexos que apaguem informação. Luzes e câmera devem permanecer consistentes durante órbita e rotação.

Renderize poucos frames nos extremos e no meio do movimento antes de preparar todos os clips. Compare o resultado com referências autorizadas e registre exposição, configuração e limitações. Testes em baixa resolução verificam composição; ruído, reflexos finos e legibilidade precisam de inspeção na resolução de entrega.

Integre os clips à timeline e à revisão de `motion-design-review`. Se o ambiente oferecer somente preview de composição em 2D/2,5D, documente essa limitação; não registre PBR, sombras de contato ou iluminação cinematográfica 3D como testados.
