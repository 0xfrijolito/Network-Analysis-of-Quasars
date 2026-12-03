# Construcción del Grafo Adaptativo Consciente de Incertidumbre, *Diffusion Maps* y Taxonomía Probabilística — SOTA v2

Este documento formaliza la arquitectura geométrica y espectral implementada en [`notebooks/02_adaptive_graph_and_diffusion.ipynb`](../../notebooks/02_adaptive_graph_and_diffusion.ipynb) (y evaluada en ablaciones y Monte Carlo en [`notebooks/04_mc_robustness_and_baselines.ipynb`](../../notebooks/04_mc_robustness_and_baselines.ipynb)).

Un *assert* obligatorio (`assert_blind_features`) garantiza **0% de fuga de datos**: únicamente los excesos de color `dc_*` y sus incertidumbres `err_dc_*` (9D en Primaria, 6D en Extendida) entran en el cálculo de distancias, grafos, *Diffusion Maps*, GMM y Leiden.

---

## 1. Métrica Consciente de Incertidumbre Fotométrica

Para dos cuásares $i$ y $j$, en lugar de una métrica euclidiana o Manhattan no ponderada (que amplifica ruido de bandas débiles NIR/MIR y cae $-0.22$ en $\mathrm{MC\,ARI}$ según las ablaciones `A3a`/`A3b`), definimos la distancia normalizada por error con piso sistemático $\sigma_{\mathrm{sys}} = 0.05$:

$$\boxed{d_{ij} = \sqrt{\frac{1}{|B|} \sum_{b=1}^{B} \frac{(\Delta c_{i,b} - \Delta c_{j,b})^2}{\tilde{\sigma}_{i,b}^2 + \tilde{\sigma}_{j,b}^2 + \sigma_{\mathrm{sys}}^2}}}$$

Se recuperan $k_{\mathrm{cand}} = 120$ vecinos candidatos vía `BallTree` vectorizado y se re-evalúa exactamente $d_{ij}$ sobre los candidatos (tiempo total de ajuste SOTA en CPU para $N = 31{,}232$: **$8.60\;\mathrm{s}$**).

---

## 2. Grafo Adaptativo CkNN y Self-Tuning Heat Kernel

El grafo no dirigido y ponderado $G = (V, E, W)$ combina dos resultados teóricos de aprendizaje de variedades bajo densidad no uniforme:

1. **Topología Continuous $k$-NN (CkNN; *Berry & Sauer 2019*):** Definiendo la escala local de cada nodo como la distancia a su $k_{\mathrm{scale}}$-ésimo vecino ponderado por error, $\sigma_i = d(i, i_{k_{\mathrm{scale}}})$ (con $k_{\mathrm{nn}} = 50$, $k_{\mathrm{scale}} = 15$), se incluye una arista no dirigida $\{i, j\} \in E$ si y solo si:
   $$\frac{d_{ij}}{\sqrt{\sigma_i\,\sigma_j}} < \delta, \qquad \delta = 1.50.$$
   Berry & Sauer (2019) demuestran que CkNN converge de forma consistente al operador de Laplace–Beltrami en variedades con densidad heterogénea. En nuestros datos, CkNN elimina la localización extrema de autovectores observada en $k$-NN mutuo rígido ($\mathrm{Supp}_{\mathrm{eff}} \sim 3\times 10^{-4}$ en $k=17$) y en el núcleo global-$\sigma$ (`A2`: $\min \mathrm{Supp}_{\mathrm{eff}} = 6.4\times 10^{-5}$, colapso $1{,}080\times$), elevando el soporte efectivo a $\mathrm{Supp}_{\mathrm{eff}}[1..6] = [0.069, 0.144, 0.181, 0.192, 0.251, 0.189]$.
2. **Afinidades Self-Tuning Heat Kernel (*Zelnik-Manor & Perona 2004*):**
   $$W_{ij} = \exp\!\left(-\frac{d_{ij}^2}{\sigma_i\,\sigma_j}\right), \qquad W_{ii} = 0, \qquad W = W^\top.$$

En la Muestra Primaria ($N = 31{,}232$), la **Componente Conexa Gigante (GCC)** retiene **$N_{\mathrm{GCC}} = 31{,}231$ nodos ($99.997\%$)**. El único nodo desconectado (`community = -1`) es el cuásar oscurecido hiperluminoso **IRAS 09104+4109** (`SDSS J091345.49+405628.1`, $z = 0.442$), detectado automáticamente como anomalía topológica extrema.

---

## 3. *Diffusion Maps* y Geometría Continua

Sobre $G_{\mathrm{GCC}}$, construimos el Laplaciano simétrico normalizado $L_{\mathrm{sym}} = I - \mathbf{D}^{-1/2} W \mathbf{D}^{-1/2}$ (espectralmente equivalente al operador de paseo aleatorio $P = \mathbf{D}^{-1} W$; *von Luxburg 2007*) y calculamos sus $m = 20$ menores autovalores $0 = \lambda_0 < \lambda_1 \le \dots \le \lambda_{19}$ ($\mu_\ell = 1 - \lambda_\ell$, verificado $\lambda_0 < 10^{-10}$).

Siguiendo a **Nadler, Lafon, Coifman & Kevrekidis (2005)** y **Coifman & Lafon (2006)**, las coordenadas de difusión a tiempo $t = 1$ son:

$$\Psi_t(i) = \big(\mu_1^t\,\psi_1(i),\; \mu_2^t\,\psi_2(i),\; \dots,\; \mu_d^t\,\psi_d(i)\big), \qquad \psi_\ell = \mathbf{D}^{-1/2} u_\ell.$$

La orientación de signos se fija únicamente con correlaciones fotométricas (`dc_g_r`, `dc_W1_W2`):
- **$\Psi_1$:** Eje de enrojecimiento por polvo óptico ($\rho_S(\Delta(g-r)) = +0.788$, $\rho_S(\Delta(u-g)) = +0.716$).
- **$\Psi_2$:** Eje de pendiente óptico–MIR / dilución por anfitriona ($\rho_S(\Delta(W1-W2)) = -0.631$, $\rho_S(\Delta(g-r)) = +0.457$).
- **$\Psi_3$:** Eje de intensidad del toroide de polvo caliente ($\rho_S(\Delta(W1-W2)) = +0.736$).
- **Invarianza verificada:** $|\rho_S(Z, \Psi_{1..3})| \le 0.0277$ y $|\rho_S(\mathrm{UKIDSS}, \Psi_{1..3})| \le 0.0695$. La sensibilidad al tiempo de difusión es mínima: $\mathrm{ARI}(t=1, 2, 4\text{ vs. }t=0) = 0.9904, 0.9716, 0.9315$.

---

## 4. Selección de $K$, GMM Probabilístico y Calibración de Incertidumbre

1. **Selección de $K = 4$** ([`results/figures/sota_02_eigengap_and_stability.pdf`](../../results/figures/sota_02_eigengap_and_stability.pdf)): Más allá de la partición binaria $K=2$, la brecha espectral (*eigengap*) alcanza su máximo para $K \ge 3$ en **$K = 4$** ($\Delta\lambda_4 = 0.0333$), con convergencia de estabilidad entre 15 semillas ($\mathrm{Seed\,ARI} = 0.9794 \pm 0.0743$), perturbaciones de vecindad ($k_{\mathrm{nn}} \in \{40, 60\}$, $k_{\mathrm{scale}} \in \{10, 20\}$: $\mathrm{Cross}\text{-}k\,\mathrm{ARI} = 0.9246$), modularidad $Q = 0.5345$ y silueta $0.4058$.
2. **Modelo de Mezclas Gaussianas (GMM de covarianza completa) en espacio espectral normalizado:** Supera a *NJW $K$-Means* (`A5`, *Ng, Jordan & Weiss 2001*) al adaptarse a geometrías elipsoidales y proporcionar tres diagnósticos probabilísticos por cuásar:
   - Probabilidad posterior máxima `comm_prob` ($\sum_k p_{ik} = 1$ verificado por *assert*).
   - Entropía de frontera de Shannon `comm_entropy` $= -\sum_k p_{ik}\ln p_{ik}$, **calibrada frente a propagación Monte Carlo** ($\rho_S = +0.6577$, $p < 10^{-100}$: tasa de cambio del $4.4\%$ en núcleo $H < 0.05$ frente a $46.5\%$ en frontera $H > 0.50$; [`sota_04_mc_robustness.pdf`](../../results/figures/sota_04_mc_robustness.pdf)).
   - *Score* continuo de anomalía `anomaly_score` $= -\log p(\mathbf{x}_i)$, cuyo percentil superior 1% ($N = 313$, $\ge 3.57$) está enriquecido $1.82\times$ en detección Radio FIRST.
3. **Invarianza al redshift (Quality Gate 2):** Ordenando determinísticamente `C0..C3` por mediana creciente de `dc_g_r`, la varianza explicada por redshift es **$\varepsilon^2(Z) = 0.00335$** ($H = 107.76$; reducción de **$134\times$ / $99.25\%$** frente a v1 `0.4479`) y la dependencia en el *survey* NIR es baja ($\text{Cramér's } V = 0.1216$).
4. **Arquetipos (`data/processed/sota_archetypes_top10.csv`):** 40 prototipos núcleo (10 por comunidad, `comm_prob = 1.000`, similitud coseno al centroide espectral $\ge 0.998$ y grado ponderado intra-comunidad sobre la mediana).
5. **Visualización UMAP 2D estrictamente post-hoc:** [`results/figures/sota_02_graph_umap2d.pdf`](../../results/figures/sota_02_graph_umap2d.pdf) se calcula después del clustering únicamente para inspección visual (la ablación `A4` demuestra que aplicar UMAP antes del grafo colapsa `MC_ARI` a $0.307$).

---

## 5. Escalabilidad en la Muestra Extendida ($N = 96{,}738$, Leiden Multiescala)

Sobre los $96{,}738$ cuásares Óptico–MIR (6 colores `dc_*`, `err_dc_*`), el grafo adaptativo CkNN alcanza $\mathrm{GCC} = 100.0\%$ ($2{,}388{,}701$ aristas). Aplicando el algoritmo **Leiden** (*Traag, Waltman & van Eck 2019*, que garantiza comunidades conexas) con resolución $\gamma = 0.30$, se obtienen $K = 4$ comunidades (`L0 = 30,318`, `L1 = 33,945`, `L2 = 15,664`, `L3 = 16,811`) con $Q = 0.6017$ y **$\varepsilon^2(Z) = 0.00298$**, replicando el **78.7%** de los Red QSOs (`C3` $\to$ `L3`), el **99.1%** del núcleo azul (`C0` $\to$ `L0+L1`) y el régimen pobre en polvo caliente (`C1` $\to$ `L2`).

---

## Referencias

- Berry, T., & Sauer, T. (2019), *Foundations of Data Science*, 1, 1 ([arXiv:1606.02353](https://arxiv.org/abs/1606.02353)).
- Coifman, R. R., & Lafon, S. (2006), *Appl. Comput. Harmon. Anal.*, 21, 5.
- McInnes, L., Healy, J., & Melville, J. (2018), [arXiv:1802.03426](https://arxiv.org/abs/1802.03426).
- Nadler, B., Lafon, S., Coifman, R. R., & Kevrekidis, I. G. (2005), *NeurIPS 18* ([arXiv:math/0506090](https://arxiv.org/abs/math/0506090)).
- Newman, M. E. J. (2006), *PNAS*, 103, 8577 ([arXiv:physics/0602124](https://arxiv.org/abs/physics/0602124)).
- Ng, A. Y., Jordan, M. I., & Weiss, Y. (2001), *NeurIPS 14*, 849.
- Traag, V. A., Waltman, L., & van Eck, N. J. (2019), *Sci. Rep.*, 9, 5233 ([arXiv:1810.08473](https://arxiv.org/abs/1810.08473)).
- von Luxburg, U. (2007), *Statistics and Computing*, 17, 395 ([arXiv:0711.0189](https://arxiv.org/abs/0711.0189)).
- Zelnik-Manor, L., & Perona, P. (2004), *NeurIPS 17*, 1601.
