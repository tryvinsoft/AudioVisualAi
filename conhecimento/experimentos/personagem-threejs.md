---
id: experimento-personagem-threejs
titulo: Personagem 3D articulado em Three.js
tipo: experimento
categoria: experimentos
descricao: Receita de personagem, poses, contador e câmera por frame usada num Reel de 28s.
tags:
- animacao-3d
- personagem
ferramentas:
- Three.js
- Piper
fontes:
- ../../projetos/e-se-um-real-por-segundo/fonte/cena.html
criado_em: '2026-12-07'
ultima_revisao: '2026-12-07'
versao: 1.0.0
status: testado
dependencias: []
projetos:
- e-se-um-real-por-segundo
testes:
- 840 frames 1080x1920 a 30fps em cerca de 80s na RTX 3050; QC técnico e contact sheet inspecionados
limitacoes:
- Sem lip sync, cinemática inversa ou colisão
- Qualidade percebida e áudio aguardam revisão humana
agente_responsavel: claude
---

# Personagem 3D articulado em Three.js

- Grupos hierárquicos formam o esqueleto; cada pose é um conjunto de ângulos e a ação interpola poses.
- Peso: agachar antes do salto, esticar no ar, agachar na queda e tremer a câmera no impacto.
- Voz primeiro. Os marcos do contador caem no fim do número falado, medido pelos silêncios do WAV.
- No contador logarítmico, devolver o valor exato nos marcos: `exp(log(60))` arredondado para baixo mostra 59.
- Chrome headless usa a NVIDIA com `--use-angle=vulkan --enable-features=Vulkan`.
- Conferir sobreposição entre contador, legenda, rosto e letreiros também durante movimentos de câmera.

Conexões: [[ferramentas/threejs]] · [[motion-design/TECNICAS]] · [[HOME]].
