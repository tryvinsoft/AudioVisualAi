# Revisão do animatic

Estado: proposta para revisão humana; sem aprovação e sem exportação final.

- Timeline/assets validados e QC técnico aprovado.
- Contact sheet inspecionado visualmente; três keyframes extraídos do vídeo renderizado.
- Decodificação, frames, FPS, streams e níveis analisados por ferramentas; não houve audição direta.
- Revisão de fluidez em velocidade real, voz natural e resolução de entrega continuam pendentes.

Análise de volume da ferramenta:

```text
Input #0, mov,mp4,m4a,3gp,3g2,mj2, from '/home/thxssio/AudioVisualAi/projetos/proposta-e-se-gravidade/previews/.render-panshnc4/result.mp4':
  Metadata:
    major_brand     : isom
    minor_version   : 512
    compatible_brands: isomiso2avc1mp41
    encoder         : Lavf58.76.100
  Duration: 00:00:09.17, start: 0.000000, bitrate: 425 kb/s
  Stream #0:0(und): Video: h264 (Constrained Baseline) (avc1 / 0x31637661), yuv420p, 640x360 [SAR 1:1 DAR 16:9], 311 kb/s, 24 fps, 24 tbr, 12288 tbn, 48 tbc (default)
    Metadata:
      handler_name    : VideoHandler
      vendor_id       : [0][0][0][0]
  Stream #0:1(und): Audio: aac (LC) (mp4a / 0x6134706D), 48000 Hz, stereo, fltp, 109 kb/s (default)
    Metadata:
      handler_name    : SoundHandler
      vendor_id       : [0][0][0][0]
Stream mapping:
  Stream #0:1 -> #0:0 (aac (native) -> pcm_s16le (native))
Output #0, null, to 'pipe:':
  Metadata:
    major_brand     : isom
    minor_version   : 512
    compatible_brands: isomiso2avc1mp41
    encoder         : Lavf58.76.100
  Stream #0:0(und): Audio: pcm_s16le, 48000 Hz, stereo, s16, 1536 kb/s (default)
    Metadata:
      handler_name    : SoundHandler
      vendor_id       : [0][0][0][0]
      encoder         : Lavc58.134.100 pcm_s16le
size=N/A time=00:00:00.00 bitrate=N/A speed=   0x    
size=N/A time=00:00:09.15 bitrate=N/A speed=1.36e+03x    
video:0kB audio:1720kB subtitle:0kB other streams:0kB global headers:0kB muxing overhead: unknown
[Parsed_volumedetect_0 @ 0x64972dd1a540] n_samples: 880640
[Parsed_volumedetect_0 @ 0x64972dd1a540] mean_volume: -29.2 dB
[Parsed_volumedetect_0 @ 0x64972dd1a540] max_volume: -9.2 dB
[Parsed_volumedetect_0 @ 0x64972dd1a540] histogram_9db: 110
[Parsed_volumedetect_0 @ 0x64972dd1a540] histogram_10db: 140
[Parsed_volumedetect_0 @ 0x64972dd1a540] histogram_11db: 360
[Parsed_volumedetect_0 @ 0x64972dd1a540] histogram_12db: 866

```

Ver documentacao/DEMONSTRATIVOS.md e PROJECT.md para limites específicos.
