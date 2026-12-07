---
name: reference-video-analysis
description: Inspeciona um vídeo local autorizado, extrai evidências técnicas e desenvolve análise cena a cena para storyboard e motion design original.
---

Leia `STUDIO.md` e o contexto da produção. Preserve o arquivo original e registre origem, autorização e finalidade de uso. Um URL não comprova que download ou reutilização sejam permitidos; use o arquivo fornecido ou um método autorizado e verificado.

```bash
python3 -m studio reference-analyze CAMINHO_DO_VIDEO --output-dir DIRETORIO_DA_ANALISE
```

Use um diretório próprio e inspecione a saída para localizar metadata, frames, contact sheet e modelo de análise. O comando prepara evidências e um roteiro de inspeção; não deduz automaticamente composição, paleta, tipografia, curvas de movimento ou intenção narrativa.

Observe o vídeo e frames intermediários para delimitar planos, cortes e eventos. Para cada intervalo registre frames, duração, enquadramento, posição dos elementos, câmera, estados de interface, entrada e saída, transição, texto, cor, luz e som. Diferencie medidas dos metadados, observações visuais e hipóteses. Contact sheets espaçados podem perder ações rápidas; extraia frames adicionais com ferramenta verificada quando necessário.

Curvas de animação exigem observar posições em vários instantes; uma impressão visual não identifica os parâmetros exatos do easing. Voz e eventos sonoros dependem de audição ou transcrição efetiva; registre quando essa percepção não estiver disponível. Não afirme ter ouvido ou medido o que apenas supôs.

Transforme os princípios observados em storyboard técnico e proposta original, mantendo referências à evidência de cada plano. Converta a versão escolhida para timeline.json segundo os schemas, valide pelo CLI e use `shared-skills/storyboard/SKILL.md` para aprovação. Reutilizar duração ou gramática de transição não autoriza copiar assets, marcas ou sequência específica de terceiro.
