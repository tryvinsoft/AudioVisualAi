# Revisão do animatic

Estado: proposta para revisão humana; sem aprovação e sem exportação final.

- Timeline/assets validados e QC técnico aprovado.
- Contact sheet inspecionado visualmente; três keyframes extraídos do vídeo renderizado.
- Decodificação, frames, FPS, streams e níveis analisados por ferramentas; não houve audição direta.
- Revisão de fluidez em velocidade real, voz natural e resolução de entrega continuam pendentes.

Análise de volume da ferramenta:

```text
Input #0, mov,mp4,m4a,3gp,3g2,mj2, from '/home/thxssio/AudioVisualAi/projetos/proposta-pov-estufa/previews/.render-2wix20zs/result.mp4':
  Metadata:
    major_brand     : isom
    minor_version   : 512
    compatible_brands: isomiso2avc1mp41
    encoder         : Lavf58.76.100
  Duration: 00:00:09.13, start: 0.000000, bitrate: 733 kb/s
  Stream #0:0(und): Video: h264 (Constrained Baseline) (avc1 / 0x31637661), yuv420p, 640x360 [SAR 1:1 DAR 16:9], 630 kb/s, 24 fps, 24 tbr, 12288 tbn, 48 tbc (default)
    Metadata:
      handler_name    : VideoHandler
      vendor_id       : [0][0][0][0]
  Stream #0:1(und): Audio: aac (LC) (mp4a / 0x6134706D), 48000 Hz, stereo, fltp, 98 kb/s (default)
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
size=N/A time=00:00:09.10 bitrate=N/A speed=1.42e+03x    
video:0kB audio:1712kB subtitle:0kB other streams:0kB global headers:0kB muxing overhead: unknown
[Parsed_volumedetect_0 @ 0x64840491dac0] n_samples: 876544
[Parsed_volumedetect_0 @ 0x64840491dac0] mean_volume: -29.2 dB
[Parsed_volumedetect_0 @ 0x64840491dac0] max_volume: -9.7 dB
[Parsed_volumedetect_0 @ 0x64840491dac0] histogram_9db: 16
[Parsed_volumedetect_0 @ 0x64840491dac0] histogram_10db: 92
[Parsed_volumedetect_0 @ 0x64840491dac0] histogram_11db: 468
[Parsed_volumedetect_0 @ 0x64840491dac0] histogram_12db: 1378

```

Ver documentacao/DEMONSTRATIVOS.md e PROJECT.md para limites específicos.
