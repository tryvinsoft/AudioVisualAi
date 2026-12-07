---
name: style-learning
description: Aprende um estilo de edição a partir de três a cinco vídeos de referência locais e cria uma folha de estilo original para a biblioteca; use quando o usuário fornecer referências e quiser um estilo reutilizável.
---

Leia `STUDIO.md` e `conhecimento/analise-de-referencias/APRENDER-ESTILO.md`. São necessários três a cinco arquivos locais que o usuário possa usar para estudo. Com menos, peça mais: um vídeo mostra uma escolha, não um padrão.

```bash
python3 -m studio style-learn a.mp4 b.mp4 c.mp4 --name nome-do-estilo --output-dir DIR --transcribe
```

O comando extrai frames, cortes candidatos, duração dos planos, movimento, cor, pausas, volume e, com `--transcribe`, fala. Ele mede; **você interpreta**.

1. Abra as folhas de contato e os frames de cada vídeo. Para transições e efeitos, extraia mais frames em volta dos cortes.
2. Leia a transcrição e separe gancho, desenvolvimento, virada e fechamento, com tempos.
3. Complete a tabela de `ANALISE.md`. Cada linha cita vídeo e tempo, o princípio técnico e como será diferente aqui. Padrão é o que se repete na maioria das referências; o resto é exceção.
4. Só descreva música, timbre e efeitos sonoros se puder ouvi-los. Medida de volume não é audição.
5. Complete os campos `A INTERPRETAR` do rascunho com princípios próprios. Não leve nome, logotipo, bordão, paleta, fonte exclusiva ou combinação que identifique o criador.
6. Registre a técnica no Vault, ligada à folha, e crie efeito novo por `motion-effects` apenas se nenhum existente servir.
7. Apresente a folha e o storyboard de um demonstrativo original. **Produza o demonstrativo depois da aprovação do usuário.**
8. Avalie o preview contra `qualidade`, ajuste a folha e registre o que mudou e por quê.
9. Publique com `style-save DIR/nome-do-estilo.json`. Use `experimental` até haver demonstrativo avaliado; `validado` exige evidência e `--approval` com a referência da aprovação real.

Não versione os vídeos de referência nem seus frames.
