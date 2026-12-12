# Evaluation Results

- Number of images: 8
- Comparable images (with ground truth): 8
- MAE: 0.25
- Exact Count Accuracy: 87.5%
- Note: Metrik dihitung hanya pada gambar dengan ground truth jumlah koin.

| Image | Actual | Predicted | Abs Error | Exact | Time (s) | Status |
|---|---:|---:|---:|---|---:|---|
| demo_three_coins.png | 3 | 3 | 0 | True | 0.0039 | OK |
| tc001_one_coin.png | 1 | 1 | 0 | True | 0.0041 | OK |
| tc002_five_coins.png | 5 | 5 | 0 | True | 0.0184 | OK |
| tc003_no_coins.png | 0 | 0 | 0 | True | 0.0066 | OK |
| tc004_noise.png | 1 | 1 | 0 | True | 0.0071 | OK |
| tc005_uneven_lighting.png | 3 | 3 | 0 | True | 0.0051 | OK |
| tc006_touching_coins.png | 2 | 0 | 2 | False | 0.003 | OK |
| tc010_non_circular.png | 1 | 1 | 0 | True | 0.0044 | OK |
