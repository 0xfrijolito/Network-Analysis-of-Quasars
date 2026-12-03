# SPEC.md — Especificación Maestra para Equipo de Investigación Multi-Agente (LLM)

**Proyecto:** *Network Analysis of Quasars (v2 — SOTA Pipeline)*
**Título científico objetivo:** *Redshift-Invariant Photometric Network Analysis of Quasars: Uncovering Intrinsic AGN Subpopulations via Uncertainty-Aware Adaptive Graphs and Diffusion Maps on SDSS DR16Q*
**Audiencia objetivo:** Artículo publicable (*MNRAS*, *A&A* o *Astronomy & Computing*), 100% reproducible, modular y ejecutado/verificado de extremo a extremo por un equipo coordinado de agentes LLM.

---

## 1. Misión Científica y Preguntas de Investigación

### 1.1 Hipótesis central
Al eliminar la dependencia extrínseca en el desplazamiento al rojo ($z$) mediante **excesos de color relativos $\Delta c(z)$** e incorporar las **incertidumbres fotométricas observacionales** directamente en un **grafo adaptativo CkNN / Self-Tuning + Diffusion Maps**, la topología puramente fotométrica de los cuásares SDSS DR16Q recupera de forma no supervisada —sin usar espectroscopía, radio ni rayos X durante el entrenamiento— las poblaciones físicas intrínsecas fundamentales de AGNs:
1. **Cuásares Rojos (*Red QSOs*)** con exceso de emisión radio compacta (FIRST) y vientos de absorción ancha (BAL) a igual $z$ y $L_{\mathrm{bol}}$ (Klindt et al. 2019; Rosario et al. 2020; Fawcett et al. 2020, 2023).
2. **AGNs diluidos por galaxia anfitriona (*Host-diluted / Seyfert 1*)** en el infrarrojo medio (Stern et al. 2012; Assef et al. 2018).
3. **Gradientes continuos de la Secuencia Principal de Cuásares (*Eigenvector 1*)** trazados por $R_{\mathrm{FeII}} = \mathrm{EW}(\mathrm{Fe\,II}) / \mathrm{EW}(\mathrm{H}\beta)$ y $[\mathrm{O\,III}]\,\lambda 5007$ (Shen & Ho 2014).
4. **Anomalías fotométricas / objetos transicionales** (candidatos a LoBALs extremos, cuásares pobres en polvo caliente y fuentes fuertemente oscurecidas).

### 1.2 Reglas inviolables (*Anti-Patterns* prohibidos)
Ningún agente puede reintroducir los siguientes errores metodológicos:
1. **NO** usar K-correcciones de un único template promedio para construir las *features* del grafo (causa $\varepsilon^2(z) > 0.40$ por residuales de líneas de emisión y del mínimo a $1\;\mu\text{m}$).
2. **NO** aplicar UMAP antes de construir el grafo $k$-NN (UMAP distorsiona distancias globales; solo se permite UMAP 2D para visualización final).
3. **NO** exigir detección simultánea en 2MASS + GALEX para la muestra principal (descarta $>99\%$ de DR16Q e introduce sesgo extremo hacia objetos brillantes y azules).
4. **NO** multiplicar `sfdmap` por `0.86` adicional al usar coeficientes $R_X$ de Schlafly & Finkbeiner (2011, Tabla 6); siempre usar `sfdmap.SFDMap(..., scaling=1.0)`.
5. **NO** mezclar comunidades con `SDSS_DR16Q_spec.csv` sin convertir antes los centinelas exactos `0.0` a `NaN` (`df_clean_spec`).
6. **NO** usar *single-linkage* (`nx.connected_components`) sobre grafos de equivalencia estadística (produce encadenamiento espurio).
7. **NO** reportar diferencias brutas en `LOGMBH` o `LOGLBOL` como validación física sin descontar el sesgo de Malmquist (emparejamiento/estratificación en $z$ y $L_{\mathrm{bol}}$).
8. **NO** ejecutar Python fuera del entorno virtual `./venv/bin/python` (usar `MPLCONFIGDIR=/tmp/mpl`).

---

## 2. Datos de Entrada y Entorno Técnico

### 2.1 Entorno obligatorio
* Intérprete: `./venv/bin/python` (Python $\ge 3.10$, verificado con `./venv/bin/pip check`).
* Semilla global determinista: `SEED = 42` en NumPy, SciPy, scikit-learn, UMAP, Leiden/igraph y Monte Carlo.
* Rutas siempre derivadas de `PROJECT_ROOT = Path(__file__).resolve().parent.parent` (nunca rutas relativas frágiles).

### 2.2 Datos locales ya disponibles en el repositorio
| Recurso | Ruta | Descripción |
| :--- | :--- | :--- |
| Catálogo fotométrico DR16Q | `data/raw/DR16Q_v4.fits` | 750,414 cuásares (Lyke et al. 2020): SDSS `PSFMAG`/`ERR`, WISE `W1/W2`, UKIDSS `Y/J/H/K`, 2MASS `J/H/K`, GALEX `FUV/NUV`, `FIRST_FLUX`, `BAL_PROB`, `BI_CIV`, `XMM_SOFT_FLUX`, `2RXS_SRC_FLUX`, `PLATE`/`MJD`/`FIBER`. |
| Propiedades espectroscópicas DR16Q | `data/raw/dr16q_prop_May01_2024.fits.gz` | 750,414 filas (Wu & Shen 2022): `FEII_OPT_EW`, `HALPHA_BR`, `HBETA_BR`, `OIII5007`, `MGII_BR`, `CIV`, `LOGMBH`, `LOGLBOL`, `LOGLEDD_RATIO`. |
| Mapas de polvo SFD98 | `data/dustmaps/SFD_dust_4096_{ngp,sgp}.fits` | Mapas galácticos oficiales de Schlegel, Finkbeiner & Davis (1998). |
| Biblioteca de referencias | `docs/papers/REFERENCES.md` | 38 PDFs SOTA recién descargados + artículos preexistentes. |

---

## 3. Especificación Matemática y de Ingeniería por Fase

### Fase 1 — Curación de Datos, Unificación AB y Excesos de Color $\Delta c(z)$
**Notebook autocontenido:** `notebooks/01_data_curation_and_delta_colors.ipynb` (toda la lógica, funciones auxiliares y *asserts* de verificación viven directamente en el notebook)

1. **Definición de muestras (desde `DR16Q_v4.fits`):**
   * Cortes base de calidad: $0.05 < z \le 3.0$, `SN_MEDIAN_ALL >= 10`, SDSS `PSFMAG` en $(0, 30)$ con `PSFMAGERR` en $(0, 1.0)$, WISE `W1_MAG, W2_MAG > 0` con `W1_MAG_ERR, W2_MAG_ERR` en $(0, 0.5)$.
   * **Muestra Extendida (Óptico–MIR, $N \approx 96{,}738$):** Todos los objetos que pasan los cortes base.
   * **Muestra Primaria (Óptico–NIR–MIR completa, $N \approx 33{,}598$):** Subconjunto con cobertura NIR completa en `J, H, K` unificando **UKIDSS** (prioritario por profundidad, desde densidad de flujo $f_\nu[\mathrm{W\,m^{-2}\,Hz^{-1}}] \to \mathrm{Jy} \to m_{\mathrm{AB}}$) y **2MASS** (fallback donde falta UKIDSS, usando offsets Vega $\to$ AB: $J+0.894$, $H+1.374$, $K+1.840$), guardando bandera `nir_source in {"UKIDSS", "2MASS"}` y propagando errores exactos.
   * **GALEX opcional en luptitudes (*asinh*, Lupton et al. 1999):** Convertir `FUV`, `NUV` (y sus varianzas inversas `FUV_IVAR`, `NUV_IVAR`) a magnitudes *asinh* para análisis auxiliar en $z < 1.0$ sin perder flujos nulos/negativos.
2. **Extinción Galáctica ($A_X$):**
   * $E(B-V)_{\mathrm{SFD}}$ mediante `sfdmap.SFDMap(DUST_DIR, scaling=1.0)`.
   * $R_X$ de Schlafly & Finkbeiner (2011, Tabla 6: `u=4.239, g=3.303, r=2.285, i=1.698, z=1.263, J=0.709, H=0.449, K=0.302`) y Yuan et al. (2013: `W1=0.18, W2=0.16, FUV=8.24, NUV=8.20`).
   * Magnitudes aparentes des-enrojecidas: $m_{X,0} = m_{X,\mathrm{AB}} - A_X$.
3. **Colores linealmente independientes y Excesos de Color $\Delta c(z)$ (Richards et al. 2003; Krawczyk et al. 2015):**
   * Base Primaria (9 colores adyacentes): `u-g`, `g-r`, `r-i`, `i-z`, `z-J`, `J-H`, `H-K`, `K-W1`, `W1-W2`.
   * Base Extendida (6 colores adyacentes): `u-g`, `g-r`, `r-i`, `i-z`, `z-W1`, `W1-W2`.
   * Para cada color $c_b$, estimar la mediana móvil $m_b(z)$ y escala robusta $s_b(z) = 1.4826 \cdot \mathrm{MAD}_b(z)$ ordenando por $z$ con ventana adaptativa (mínimo $W = 400$ cuásares o interpolación *spline* sobre cuantiles en $z$):
     $$\Delta c_{i,b} = \frac{c_{i,b} - m_b(z_i)}{s_b(z_i)}, \qquad \tilde{\sigma}_{i,b} = \frac{\sqrt{\sigma_{i,b_1}^2 + \sigma_{i,b_2}^2}}{s_b(z_i)}$$
   * Recorte suave documentado solo de errores catastróficos no físicos (p. ej., $|\Delta c_{i,b}| > 15$ marcado como `is_extreme_outlier`, jamás borrado silenciosamente sin reportar conteo).
4. **Columnas de validación ciega retenidas (NUNCA usadas como entrada al grafo):**
   `SDSS_NAME, RA, DEC, Z, SN, PLATE, MJD, FIBER, FIRST_FLUX, BAL_PROB, BI_CIV, XMM_SOFT_FLUX, 2RXS_SRC_FLUX, nir_source, M_i_ref`.
5. **Salida obligatoria:**
   * `data/processed/dr16q_sota_nir_33k.parquet` (Muestra Primaria, $\sim 33.6\text{k}$ filas)
   * `data/processed/dr16q_sota_optmir_96k.parquet` (Muestra Extendida, $\sim 96.7\text{k}$ filas)
   * `data/processed/dr16q_spec_clean.parquet` (Catálogo Wu & Shen 2022 limpio: todos los `0.0` centinela $\to$ `NaN`, filtros físicos en FWHM/EW/`LOGMBH`/`LOGLBOL`, y columna derivada `R_FEII = FEII_OPT_EW / HBETA_BR_EW`).

**Quality Gate 1 (obligatorio para avanzar):**
* $0$ `NaN` en columnas de $\Delta c_b$ y $\tilde{\sigma}_b$.
* $|\rho_{\mathrm{Spearman}}(Z, \Delta c_b)| < 0.05$ para **todos** los colores $b$ en ambas muestras.
* $0$ centinelas `0.0` restantes en `dr16q_spec_clean.parquet` (verificado con `assert`).

---

### Fase 2 — Grafo Adaptativo Consciente de Incertidumbre y *Diffusion Maps*
**Notebook autocontenido:** `notebooks/02_adaptive_graph_and_diffusion.ipynb` (toda la lógica, funciones auxiliares y *asserts* espectrales viven directamente en el notebook)

1. **Métrica consciente de incertidumbre fotométrica:**
   * Para un par $(i, j)$, calcular la distancia normalizada por error (o versión robusta tipo Huber) con piso sistemático $\sigma_{\mathrm{sys}} = 0.05$:
     $$d_{ij} = \sqrt{\frac{1}{|B_{ij}|} \sum_{b \in B_{ij}} \frac{(\Delta c_{i,b} - \Delta c_{j,b})^2}{\tilde{\sigma}_{i,b}^2 + \tilde{\sigma}_{j,b}^2 + \sigma_{\mathrm{sys}}^2}}$$
   * Implementación eficiente y vectorizada usando búsqueda aproximada/exacta de $k_{\max}$ vecinos (BallTree / PyNNDescent / `sklearn.neighbors`) sobre $\Delta c$ seguida de re-evaluación exacta de $d_{ij}$ ponderado por error sobre los candidatos (debe correr en $< 90\text{ s}$ en CPU para $N = 33.6\text{k}$).
2. **Grafo Adaptativo CkNN / Self-Tuning Heat Kernel (Zelnik-Manor & Perona 2004; Berry & Sauer 2019):**
   * Escala local por nodo: $\sigma_i = d(i, i_{k_{\text{scale}}})$ (p. ej. $k_{\text{scale}} = 7$ o $10$).
   * Simetrización por $k$-NN mutuo (barriendo $k$ hasta garantizar $\mathrm{GCC} \ge 95\%$) con pesos adaptativos:
     $$W_{ij} = \exp\!\left(-\frac{d_{ij}^2}{\sigma_i\,\sigma_j}\right)$$
   * Extraer la Componente Conexa Gigante ($G_{\mathrm{GCC}}$) y etiquetar explícitamente los nodos fuera de la GCC como candidatos a anomalías extremas (`is_gcc = False`).
3. **Geometría continua — *Diffusion Maps* (Coifman & Lafon 2005/2006):**
   * Operador de paseo aleatorio $P = D^{-1}W$ (equivalente espectralmente a $L_{\mathrm{sym}} = I - D^{-1/2}WD^{-1/2}$).
   * Calcular los primeros $m = 20$ autovalores/autovectores no triviales ($\mu_1 \ge \mu_2 \ge \dots \ge \mu_m$) y coordenadas de difusión $\Psi_t(i) = (\mu_1^t \psi_1(i), \dots, \mu_d^t \psi_d(i))$ para $t = 1$ (verificando sensibilidad en $t \in \{1, 2, 4\}$).
   * Correlacionar $\Psi_1, \Psi_2, \Psi_3$ contra gradientes físicos (polvo $\Delta(g-i)$, toroide $\Delta(W1-W2)$, $R_{\mathrm{FeII}}$, radio/BAL).
4. **Comunidades, pertenencias probabilísticas y anomalías:**
   * **En la Muestra Primaria ($33.6\text{k}$):**
     * Selección de $K$ por convergencia de **Eigengap + Estabilidad ARI (15 semillas y barrido de $k$)** + **BIC/silhouette en GMM sobre coordenadas de difusión** (reportando también Modularidad $Q$ sin sobre-optimizarla).
     * Ajustar **GMM sobre coordenadas de difusión normalizadas** (y comparar con Ng–Jordan–Weiss $K$-Means) para obtener: etiqueta `community`, probabilidad máxima `comm_prob`, entropía de frontera `comm_entropy` y *score* de anomalía `-log p(x_i)`.
   * **En la Muestra Extendida ($96.7\text{k}$):**
     * Verificar escalabilidad y consistencia mediante **Leiden multiescala** (Traag et al. 2019; *Markov Stability* / parámetro de resolución $\gamma$) y confirmar que las poblaciones astrofísicas principales se replican en $N \approx 96\text{k}$.
   * **Arquetipos:** Top-10 por comunidad seleccionados por alta probabilidad posterior (`comm_prob`), grado ponderado intra-comunidad sobre la mediana y máxima proximidad al centroide espectral.
   * **Visualización:** Proyección **UMAP 2D dedicada** únicamente para figuras (jamás usada en el grafo).

**Quality Gate 2 (obligatorio para avanzar):**
* $\mathrm{GCC} \ge 95\%$ de la muestra.
* **Invarianza al redshift confirmada:** Kruskal–Wallis $\varepsilon^2(Z)$ entre comunidades **$< 0.05$** (reducción $> 85\%$ respecto a v1!).
* Estabilidad de partición: `Seed_ARI >= 0.90` y `Cross_k_ARI >= 0.75`.
* Existencia verificada de `data/processed/sota_communities_33k.parquet`, `data/processed/sota_communities_96k.parquet` y `data/processed/sota_archetypes_top10.csv`.

---

### Fase 3 — Validación Astrofísica Ciega Multi-$\lambda$ y Espectros Apilados
**Notebook autocontenido:** `notebooks/03_blind_multilambda_validation.ipynb` (toda la lógica y *asserts* de ceguera/centinelas viven directamente en el notebook)

1. **Regla estricta de ceguera:** Ninguna variable de esta fase pudo entrar en la Fase 2.
2. **Validación Radio, BAL y Rayos X (emparejada en $z$ y $L_{\mathrm{bol}}$):**
   * Comparar tasa de detección **FIRST (`FIRST_FLUX > 0`)**, radio-loudness aproximado $R = f_{\mathrm{radio}} / f_i$, fracción **BAL (`BAL_PROB > 0.5` o `BI_CIV > 0`)** y detección en **Rayos X (`XMM_SOFT_FLUX > 0` o `2RXS_SRC_FLUX > 0`)** entre comunidades.
   * **Control de emparejamiento (*Matched-Sample Control*, estilo Klindt+2019 / Fawcett+2023):** Para cada comunidad no estándar (especialmente Red QSOs), construir una submuestra de control de cuásares azules emparejada 1-a-1 en $(z, \log L_{\mathrm{bol}})$ (tolerancia $|\Delta z| < 0.05$, $|\Delta \log L_{\mathrm{bol}}| < 0.15$) y calcular intervalos de confianza *bootstrap* (1,000 iteraciones) y test exacto de Fisher / $\chi^2$ con BH-FDR.
3. **Validación Espectroscópica (*Eigenvector 1* y Motor Central):**
   * Cruzar con `dr16q_spec_clean.parquet` (`R_FEII`, `FEII_OPT_EW`, `HBETA_BR_FWHM`, `OIII5007_EW`, `OIII5007_FWHM`, `MGII_BR_FWHM`, `CIV_FWHM`, `LOGMBH`, `LOGLBOL`, `LOGLEDD_RATIO`).
   * Aplicar Kruskal–Wallis + Mann–Whitney pareado con **Benjamini–Hochberg FDR** ($q_{\mathrm{BH}} < 0.05$) + **Delta de Cliff ($|d|$)** tanto globalmente como **estratificado en 4 bins de $z$** y **residualizado por $(z, L_{\mathrm{bol}})$**.
   * Correlaciones parciales de Spearman entre coordenadas de difusión $(\Psi_1, \Psi_2, \Psi_3)$ y propiedades espectroscópicas controlando por $z$ y $L_{\mathrm{bol}}$.
4. **Espectros Compuestos Apilados (*Stacked Spectra*):**
   * Descargar espectros SDSS DR16 (vía URL pública de SDSS SAS usando `PLATE, MJD, FIBER`, con *fallback* documentado si no hay red) para al menos 30–50 objetos por comunidad dentro de una ventana común de redshift (p. ej. $1.2 \le z \le 1.8$ para comparar Red QSOs vs. Blue QSOs en el mismo rango rest-frame $\lambda_{\text{rest}} \in [1400, 4200]\;\mathrm{\AA}$), llevar a *rest-frame*, normalizar a $3000\;\mathrm{\AA}$, calcular la mediana y el intervalo 16–84%, y ajustar el enrojecimiento relativo $E(B-V)$ con curva de polvo SMC (Prevot/Gordon; Richards+2003).

**Quality Gate 3 (obligatorio para avanzar):**
* Reporte cuantitativo de detección Radio/BAL/X-ray con intervalos *bootstrap* en muestras emparejadas en $(z, L_{\mathrm{bol}})$.
* $0$ centinelas `0.0` en todos los tests espectroscópicos; todas las tablas corregidas por BH-FDR.
* Figuras publicables (300 dpi PDF, etiquetas LaTeX limpias): ECDF espectroscópicas residualizadas, diagrama de Secuencia Principal ($R_{\mathrm{FeII}}$ vs. $\mathrm{FWHM}(\mathrm{H}\beta)$), barras Radio/BAL emparejadas, mapa de coordenadas de difusión $\Psi_1$–$\Psi_2$ coloreado por propiedades físicas, y espectros apilados.

---

### Fase 4 — Robustez Monte Carlo, Ablaciones y Benchmarks contra *Baselines*
**Notebook autocontenido:** `notebooks/04_mc_robustness_and_baselines.ipynb` (toda la lógica de perturbación Monte Carlo y los 5 *baselines* viven directamente en el notebook)

1. **Propagación Monte Carlo de Incertidumbres Fotométricas:**
   * Generar $M = 50$ catálogos perturbados sumando ruido gaussiano $\mathcal{N}(0, \sigma_{\mathrm{mag}}^2)$ a cada magnitud observada, recomputar $\Delta c(z)$ y reasignar/reconstruir el grafo.
   * Reportar ARI medio $\pm$ std frente a la partición nominal y fracción de objetos estables (`assignment_stability >= 0.80`).
2. **Estudio de Ablación (justificación de cada decisión de diseño):**
   * (i) K-corrección 1-template vs. $\Delta c(z)$ (demostrando la caída de $\varepsilon^2(z)$).
   * (ii) Heat Kernel $\sigma$ global vs. Self-Tuning/CkNN $\sigma_i\sigma_j$.
   * (iii) Distancia $L_1$/Euclidiana sin pesos vs. distancia ponderada por error fotométrico.
   * (iv) Grafo directo vs. UMAP-antes-del-grafo.
3. **Benchmark justo contra *Baselines* sobre las mismas $\Delta c(z)$:**
   * `K-Means` directo en $\Delta c(z)$.
   * `GMM` directo en $\Delta c(z)$.
   * `HDBSCAN` (estilo Logan & Fotopoulou 2020).
   * `Self-Organizing Map (SOM)` (estilo Chen et al. 2025).
   * Cortes clásicos astrofísicos 2D: $\Delta(g-i)$ (Richards+2003) + $W1-W2 < 0.8$ (Stern+2012 / Assef+2018).
   * **Métricas de comparación (todas ciegas):** (a) Estabilidad Monte Carlo (ARI), (b) Pureza / enriquecimiento en Radio-FIRST y BAL a $(z, L_{\mathrm{bol}})$ emparejado, (c) Poder discriminativo en *Eigenvector 1* ($\varepsilon^2_{Z,L\text{-resid}}(R_{\mathrm{FeII}})$ y $[\mathrm{O\,III}]$), (d) Separación de anomalías raras, y (e) Tiempo de cómputo.

**Quality Gate 4 (obligatorio para avanzar):**
* Tabla maestra de ablación y benchmarks exportada a `results/tables/benchmark_comparison.csv` y figura comparativa en `results/figures/benchmark_summary.pdf`.
* Estabilidad Monte Carlo reportada con intervalos de confianza.

---

### Fase 5 — Auditoría Adversarial, Documentación y Borrador de Artículo
**Salidas:** `paper/manuscript_draft.md`, `results/tables/*.tex`, `README.md`, `docs/documentation/*.md`, `requirements.txt`.

* Auditoría independiente completa por `referee-auditor` verificando ausencia de *data leakage*, consistencia de $N$ en todas las tablas/figuras/texto, ejecución limpia de todos los tests y notebooks (`0` errores), y honestidad en limitaciones.
* Compilación de un borrador estructurado estilo *MNRAS*/*A&A* en `paper/manuscript_draft.md` (Abstract, Introduction, Data, Methodology, Results, Discussion, Conclusions, References citando `docs/papers/REFERENCES.md`).

---

## 4. Arquitectura del Equipo de Investigación Multi-Agente

### 4.1 Roles, responsabilidades y propiedad estricta de archivos

| Agente | Rol científico | Archivos de propiedad exclusiva | Depende de |
| :--- | :--- | :--- | :--- |
| **`principal-investigator`** | Coordinador / PI: gestiona el DAG, valida Quality Gates 1–4, resuelve conflictos científicos. | `SPEC.md`, coordinación del *board* y `plan.json` | — |
| **`data-curator`** | Astrofísica observacional: ingesta FITS, unificación UKIDSS/2MASS, extinción SF11/Yuan13, $\Delta c(z)$ y limpieza `df_clean_spec`. | `src/data_pipeline.py`, `notebooks/01_data_curation_and_delta_colors.ipynb`, `data/processed/dr16q_sota_*.parquet`, `data/processed/dr16q_spec_clean.parquet`, `tests/test_data_pipeline.py` | Inicio inmediato |
| **`network-architect`** | Teoría de grafos y manifolds: distancia por error, CkNN/Self-Tuning, Diffusion Maps, Spectral+GMM, Leiden 96k, arquetipos y UMAP 2D. | `src/graph_engine.py`, `notebooks/02_adaptive_graph_and_diffusion.ipynb`, `data/processed/sota_communities_*.parquet`, `data/processed/sota_archetypes_top10.csv`, `results/figures/diffusion_*.pdf`, `results/figures/graph_*.pdf`, `tests/test_graph_engine.py` | `data-curator` (Gate 1) |
| **`astrophysics-validator`** | Validación ciega multi-$\lambda$: Radio FIRST, BAL, Rayos X, $R_{\mathrm{FeII}}$/EV1 con emparejamiento $(z, L)$, BH-FDR y espectros apilados. | `src/validation.py`, `notebooks/03_blind_multilambda_validation.ipynb`, `results/tables/blind_validation_*.csv`, `results/figures/validation_*.pdf`, `results/figures/stacked_spectra_*.pdf` | `network-architect` (Gate 2) |
| **`benchmark-engineer`** | Rigor ML: propagación Monte Carlo de errores, estudio de ablación y comparación contra K-Means, GMM, HDBSCAN, SOM y cortes clásicos. | `src/benchmarks.py`, `notebooks/04_mc_robustness_and_baselines.ipynb`, `results/tables/benchmark_comparison.csv`, `results/tables/ablation_study.csv`, `results/figures/benchmark_*.pdf` | `network-architect` (Gate 2) |
| **`referee-auditor`** | Árbitro interno adversarial (solo lectura + tests de auditoría): intenta refutar resultados, busca fugas de datos, sesgos en $z$, errores numéricos y discrepancias texto–cifras. | `results/audit/referee_report.md` (no edita código productivo; abre incidencias a los dueños) | Gates 1, 2, 3, 4 |
| **`science-writer`** | Redacción científica y reproducibilidad: sincroniza `README.md`, `docs/documentation/`, `requirements.txt` y escribe `paper/manuscript_draft.md` + tablas LaTeX. | `README.md`, `requirements.txt`, `docs/documentation/*.md`, `paper/manuscript_draft.md`, `results/tables/*.tex` | `referee-auditor` (`APPROVED`) |

> **Regla de cero colisiones:** Dos agentes **nunca** editan el mismo archivo. Toda dependencia entre agentes pasa por artefactos inmutables versionados en `data/processed/` o `results/tables/` y un mensaje estructurado en el *board*.

### 4.2 Grafo de Ejecución (DAG de Tareas)

```text
[T1: data-curator] ──(Gate 1: |rho(Z,Δc)|<0.05, 0 sentinels)──► [T2: network-architect]
                                                                       │
                                           (Gate 2: eps²(Z)<0.05, GCC>=95%, ARI>=0.90)
                                                       ┌───────────────┴───────────────┐
                                                       ▼                               ▼
                                         [T3: astrophysics-validator]      [T4: benchmark-engineer]
                                         (Radio/BAL/X-ray/EV1/Stacks)      (MC Noise + 5 Baselines)
                                                       └───────────────┬───────────────┘
                                                                       ▼
                                                            [T5: referee-auditor]
                                                        (Adversarial QA: PASS / FAIL)
                                                                       │
                                                          ┌── FAIL ────┴──── PASS ──┐
                                                          ▼                         ▼
                                               (Fix loop por dueño)        [T6: science-writer]
                                                                       (README + Docs + Paper Draft)
```

---

## 5. Contratos de Interfaz y Protocolo de Comunicación del Swarm

### 5.1 Contrato de notebooks autocontenidos
1. **Todo en notebooks de Python (autocontenidos):** Toda función matemática, estadística, de construcción de grafos y de verificación (*inline unit tests / asserts*) vive directamente dentro de los 4 notebooks (`notebooks/01_*.ipynb` .. `notebooks/04_*.ipynb`), sin depender de módulos externos en `src/`. Cada notebook puede leerse y ejecutarse de arriba abajo de forma independiente usando `./venv`.
2. **Ejecución obligatoria sin errores:** Cada notebook debe ejecutarse íntegramente antes de declarar `[done]`:
   ```bash
   MPLCONFIGDIR=/tmp/mpl ./venv/bin/jupyter nbconvert --to notebook --execute --inplace notebooks/<notebook>.ipynb
   ```
3. **Verificaciones *inline* obligatorias (`assert`):**
   * En `01_data_curation_and_delta_colors.ipynb`: conversión UKIDSS flujo $\to$ AB, extinción `scaling=1.0`, $|\rho_S(Z, \Delta c_b)| < 0.05$ y `0` centinelas `0.0` en `dr16q_spec_clean.parquet`.
   * En `02_adaptive_graph_and_diffusion.ipynb`: simetría de $W$, ausencia de lazos ($W_{ii}=0$), autovalor trivial $\lambda_1 \approx 0$ en GCC, suma de probabilidades GMM $= 1$, $\varepsilon^2(Z) < 0.05$ y reproducibilidad exacta con `SEED = 42`.

### 5.2 Formato estándar de reporte en el *board* al cerrar cada tarea
Todo agente, al terminar, debe publicar un reporte estructurado citando al siguiente agente y al `@principal-investigator`:
```text
@<siguiente-agente> @principal-investigator [done] <Fase / Tarea>
- Artefactos generados: <rutas exactas + dimensiones + 0 NaN>
- Quality Gate: <métricas exactas frente a los umbrales de SPEC.md>
- Tests / Notebooks: <comando ejecutado y resultado: 0 errors>
- Hallazgos clave / Advertencias: <cifras exactas listas para validación/paper>
```

### 5.3 Lista de verificación del `referee-auditor` (Criterios de rechazo inmediato)
El `referee-auditor` debe emitir `REJECTED` si detecta cualquiera de estos fallos:
1. Cualquier variable de validación ciega (Radio, BAL, Rayos X, espectroscopía, `Z`) filtrada como *feature* en `src/graph_engine.py`.
2. $\varepsilon^2(Z) \ge 0.05$ en las comunidades primarias sin justificación física demostrada.
3. Presencia de `0.0` exactos en `FEII_OPT_EW`, `HBETA_BR_FWHM`, `OIII5007_EW`, `LOGMBH`, `LOGLBOL` durante los tests estadísticos.
4. Diferencias en `N` entre `data/processed/*.parquet`, `results/tables/*.csv`, notebooks y `README.md` / `paper/manuscript_draft.md`.
5. Cualquier afirmación de superioridad sobre *baselines* no respaldada por métricas e intervalos de confianza de `results/tables/benchmark_comparison.csv`.
6. Figuras con texto solapado, símbolos LaTeX rotos (`[\AA]` sin renderizar), leyendas faltantes o ejes mal etiquetados (verificación visual obligatoria con `read_file`).

---

## 6. Estructura Objetivo del Repositorio

```text
Network-Analysis-of-Quasars/
├── SPEC.md                                        # Este documento (contrato maestro del swarm)
├── src/
│   ├── __init__.py
│   ├── data_pipeline.py                           # Ingesta DR16Q, UKIDSS/2MASS AB, SF11/Yuan13, Δc(z), df_clean_spec
│   ├── graph_engine.py                            # Métrica por error, CkNN/Self-Tuning, Diffusion Maps, GMM/Leiden
│   ├── validation.py                              # Emparejamiento (z,L), Radio/BAL/X-ray, EV1, BH-FDR, stacked spectra
│   └── benchmarks.py                              # Monte Carlo de errores, ablaciones y 5 baselines
├── tests/
│   ├── test_data_pipeline.py
│   └── test_graph_engine.py
├── notebooks/
│   ├── 01_data_curation_and_delta_colors.ipynb
│   ├── 02_adaptive_graph_and_diffusion.ipynb
│   ├── 03_blind_multilambda_validation.ipynb
│   └── 04_mc_robustness_and_baselines.ipynb
├── data/
│   ├── raw/                                       # DR16Q_v4.fits, dr16q_prop_May01_2024.fits.gz (gitignored)
│   ├── dustmaps/                                  # SFD98 NGP/SGP (gitignored)
│   └── processed/                                 # dr16q_sota_*.parquet, sota_communities_*.parquet, sota_archetypes_top10.csv
├── results/
│   ├── audit/referee_report.md                    # Dictamen adversarial interno
│   ├── figures/                                   # Figuras finales vectoriales (PDF 300 dpi)
│   └── tables/                                    # Tablas CSV y LaTeX (.tex) sincronizadas
├── paper/
│   └── manuscript_draft.md                        # Borrador completo estilo MNRAS/A&A
├── docs/
│   ├── documentation/                             # Documentación matemática sincronizada
│   └── papers/REFERENCES.md                       # Índice de los 38+ papers de referencia
├── requirements.txt
└── README.md
```

---

## 7. Cómo lanzar el equipo de agentes a partir de este `SPEC.md`

Para que un coordinador LLM ejecute este proyecto completo de forma autónoma usando un swarm:
1. Verificar `./venv` (instalando `pyarrow`, `pytest`, `igraph`, `leidenalg`, `hdbscan`, `minisom` si faltan para los *baselines* y *parquet*).
2. Crear el swarm siguiendo la Sección 4 (`data-curator`, `network-architect`, `astrophysics-validator`, `benchmark-engineer`, `referee-auditor`, `science-writer`), pasando a cada agente su sección exacta de `SPEC.md` y sus archivos exclusivos.
3. Exigir aprobación explícita de cada **Quality Gate (1 $\to$ 4)** y el dictamen `APPROVED` de `referee-auditor` antes de que `science-writer` cierre `paper/manuscript_draft.md` y `README.md`.
