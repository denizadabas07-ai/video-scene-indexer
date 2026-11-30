# Video Scene Indexer

Indexes abrupt scene changes and exports representative thumbnails. Combines HSV histogram distance with normalized pixel change on downsampled frames. The CLI reports scene start frame numbers, times, and scores.

Use Python 3.10 or newer.

```bash
python -m pip install -r requirements.txt
python make_demo.py --out outputs/demo.avi
python index_video.py outputs/demo.avi --thumbnails outputs/thumbnails
python -m unittest -v
```

The synthetic test contains three scenes with moving foreground geometry and two abrupt cuts. The frame count is 72 and cuts are at frames 24 and 48. That fixture uses a constant rate of 12 fps. Timestamps use frame index divided by nominal FPS. Variable-rate video, dissolves, and some flashes need a different detector. Minimum duration suppresses nearby cuts.

[Example index](examples/report.json) · [Frame 0](examples/frame-000000.png) · [Frame 24](examples/frame-000024.png) · [Frame 48](examples/frame-000048.png)

**Türkçe:** Videoda sert kesmeleri bulur ve sahne başlangıçlarını zaman damgası ve küçük resimle listeler. Yapay zekâ destekli portfolyo projesidir.
