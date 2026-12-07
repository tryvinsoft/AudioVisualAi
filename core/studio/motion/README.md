# Motion procedural CPU

Backend reutilizável Python/Pillow 11.3.0 e FFmpeg. Renderiza frames RGB por código,
envia-os ao FFmpeg via stdin sem shell e produz MP4 H.264 silencioso. O pipeline
principal mistura os eventos de narração, música, SFX e legendas. Não chama APIs,
modelos generativos ou software de agentes.

```python
from pathlib import Path
from core.studio.motion import render_motion_clip, render_motion_frame

spec = {
    "template": "product-3d",
    "title": "Estudo de produto",
    "palette": ["#e7ebee", "#253448", "#517294"],
    "product": {"label": "Produto conceitual", "kind": "card"},
    "motion_blur": 3,
}
report = render_motion_clip(spec, Path("/tmp/preview-produto.mp4"),
                            width=320, height=180, fps=24, frames=72)
render_motion_frame(spec, 320, 180, 36, 72).save("/tmp/keyframe-produto.png")
```

O caminho de saída deve ter pai existente e não pode existir, inclusive como link.
O backend publica o arquivo após inspeção de codec, dimensões, FPS, frames e
decodificação completa. Há timeout de 180 segundos para produção/codificação,
limite de 30 segundos por clip, 60 fps e 2.073.600 pixels em dimensões pares.
Use previews pequenos neste computador. O limite de pixels aceita também 9:16;
não significa que renderizações longas em 1080p já tenham sido medidas.

`normalize_spec(dict)` valida e normaliza o contrato:

| Campo | Contrato |
| --- | --- |
| `template` | `editorial-documentary`, `ecommerce-commercial`, `software-advertisement`, `product-3d` |
| `title` | 1–120 caracteres; fonte reduz para caber na largura |
| `palette` | 3–5 cores `#RRGGBB`; fundo, texto e acento são as três primeiras |
| `motion_blur` | 1–4 amostras temporais determinísticas; padrão 1 |
| `product` | `label` de até 60 caracteres; `kind` = `card`, `phone` ou `laptop` |
| `claims` | no máximo uma `{text, source}`; texto de até 140 caracteres e fonte não vazia |
| `duration` | segundos opcionais; deve coincidir com `frames/fps`, tolerância de um frame |

Aliases aceitos: `software-reference-ad` e `premium-product-3d`, normalizados aos
identificadores acima. Campos desconhecidos são recusados. Fornecer uma fonte não
verifica uma claim automaticamente: o agente precisa conferir a evidência antes
de inseri-la. Os templates incluem identificação de estudo e recursos sintéticos;
as interfaces são demonstrativas e não representam funcionalidades de um produto
real. Nenhuma marca, campanha ou mapa histórico é reproduzido.

As técnicas têm implementação concreta:

- `components.py`: easing, inversão de curva Bézier, paralaxe por profundidade,
  máscara progressiva, tipografia com recorte, contador, digitação, cursor,
  revelação de rota por comprimento e continuidade de posição do mesmo objeto.
- `scenes.py`: mapa fictício, textura de papel determinística, colagem com camadas,
  seleção/percurso de pacote, quadro de tarefas com mudança de estado, notebook e
  apresentação de produto. Últimos 10% permanecem estáveis.
- `geometry.py`: malhas fechadas com oito vértices e seis faces, espessura,
  rotação/câmera orbital equivalente, projeção perspectiva, ordenação por
  profundidade, iluminação Lambert e texturas mapeadas por homografia.
- `renderer.py`: supersampling temporal opcional, frames e hash de especificação,
  pipe RGB com watchdog e publicação sem sobrescrita.

Os recursos compartilhados consumidos são
`biblioteca/mapas-animados/synthetic-map.json`,
`biblioteca/interfaces/task-board.json` e
`biblioteca/dispositivos-3d/device-meshes.json`. Existem padrões internos para
permitir uso do módulo isoladamente. As dimensões são unidades de estudo; não
representam medidas físicas de produtos reais. Há fallback de fonte para ambientes
sem DejaVu Sans; nesse caso a aparência muda. A reprodução visual exige a mesma
versão de Pillow, fontes e recursos. Não se promete identidade binária do MP4
entre versões de FFmpeg, apenas frames determinísticos no mesmo ambiente.

Este rasterizador de preview **não implementa** materiais PBR, reflexos físicos,
sombras de contato físicas, depth buffer, ray tracing, rigging, lip sync ou DOF
física. A sombra de apresentação é uma camada gráfica desfocada. O script Blender
preparado na biblioteca, quando disponível, tem ciclo de execução separado e não
torna esses recursos validados aqui. A finalidade do backend é estudar montagem,
hierarquia, componentes editáveis e transições com execução local verificável;
acabamento publicitário e revisão artística continuam exigindo trabalho específico.

Validação: `python3 -m unittest testes.test_motion -v` testa os quatro MP4s reais
320×180/24fps/48 frames, decodificação de keyframe, mudança observável entre frames,
determinismo dos frames, hold final, projeção 3D, easing e preservação de arquivos.
Nenhum teste afirma aprovação artística, análise auditiva ou fidelidade a marcas.

Fontes oficiais consultadas em 2026-12-07:
[Pillow Image](https://pillow.readthedocs.io/en/stable/reference/Image.html),
[ImageDraw](https://pillow.readthedocs.io/en/stable/reference/ImageDraw.html) e
[FFmpeg rawvideo](https://ffmpeg.org/ffmpeg-formats.html#rawvideo).
