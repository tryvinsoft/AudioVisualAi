---
name: animated-maps
description: Constrói e revisa mapas animados com regiões, rotas, contornos e rótulos verificáveis para explicativos e motion graphics.
---

Leia `STUDIO.md` e retome a produção por `shared-skills/video-director/SKILL.md`. Esta skill especializa a cartografia dentro do storyboard existente; não precisa criar outra produção.

Reúna mapa ou geometria autorizada, projeção, extensão geográfica, período representado e fontes de cada afirmação. Identifique fronteiras atuais, áreas históricas, zonas incertas e rotas como camadas distintas. Uma seta de campanha não comprova controle territorial. Preserve coordenadas e proporções: mudanças de enquadramento devem transformar todas as camadas juntas.

Projete as camadas em coordenadas da composição e defina rótulos com escala legível, margem e ordem de entrada. Revele trajetos por progresso ao longo da linha e regiões por máscara ou preenchimento; use easing para guiar o olhar, sem sugerir uma velocidade ou cronologia que as fontes não sustentam. O movimento de câmera deve conectar localização, acontecimento e escala.

Registre no storyboard IDs das regiões e rotas, fonte, data, legenda, frames de revelação e intervalo de leitura. Use o template `editorial-documentary` quando o mapa integra uma narrativa documental. Não trate uma geometria esquemática como um mapa histórico validado.

Edite somente propriedades aceitas em timeline.json, na configuração `motion` das cenas `source: motion`. Converta dados geográficos através de um adaptador verificado quando disponível; não presuma importação de GeoJSON, georreferenciamento ou precisão cartográfica. Se faltar suporte, registre o recurso como pendente, sem ocultá-lo na renderização.

Prepare um preview com `python3 -m studio motion-prepare projetos/NOME`, valide e renderize conforme `shared-skills/rendering/SKILL.md`. Inspecione frames de abertura, meio e fim: alinhamento entre camadas, rótulos, consistência de fronteiras e separação visual entre território e percurso. Documente o que foi verificado em fontes e o que permanece ilustrativo.
