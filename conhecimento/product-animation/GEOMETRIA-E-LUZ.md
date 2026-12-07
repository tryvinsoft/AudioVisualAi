---
id: product-geometry-light
titulo: Geometria, câmera e iluminação de produto
tipo: tecnica
categoria: animacao-3d
descricao: Técnica operacional derivada dos estudos de motion, com limites explícitos de validação.
tags:
- animacao-3d
ferramentas:
- Blender
- Three.js
- Pillow
fontes:
- https://threejs.org/docs/pages/PerspectiveCamera.html
- https://docs.blender.org/api/main/bpy.types.CameraDOFSettings.html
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

# Geometria, câmera e iluminação de produto

Estado: **fundamentos verificados em documentação; preview de geometria em CPU e acabamento físico são escopos distintos**. Resultados locais devem ser consultados no relatório de validação. `biblioteca/dispositivos-3d/device-meshes.json` define proxies em unidades arbitrárias, sem medidas de marcas reais.

Uma face desenhada com perspectiva não comprova mesh. O baseline tridimensional deve possuir vértices, faces e profundidade, transformar posição/orientação em 3D, projetar pela câmera e ordenar/ocultar faces corretamente. Cuboides de card/phone/laptop provam volume e movimento; não provam cantos modelados, teclado, dobradiça ou produto fiel.

Projeção perspectiva usa campo de visão, aspecto e planos near/far; elementos atrás da câmera ou próximos do plano de corte exigem tratamento. Three.js documenta `PerspectiveCamera(fov,aspect,near,far)` e atualização da matriz após mudar propriedades. O parâmetro `focus` sozinho não aplica DOF numa projeção comum. [Three.js PerspectiveCamera](https://threejs.org/docs/pages/PerspectiveCamera.html).

Materiais PBR descrevem a resposta da superfície à luz. No Principled BSDF, cor, roughness e metallic têm funções distintas; pintar um gradiente brilhante no preview não implementa reflexão física. Definir propriedades por material observado e testar sob a luz da cena. [Principled BSDF](https://docs.blender.org/manual/en/latest/render/shader_nodes/shader/principled.html), [Material API](https://docs.blender.org/api/current/bpy.types.Material.html).

Iluminação de produto planejada: área grande para leitura de superfície, recorte para separar silhueta e chão para contato. Posições/energia/tamanho devem ser ajustados à escala física e câmera. Não afirmar sombra de contato ou reflexo raytraced num sombreado simples de faces.

DOF usa distância/objeto de foco e abertura; f-stop menor aumenta desfoque. Manter marca/interface no plano legível e usar profundidade para conduzir atenção. A API `CameraDOFSettings` documenta `focus_object`, `focus_distance` e `aperture_fstop`. [Blender DOF](https://docs.blender.org/api/main/bpy.types.CameraDOFSettings.html).

Caminho de validação: renderizar mesh de estudo com rotação e câmera, verificar espessura/silhueta/ordem das faces; depois executar script Blender em versão fixada com material, luz, motion blur e DOF. Comparar frames de detalhe e hero, tempo/memória e saída FFprobe. Enquanto Blender não for executado, marcar PBR, reflexos, sombras de contato e DOF como **planejados ou script não validado**. Render CPU simples é um animatic técnico, não acabamento premium.


Conexões no Vault: [[prompts/04-product-3d]] · [[ferramentas/blender]] · [[ferramentas/threejs]] · [[motion-design/TECNICAS]] · [[HOME]].
