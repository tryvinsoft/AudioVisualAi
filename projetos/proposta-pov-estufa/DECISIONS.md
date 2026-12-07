# Decisões da proposta

- 2026-12-07 [codex]: produzir animatic original leve para revisão, sem aprovação ou exportação final.
- Voz antes de animação: duração de cada plano vem da duração real da guia sintetizada, com margem; texto e legenda preservados.
- eSpeak NG via biblioteca C instalada; CLI ausente. Usar guia pt-br sem alegar voz natural ou clonagem. API conferida em https://github.com/espeak-ng/espeak-ng/blob/master/src/include/espeak-ng/speak_lib.h.
- Guardar fonte reprodutível em scripts/build_demonstratives.py; catálogo com origem/licença/checksum; vídeo bruto sintético permanece intacto quando aplicável.
- Recursos 3D CPU usam perspectiva e malhas simples, sem afirmar PBR/DOF ou render Blender.

- Revisão2: contador mm:ss corrigido ou abertura da porta condicionada ao alcance da mão; cues colocados no frame do evento visual. Mídia anterior preservada no catálogo.

- Revisão3: botão visível em coordenadas do cenário; dedo acompanha o controle antes de disparar a abertura. Preview e keyframe atualizados, fontes anteriores preservadas.

- 2026-12-07. Aprovação humana expressa da versão apresentada para exportação local com a voz-guia. O registro e o hash estão em approvals.json.
