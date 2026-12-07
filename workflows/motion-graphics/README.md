# Workflows de motion graphics

Esta biblioteca converte os quatro estudos de @o.bonatti em planos parametrizados para o pipeline comum. O [manifesto](manifest.json) contém tags para seleção, aliases e os caminhos dos quatro `template.json`.

| Template canônico | Alias preservado | Direção e entrada principal | Preview CPU |
| --- | --- | --- | --- |
| `editorial-documentary` | — | Fatos/fontes e composição editorial | Mapa sintético, rota, colagem, paralaxe e marca-texto |
| `ecommerce-commercial` | — | Produto/identidade/condições comprovadas | Cards genéricos, máscaras, continuidade de objeto e match cut |
| `software-advertisement` | `software-reference-ad` | Telas autorizadas e funcionalidades reais | Digitação, cursor, menu, tarefa e contador demonstrativos |
| `product-3d` | `premium-product-3d` | Dimensões, materiais e modelo reais | Mesh simples projetado em perspectiva em CPU |

Cada template especifica entradas, direção de arte, sequência em frames, elementos animáveis, câmera, transições, áudio, QC, arquivos editáveis e exportação. `defaults` contém FPS, resolução e duração; `motion_spec` fornece parâmetros editáveis da cena. `sequence` é o planejamento completo, não a alegação de que todas as suas ações sejam executadas pelo renderer atual. `render_capabilities` distingue o subconjunto de preview das técnicas que exigem engines/recursos adicionais.

Os tempos usam frames inteiros com fim exclusivo. Ao mudar FPS/duração, escalar todas as fronteiras em conjunto e verificar que as cenas cobrem `[0,duration_frames)` sem buracos. Na montagem definitiva, a duração medida da voz prevalece sobre estimativas. Os padrões de 1080p/60fps são alvos do template; o preview pode usar resolução menor e não comprova performance em alta resolução.

Acionamento compartilhado, na raiz do repositório:

```bash
.venv/bin/python studio.py motion-select --idea "Explique uma transformação com mapas e colagens"
.venv/bin/python studio.py motion-init estudo-editorial --title "Mapa de uma ideia" --idea "Um estudo editorial abstrato" --template editorial-documentary
.venv/bin/python studio.py motion-prepare projetos/estudo-editorial
```

Consultar o `--help` da CLI instalada para parâmetros extras. `motion-prepare` prepara o animatic/subconjunto técnico; revisar `timeline.json`, storyboard, assets e estado da produção antes do preview e antes de qualquer exportação definitiva. A aprovação é do usuário sobre conteúdo concreto e versão correspondente. O estúdio não cria essa aprovação por ter gerado um estudo.

Parâmetros de cena compartilhados:

```json
{
  "template": "product-3d",
  "title": "Forma em movimento",
  "palette": ["#181C27", "#E6DFAF", "#F7F3E9"],
  "motion_blur": 2,
  "product": {"label": "Produto demonstrativo", "kind": "card"},
  "claims": []
}
```

O spec fica em `timeline.scenes[].motion`; duração e FPS vêm da timeline. `motion_blur` indica amostras temporais do preview (1–4), sem equivalência automática ao shutter físico de Blender. `product.kind` permite `card`, `phone` ou `laptop`, como proxies geométricos. As descrições não substituem verificação de capacidade do renderer. Claims reais usam objetos `{text,source}` e precisam revisão de evidência antes da produção.

Recursos concretos compartilhados: `biblioteca/mapas-animados/synthetic-map.json`, `biblioteca/interfaces/task-board.json` e `biblioteca/dispositivos-3d/device-meshes.json`. São fixtures neutras; não representam marcas, geografia histórica, funcionalidades de um SaaS ou dimensões de um produto real.

Ferramentas externas continuam opcionais: usar HyperFrames/Lemo para motion por código quando instalados/validados, Blender/Three.js para 3D, ComfyUI/FLUX/LTX quando geração trouxer benefício e houver recursos, Fish/ElevenLabs para voz autorizada, Whisper para transcrição, Earshot/Real SFX/Openverse para sons com proveniência e FFmpeg para montagem/inspeção. A presença na documentação não significa integração real. Ver `documentacao/INTEGRACOES.md`.

A execução CPU prova animações e montagem do subconjunto descrito. Fidelidade de marca, qualidade publicitária, PBR, DOF, reflexos, narração e campanhas finais precisam assets próprios, motores apropriados, testes e revisão registrados. Os resultados observados devem ser lidos no relatório de validação do estúdio e nos arquivos de cada projeto.
