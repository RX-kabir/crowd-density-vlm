| Condition | Exp. | Mode | n | MAE | MAE w/o top 1% | Median AE | RMSE | MAPE % | Density acc. % | F1 % | Recall L / M / H % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5-shot | A | Direct (greedy) | 1600 | 166.92 | 119.74 | 35.0 | 612.04 | 67.40 | 76.50 | 77.74 | 69 / 63 / 82 |
| 5-shot | A | Direct (greedy), CoT subset | 400 | 226.55 | 147.30 | 40.0 | 904.60 | 53.57 | 77.50 | 78.35 | 78 / 54 / 84 |
| 5-shot | A | Chain of thought (sampled) | 400 | 324.03 | 208.28 | 69.5 | 1349.49 | 106.00 | 81.00 | 80.67 | 75 / 49 / 92 |
| 5-shot | B | Direct (greedy) | 1600 | 229.29 | 149.43 | 31.0 | 1202.91 | 59.68 | 73.69 | 75.42 | 61 / 68 / 78 |
| 5-shot | B | Direct (greedy), CoT subset | 400 | 312.86 | 167.79 | 34.5 | 2035.88 | 45.26 | 71.25 | 72.85 | 67 / 52 / 78 |
| 5-shot | B | Chain of thought (sampled) | 400 | 203.07 | 163.70 | 42.5 | 574.27 | 68.22 | 80.75 | 80.37 | 71 / 48 / 92 |
| Zero-shot | A | Direct (greedy) | 1600 | 142.88 | 105.15 | 29.5 | 503.84 | 46.26 | 73.50 | 69.07 | 27 / 21 / 99 |
| Zero-shot | A | Direct (greedy), CoT subset | 400 | 163.22 | 125.69 | 35.0 | 513.90 | 34.79 | 74.25 | 70.45 | 33 / 23 / 98 |
| Zero-shot | A | Chain of thought (sampled) | 400 | 286.54 | 189.29 | 44.0 | 1233.84 | 53.56 | 76.75 | 72.42 | 53 / 18 / 99 |
| Zero-shot | B | Direct (greedy) | 1600 | 181.89 | 112.43 | 25.0 | 813.38 | 46.71 | 72.81 | 67.95 | 24 / 19 / 99 |
| Zero-shot | B | Direct (greedy), CoT subset | 400 | 210.74 | 130.97 | 27.0 | 898.95 | 35.78 | 74.00 | 69.88 | 29 / 23 / 98 |
| Zero-shot | B | Chain of thought (sampled) | 400 | 417.84 | 185.12 | 35.5 | 2819.76 | 63.20 | 76.75 | 74.02 | 47 / 27 / 98 |
| Zero-shot + density definition | A | Direct (greedy) | 1600 | 144.78 | 104.89 | 28.0 | 512.73 | 38.26 | 78.56 | 77.04 | 41 / 44 / 96 |
| Zero-shot + density definition | A | Direct (greedy), CoT subset | 400 | 159.64 | 124.69 | 32.0 | 503.64 | 33.56 | 81.50 | 80.34 | 51 / 49 / 97 |
| Zero-shot + density definition | A | Chain of thought (sampled) | 400 | 414.38 | 177.80 | 40.0 | 3021.35 | 78.19 | 78.75 | 77.05 | 44 / 42 / 97 |
| Zero-shot + density definition | B | Direct (greedy) | 1600 | 174.79 | 112.89 | 26.0 | 746.20 | 45.78 | 78.19 | 76.49 | 40 / 43 / 97 |
| Zero-shot + density definition | B | Direct (greedy), CoT subset | 400 | 199.40 | 135.73 | 30.5 | 778.79 | 34.44 | 80.25 | 78.78 | 49 / 44 / 97 |
| Zero-shot + density definition | B | Chain of thought (sampled) | 400 | 417.47 | 162.78 | 36.0 | 4262.61 | 72.02 | 80.00 | 79.17 | 51 / 49 / 95 |
