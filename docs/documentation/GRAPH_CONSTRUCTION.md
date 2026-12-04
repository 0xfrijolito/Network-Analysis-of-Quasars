# Construcción del Grafo Adaptativo Consciente de Incertidumbre, *Diffusion Maps* y Taxonomía Probabilística — SOTA v2

Este documento formaliza la arquitectura geométrica y espectral implementada en [`notebooks/02_adaptive_graph_and_diffusion.ipynb`](../../notebooks/02_adaptive_graph_and_diffusion.ipynb) (y evaluada en ablaciones, propagación Monte Carlo y pruebas de foto-$z$ en [`notebooks/04_mc_robustness_and_baselines.ipynb`](../../notebooks/04_mc_robustness_and_baselines.ipynb)).

Un *assert* obligatorio (`assert_blind_features`) garantiza **0% de fuga de datos**: únicamente los excesos de color `dc_*` y sus incertidumbres `err_dc_*` (9D en Primaria, 6D en Extendida) entran en el cálculo de distancias, grafos, *Diffusion Maps*, GMM y Leiden.

---

## 1. Métrica Consciente de Incertidumbre Fotométrica

Para dos cuásares $i$ y $j$, en lugar de una métrica euclidiana o Manhattan no ponderada (que amplifica el ruido de bandas débiles NIR/MIR y cae hasta $-0.244$ en $\mathrm{MC\,ARI}$ según las ablaciones `A3a`/`A3b`), definimos la distancia normalizada por error con piso sistemático $\sigma_{\mathrm{sys}} = 0.05$ en las mismas **unidades estandarizadas adimensionales ($\sigma$)** que $\Delta c_{i,b}$ y $\tilde{\sigma}_{i,b}$:

$$\boxed{d_{ij} = \sqrt{\frac{1}{|B|} \sum_{b=1}^{B} \frac{(\Delta c_{i,b} - \Delta c_{j,b})^2}{\tilde{\sigma}_{i,b}^2 + \tilde{\sigma}_{j,b}^2 + \sigma_{\mathrm{sys}}^2}}}$$

Se recuperan $k_{\mathrm{cand}} = 150$ vecinos candidatos vía `BallTree` vectorizado y se re-evalúa exactamente $d_{ij}$ sobre los candidatos en Numba paralelo ($5.91\;\mathrm{s}$; tiempo total de ajuste SOTA en CPU para $N = 31{,}173$: **$12.13\;\mathrm{s}$** = $5.91\;\mathrm{s}$ kNN + $3.37\;\mathrm{s}$ CkNN/Lanczos + $2.85\;\mathrm{s}$ GMM). Fijar $k_{\mathrm{nn}} = k_{\mathrm{cand}} = 150$ reduce el truncamiento de vecinos CkNN al **$0.873\%$** (frente a $73.18\%$ en $k_{\mathrm{nn}} = 50$ y $12.05\%$ en $k_{\mathrm{nn}} = 120$).

---

## 2. Grafo Adaptativo CkNN y Self-Tuning Heat Kernel

El grafo no dirigido y ponderado $G = (V, E, W)$ combina dos resultados teóricos de aprendizaje de variedades bajo densidad no uniforme:

1. **Topología Continuous $k$-NN (CkNN; *Berry & Sauer 2019*):** Definiendo la escala local de cada nodo como la distancia a su $k_{\mathrm{scale}}$-ésimo vecino ponderado por error, $\sigma_i = d(i, i_{k_{\mathrm{scale}}})$ (con $k_{\mathrm{cand}} = k_{\mathrm{nn}} = 150$, $k_{\mathrm{scale}} = 15$), se forma la matriz dirigida $D_{\mathrm{dir}}$, se aplica **simetrización por unión** ($D = \max(D_{\mathrm{dir}}, D_{\mathrm{dir}}^\top)$) y se retiene una arista no dirigida $\{i, j\} \in E$ si y solo si:
   $$\frac{d_{ij}}{\sqrt{\sigma_i\,\sigma_j}} < \delta, \qquad \delta = 1.50.$$
   Berry & Sauer (2019) demuestran que CkNN converge de forma consistente al operador de Laplace–Beltrami en variedades con densidad heterogénea. En nuestros datos, CkNN elimina la localización extrema de autovectores observada en $k$-NN mutuo rígido ($\mathrm{GCC} = 94.61\%$, $\min \mathrm{Supp}_{\mathrm{eff}} = 5.7\times 10^{-4}$ en $k = 17$) y en el núcleo global-$\sigma$ (`A2`: $\min \mathrm{Supp}_{\mathrm{eff}} = 6.4\times 10^{-5}$, colapso **$1{,}086\times$**), elevando el soporte efectivo a $\mathrm{Supp}_{\mathrm{eff}}[1..6] = [0.0697, 0.1293, 0.1991, 0.1913, 0.2410, 0.1896]$.
2. **Afinidades Self-Tuning Heat Kernel (*Zelnik-Manor & Perona 2004*):**
   $$W_{ij} = \exp\!\left(-\frac{d_{ij}^2}{\sigma_i\,\sigma_j}\right), \qquad W_{ii} = 0, \qquad W = W^\top.$$

En la Muestra Primaria ($N = 31{,}173$), la **Componente Conexa Gigante (GCC)** retiene el **$100.0\%$ ($N_{\mathrm{GCC}} = 31{,}173 / 31{,}173$, $0$ nodos desconectados, $1{,}582{,}025$ aristas no dirigidas)**. La distribución de grado ponderado sobre $W_{\mathrm{GCC}}$ es regular ($\min = 0.193$, mediana $= 21.29$, media $= 23.59 \pm 11.54$, $\max = 136.42$, **$\mathrm{CV} = 0.489$**). El cuásar oscurecido hiperluminoso **IRAS 09104+4109** (`SDSS J091345.49+405628.1`, $z = 0.442$, $\Delta(W1-W2) = +8.74\sigma$) se recupera automáticamente como el **nodo periférico #1 de menor grado ponderado** de toda la red ($\mathrm{deg} = 1$, $w_{\mathrm{deg}} = 0.193$).

---

## 3. *Diffusion Maps*, Geometría Continua y Sensibilidad a $\alpha = 1$

Sobre $G_{\mathrm{GCC}}$, construimos el Laplaciano simétrico normalizado $L_{\mathrm{sym}} = I - \mathbf{D}^{-1/2} W \mathbf{D}^{-1/2}$ (espectralmente equivalente al operador de paseo aleatorio $P = \mathbf{D}^{-1} W$; *von Luxburg 2007*) y calculamos sus $m = 20$ menores autovalores $0 = \lambda_0 < \lambda_1 \le \dots \le \lambda_{19}$ ($\mu_\ell = 1 - \lambda_\ell$, verificado $\lambda_0 < 10^{-10}$).

Siguiendo a **Nadler, Lafon, Coifman & Kevrekidis (2005)** y **Coifman & Lafon (2006)**, las coordenadas de difusión a tiempo $t = 1$ son:

$$\Psi_t(i) = \big(\mu_1^t\,\psi_1(i),\; \mu_2^t\,\psi_2(i),\; \dots,\; \mu_d^t\,\psi_d(i)\big), \qquad \psi_\ell = \mathbf{D}^{-1/2} u_\ell.$$

La orientación de signos se fija únicamente con correlaciones fotométricas (`dc_g_r`, `dc_W1_W2`):
- **$\Psi_1$:** Eje de enrojecimiento por polvo óptico ($\rho_S(\Delta(g-r)) = +0.786$, $\rho_S(\Delta(u-g)) = +0.716$).
- **$\Psi_2$:** Eje de pendiente óptico–MIR / dilución por anfitriona ($\rho_S(\Delta(W1-W2)) = -0.595$, $\rho_S(\Delta(g-r)) = +0.478$).
- **$\Psi_3$:** Eje de intensidad del toroide de polvo caliente ($\rho_S(\Delta(W1-W2)) = +0.752$, $\rho_S(\Delta(K-W1)) = +0.462$).
- **Invarianza lineal y no lineal al redshift verificada:** $|\rho_S(z, \Psi_{1..3})| \le 0.0260$, $\mathrm{MI}(\Psi_{1..3}; z) \le 0.0178\;\mathrm{nats}$ y $|\rho_S(\mathrm{UKIDSS}, \Psi_{1..3})| \le 0.0722$. En validación cruzada 5-*fold*, la predictibilidad no lineal del redshift (Random Forest $R^2$) cae de **$0.8929$** (9D colores crudos) y **$0.4420$** (3D PCA crudo) a **$0.1138$** (9D $\Delta c_b$) y **$0.0373$** (3D $\Psi_{1..3}$; kNN $R^2 = 0.0194$).
- **Sensibilidad a normalización de densidad Coifman–Lafon ($\alpha = 1$ vs.\ $\alpha = 0$):** Las coordenadas continuas permanecen prácticamente invariantes ($|\rho_S(\Psi_{1..3})| = [0.9979, 0.9798, 0.9745]$, todos $\ge 0.975$; $\Delta\lambda_4(\alpha=1) = 0.0271$), mientras que las fronteras discretas del GMM se desplazan sobre la variedad unimodal ($\mathrm{ARI} = 0.5083$, $\mathrm{NMI} = 0.5575$), confirmando que los ejes continuos $\Psi_{1..3}$ son más fundamentales que cualquier partición dura. La sensibilidad al tiempo de difusión es mínima: $\mathrm{ARI}(t=1, 2, 4\text{ vs.\ }t=0) = 0.9211, 0.9622, 0.9198$.

---

## 4. Selección de $K$, GMM Probabilístico y Calibración de Incertidumbre

1. **Selección de $K = 4$** ([`results/figures/composite/sota_02_eigengap_and_stability.pdf`](../../results/figures/composite/sota_02_eigengap_and_stability.pdf)): Más allá de la partición binaria $K=2$ ($\Delta\lambda_2 = 0.0399$), la brecha espectral (*eigengap*) alcanza su máximo para $K \ge 3$ en **$K = 4$** ($\Delta\lambda_4 = 0.0369$). Ajustando GMM de covarianza completa con `n_init = 15` uniforme para todo $K \in [3, 10]$ (auditado también en `n_init = 25, 50`), se obtiene alta estabilidad entre 15 semillas (**1-vs-0 $\mathrm{Seed\,ARI} = 0.9903 \pm 0.0346$**; **105 pares $\mathrm{ARI} = 0.9820 \pm 0.0457$**, mediana $0.9999$), perturbaciones de vecindad ($k_{\mathrm{scale}} \in \{10, 20\}$ a $k_{\mathrm{nn}} = 150$: **$\mathrm{Cross}\text{-}k\,\mathrm{ARI} = 0.9629$**), silueta $0.3992$ y modularidad ponderada **$Q = 0.5201$** (*Newman & Girvan 2004*; *Newman 2006*), equivalente al **$73.8\%$** de la cota superior teórica por volumen **$Q_{\max,\mathrm{vol}} = 0.7050$** ($Q_{\max,\mathrm{node}} = 0.7147$).
2. **Modelo de Mezclas Gaussianas (GMM de covarianza completa) en espacio espectral normalizado:** Supera a *NJW $K$-Means* (`A5`, *Ng, Jordan & Weiss 2001*) al adaptarse a geometrías elipsoidales y proporcionar tres diagnósticos probabilísticos por cuásar:
   - Probabilidad posterior máxima `comm_prob` ($\sum_k p_{ik} = 1$ verificado por *assert*).
   - Entropía de frontera de Shannon `comm_entropy` $= -\sum_k p_{ik}\ln p_{ik}$, **calibrada frente a propagación Monte Carlo Nyström auto-excluida ($j \neq i$, $M = 50$, $\mathrm{MC\,ARI} = 0.7705 \pm 0.0030$; FullRebuild $0.7406 \pm 0.0065$)** con **$\rho_S = +0.6634$** ($p < 10^{-100}$): tasa de cambio del **$4.5\%$** en núcleo ($H < 0.05$, $N = 26{,}549$) frente a **$45.9\%$** en frontera ($H > 0.50$, $N = 1{,}351$; [`sota_04_mc_robustness.pdf`](../../results/figures/composite/sota_04_mc_robustness.pdf)).
   - *Score* continuo de anomalía `anomaly_score` $= -\log p(\mathbf{x}_i)$, cuyo percentil superior 1% ($N = 312$, $\ge 3.73$) está enriquecido **$2.05\times$** en detección Radio FIRST ($p = 2.9\times 10^{-8}$).
3. **Invarianza al redshift (Quality Gate 2):** Ordenando determinísticamente `C0..C3` por mediana creciente de `dc_g_r`, la varianza explicada por redshift es **$\varepsilon^2(z) = 0.00331$** ($H = 106.08$; reducción de **$135\times$ / $99.26\%$** frente a v1 `0.4479`) y la dependencia en el *survey* NIR es baja ($\text{Cramér's } V = 0.1220$).
4. **Arquetipos (`data/processed/sota_archetypes_top10.csv`):** 40 prototipos núcleo (10 por comunidad, `comm_prob = 1.000`, similitud coseno al centroide espectral $\ge 0.994$).
5. **Visualización UMAP 2D estrictamente post-hoc:** [`results/figures/composite/sota_02_graph_umap2d.pdf`](../../results/figures/composite/sota_02_graph_umap2d.pdf) se calcula después del clustering únicamente para inspección visual (la ablación `A4` demuestra que aplicar UMAP antes del grafo colapsa `MC_ARI` a **$0.300 \pm 0.047$**).

---

## 5. Escalabilidad en la Muestra Extendida ($N = 96{,}738$, Leiden Multiescala)

Sobre los $96{,}738$ cuásares Óptico–MIR (6 colores `dc_*`, `err_dc_*`, con $k_{\mathrm{cand}} = 50$, $k_{\mathrm{nn}} = 30$, $k_{\mathrm{scale}} = 10$, $\delta = 1.50$), el grafo adaptativo CkNN alcanza $\mathrm{GCC} = 100.0\%$ (**$1{,}756{,}811$ aristas**). Aplicando el algoritmo **Leiden** (*Traag, Waltman & van Eck 2019*) a la resolución óptima **$\gamma = 0.20$** (que domina a $\gamma = 0.30$ en modularidad, invarianza en $z$ y solapamiento con la muestra Primaria), se obtienen $K = 4$ comunidades conexas (`L0 = 29,759`, `L1 = 20,101`, `L2 = 23,122`, `L3 = 23,756`) con **$Q = 0.6286$** y **$\varepsilon^2(z) = 0.00050$** ($H = 50.97$), replicando el **$94.3\%$** de los Red QSOs (`C3` $\to$ `L3`), el **$89.1\%$** del núcleo azul (`C0` $\to$ `L0+L1`) y el régimen pobre en polvo caliente (`C1` $\to$ `L2`, $57.1\%$).

---

## Referencias

- Berry, T., & Sauer, T. (2019), *Foundations of Data Science*, 1, 1 ([arXiv:1606.02353](https://arxiv.org/abs/1606.02353)).
- Coifman, R. R., & Lafon, S. (2006), *Appl. Comput. Harmon. Anal.*, 21, 5.
- McInnes, L., Healy, J., & Melville, J. (2018), [arXiv:1802.03426](https://arxiv.org/abs/1802.03426).
- Nadler, B., Lafon, S., Coifman, R. R., & Kevrekidis, I. G. (2005), *NeurIPS 18*, 955 ([arXiv:math/0506090](https://arxiv.org/abs/math/0506090)).
- Newman, M. E. J., & Girvan, M. (2004), *Phys. Rev. E*, 69, 026113.
- Newman, M. E. J. (2006), *PNAS*, 103, 8577 ([arXiv:physics/0602124](https://arxiv.org/abs/physics/0602124)).
- Ng, A. Y., Jordan, M. I., & Weiss, Y. (2001), *NeurIPS 14*, 849.
- Traag, V. A., Waltman, L., & van Eck, N. J. (2019), *Sci. Rep.*, 9, 5233 ([arXiv:1810.08473](https://arxiv.org/abs/1810.08473)).
- von Luxburg, U. (2007), *Statistics and Computing*, 17, 395 ([arXiv:0711.0189](https://arxiv.org/abs/0711.0189)).
- Zelnik-Manor, L., & Perona, P. (2004), *NeurIPS 17*, 1601.
