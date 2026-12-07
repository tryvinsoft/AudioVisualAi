# Fixture independente de sincronização labial

O experimento produz uma personagem 2D original com boca dirigida por marcas de fonemas da mesma síntese portuguesa que gera o áudio. Ele não modifica as quatro propostas de storyboard em [DEMONSTRATIVOS.md](DEMONSTRATIVOS.md) e não representa uma produção aprovada.

[Assistir ao teste local](../logs/lip-sync-fixture-20261207/fixture.mp4) · [Contact sheet](../logs/lip-sync-fixture-20261207/contact-sheet.png) · [Resultado persistente](lip-sync-fixture-result.json).

## Método

O script solicita áudio e eventos de fonema à biblioteca eSpeak NG instalada, em modo de recuperação síncrona. A [API oficial](https://github.com/espeak-ng/espeak-ng/blob/master/src/include/espeak-ng/speak_lib.h) fornece posições temporais dos eventos. O áudio PCM é medido em janelas por frame; RMS modifica levemente a abertura de vogais. A escolha da forma da boca vem dos fonemas, sem abertura aleatória baseada somente no volume.

O mapeamento ilustrativo distingue fechamento bilabial `b/p/m`, contato lábio/dentes `f/v`, vogais arredondadas, vogais largas, abertura e repouso. A cada frame é usada a última marca cujo tempo não está no futuro. Silêncio final retorna ao repouso. O personagem não representa uma pessoa real, não há voz clonada e não houve API paga ou download de modelo.

## Resultado observado em 7 de dezembro de 2026

| Medida | Resultado |
|---|---|
| Texto | “Bia, meu mapa move a boca.” |
| Voz/áudio | Guia sintética pt-br; PCM mono, 22.050Hz, 2,155s |
| Vídeo | 59 frames, 24fps, 640×360; H.264/AAC com margem de silêncio final |
| Marcas retornadas | 23; 6 correspondem ao grupo de fechamento bilabial |
| Estados disponíveis | Repouso, fechado, labiodental, estreito, aberto, arredondado e largo |
| Marcas amostradas visualmente | 21 de 23; duas marcas curtas não aparecem na amostragem de 24fps |
| Maior atraso de quantização do início de marca | 41,33ms; intervalo do frame de 41,67ms |
| QC técnico | Passou em frames, FPS, resolução, streams e decodificação |

O contact sheet foi inspecionado: há diferenças visuais entre fechamento bilabial, abertura, arredondamento e contato labiodental, com indicação do fonema, frame e tempo. Não houve audição direta ou aprovação humana do sincronismo perceptivo.

A precisão acima é **precisão de agendamento**, calculada a partir das marcas geradas pelo próprio TTS. Não é medida independente de alinhamento fonético contra fala gravada, não mede atraso de reprodução/codec e não certifica qualidade de atuação. O mapeamento de visemas é aproximado, sem língua, rig facial detalhado ou coarticulação. Eventos mais curtos que um frame podem desaparecer, conforme o relatório demonstra.

## Testar e reproduzir

```bash
.venv/bin/python -m unittest discover -s testes -p test_lip_sync_fixture.py -v
.venv/bin/python scripts/lip_sync_fixture.py --output-dir /tmp/nova-fixture-lip-sync
```

O diretório de saída deve ser novo. O script depende somente do ambiente Python do estúdio, FFmpeg/FFprobe, biblioteca/dados eSpeak NG com pt-br e fontes DejaVu Sans. Não faz instalação automática. Uma segunda execução em diretório vazio foi realizada: marcas e quantização corresponderam à primeira execução; o resultado persistente registra a comparação do PCM. Essa reprodução foi local com as mesmas dependências, sem afirmar portabilidade ou determinismo em todas as versões.

Quatro testes passaram: fechamento bilabial distinto de vogais; ausência de antecipação de marcas futuras; perda explícita de eventos curtos; síntese real com PCM não silencioso e marcas de boca fechada/aberta. O teste de síntese é ignorado quando a biblioteca não está instalada. Arquivos de mídia e saídas temporárias continuam fora do Git; código e relatório permitem reconstrução.

Próxima validação: fala portuguesa gravada autorizada com alinhamento independente, transições com coarticulação e revisão auditiva/visual humana. O experimento atual é um componente técnico reutilizável, sem substituir essa avaliação.
