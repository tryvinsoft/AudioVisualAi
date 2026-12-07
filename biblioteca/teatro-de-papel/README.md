# Teatro de papel recortado

`papel.js` constrói, em Three.js, cenários e bonecos de papel com espessura, fibra e sombra real entre camadas. Surgiu na produção `bolota-e-a-lua-da-poca`; `fonte/cena.html` é o exemplo completo.

```js
import { S, mola, teatroDePapel } from '/papel.js';
const { papel, oval, grupo, olho, bocas, letras } = teatroDePapel(THREE, cena, 7);
```

| Função | Uso |
| --- | --- |
| `papel(pontos, cor, z, pai, opções)` | Recorte extrudado; `furos` abre um buraco de verdade |
| `oval`, `liso`, `pilula`, `fita` | Contornos com leve irregularidade de tesoura |
| `grupo(pai, x, y, z)` | Junta: girar o grupo gira o membro |
| `olho`, `bocas` | Devolvem funções que aplicam a expressão do frame |
| `letras`, `mostraLetras` | Letras recortadas que entram uma a uma; exigem Lato carregada |
| `S`, `mola`, `pulso`, `seg` | Curvas de tempo em frames |

O servidor do render precisa expor `papel.js`, como em `fonte/render.mjs`. A semente fixa mantém os recortes iguais em todos os renders; mudar a ordem de criação dos objetos muda os recortes.

Técnica, parâmetros e limites: `conhecimento/experimentos/teatro-de-papel.md`.
