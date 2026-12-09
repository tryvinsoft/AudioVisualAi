# Decisões

2026-12-09, Claude:

- **Produção separada**, para que a versão 2D e a 3D tenham timeline e aprovação próprias. Roteiro e voz são os mesmos; a voz não foi gerada de novo.
- **Mascote "Cadeado"**: o cadeado da explicação ganha rosto e expressões (sorriso, susto com tremor e suor, alívio), para o 3D contar a história sem pessoas nem marcas reais. Alternativa: personagem humano, que exigiria rig e lip sync; o cadeado não fala, só reage, e a narração é em off.
- **Three.js no Chrome (WebGL/Vulkan)**, sombras suaves e materiais simples, como no `tutorial-bolicho-do-juca`. É 3D real em tempo real, sem materiais PBR de estúdio nem render offline.
- **Texto em texturas de canvas** com a Outfit; legenda e cortina coral em uma camada 2D por cima.
- **Música e efeitos** reaproveitam `audio.py` e a lista de sons da 2D, porque os tempos são idênticos.
