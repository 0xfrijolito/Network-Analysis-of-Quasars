# Network Analysis of Quasars

![Python](https://img.shields.io/badge/python-3.10+-blue.svg)
![Jupyter](https://img.shields.io/badge/Jupyter-Notebooks-orange.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![Status](https://img.shields.io/badge/status-research-blueviolet)

Análisis no supervisado de poblaciones de cuásares del catálogo **SDSS DR16Q** mediante **teoría espectral de grafos y *Diffusion Maps*** usando exclusivamente fotometría multibanda (óptico–NIR–MIR).

---

## Idea Principal

Los métodos fotométricos tradicionales para clasificar cuásares suelen mezclarse con el **desplazamiento al rojo ($z$)** (por K-correcciones imperfectas y líneas de emisión cruzando filtros) y tratan los errores observacionales de forma uniforme.

Este proyecto propone un *pipeline* autocontenido en 4 notebooks que resuelve ambos problemas:

1. **Invarianza al redshift por construcción ($\Delta c(z)$):** En lugar de K-correcciones de un solo *template*, se calculan excesos de color normalizados respecto a la mediana y MAD móviles en $z$ sobre colores linealmente independientes (SDSS + UKIDSS $S/N \ge 3$ / 2MASS $\sigma \le 0.50\;\mathrm{mag}$ calibrados + WISE), reduciendo la varianza explicada por redshift en **135×** ($\varepsilon^2(z) = 0.00331$) y la predictibilidad no lineal (Random Forest $R^2$) de **$0.893$** a **$0.114$** (9D $\Delta c_b$) y **$0.037$** (3D $\Psi_{1..3}$).
2. **Grafo adaptativo consciente de incertidumbre:** Se construye un grafo **Continuous $k$-NN (CkNN)** ($k_{\mathrm{cand}} = k_{\mathrm{nn}} = 150$, $0.87\%$ truncamiento, $100\%$ GCC) con pesos *Self-Tuning* ($\sigma_i \sigma_j$) y distancias ponderadas por las incertidumbres fotométricas reales de cada banda, seguido de **Diffusion Maps** y **GMM** para obtener comunidades suaves con incertidumbre calibrada y detección de anomalías (dejando UMAP 2D solo para visualización).
3. **Validación astrofísica ciega:** Sin usar espectroscopía, radio ni rayos X durante el entrenamiento, se evalúan las comunidades resultantes frente a **Radio FIRST**, **vientos BAL ($z \ge 1.57$)**, **Rayos X (`XMM`/`2RXS`)** y propiedades espectroscópicas de **Wu & Shen (2022)** emparejadas 1-a-1 con pruebas exactas de McNemar en **Esquema~C** ($z, W2_0, \mathrm{survey}$), **Esquema~K** ($z, K_0, \mathrm{survey}$) y **Esquema~A** ($z, \log L_{\mathrm{bol}}$).
4. **Robustez, pruebas de foto-$z$ y *benchmarks*:** Propagación Monte Carlo Nyström auto-excluida ($j \neq i$) y reconstrucción completa, pruebas de estrés con errores de foto-$z$, estudio de ablación (`A0`–`A5`) y comparación justa contra **6 *baselines*** (`B1`–`B5` + `B1_errw` ponderado por error) en particiones nativas y a tamaño de cola fijo.

---

## Resultados Clave (Muestra Primaria $N = 31{,}173$ y Extendida $N = 96{,}738$)

El grafo primario (**31,173** cuásares, **100% GCC**, $1{,}582{,}025$ aristas, 9 colores $\Delta c(z)$) identifica **4 comunidades intrínsecas** ($\varepsilon^2(z) = 0.00331$, `Seed_ARI = 0.9903` [105 pares `0.9820`], `Cross_k_ARI = 0.9629`, $Q = 0.5201$ frente a $Q_{\max,\mathrm{vol}} = 0.7050$, replicadas en **96,738** cuásares con Leiden $\gamma = 0.20$: $Q = 0.6286$, $\varepsilon^2(z) = 0.00050$):

| Comunidad | $N$ (%) | $z_{\mathrm{med}}$ | Perfil Fotométrico | Validación Ciega (vs. `C0` emparejado 1-a-1; McNemar $q_{\mathrm{BH}}$) |
| :--- | :---: | :---: | :--- | :--- |
| **C0** | 11,611 (37.2%) | 1.25 | Núcleo Azul / Polvo Caliente | Control de referencia (Radio `5.6%` Esq. C / `3.9%` Esq. A, BAL `19.5%`, `Hβ` Pop A) |
| **C1** | 9,435 (30.3%) | 1.23 | Diluido por Galaxia / Pobre en Polvo Caliente | Radio **`3.14×`** Esq. C (**`2.45×`** Esq. K; **`2.91×`** Esq. A; mayor $\mathrm{med}\,\log_{10} R_i = 1.81$), sin exceso `BI_CIV` (`1.02×`), déficit MIR `+0.345 mag`, `Hβ` Pop B |
| **C2** | 6,107 (19.6%) | 1.38 | Transición Moderadamente Enrojecida | Radio **`1.89×`** Esq. C (**`2.33×`** Esq. A), BAL **`2.53×`**, `BI_CIV` **`5.32×`**, Rayos X **`0.62×`**, polvo SMC $E(B-V) = 0.040\;\mathrm{mag}$ |
| **C3** | 4,020 (12.9%) | 1.21 | **Cuásares Rojos (*Red QSOs*)** | Radio **`3.49×`** Esq. C (**`2.84×`** Esq. K; **`4.99×`** Esq. A), BAL **`3.57×`** ($z \ge 1.57$), `BI_CIV` **`8.34×`** (**`10.06×`** Esq. A), Rayos X **`0.55×`** (`0.46×` 2RXS), polvo SMC $E(B-V) = 0.101 \pm 0.007\;\mathrm{mag}$ |

* **Anomalía topológica periférica #1:** Dentro de la GCC al 100%, el algoritmo recupera automáticamente a `091345.49+405628.1` (**IRAS 09104+4109**, cuásar hiperluminoso oscurecido y radio-brillante clásico) como el nodo #1 de menor grado ponderado ($\mathrm{deg} = 1$, $w_{\mathrm{deg}} = 0.193$), complementado por la cola superior 1% de `anomaly_score >= 3.73` ($2.05\times$ enriquecida en Radio FIRST).
* **Estabilidad Monte Carlo y foto-$z$:** Nyström auto-excluido `MC_ARI = 0.7705 ± 0.0030` (`FullRebuild = 0.7406 ± 0.0065`; `0.00%` de saltos `C3`$\to$`C0`), con la entropía analítica del GMM calibrando la probabilidad empírica de cambio ($\rho_S = +0.663$: $4.5\%$ en núcleo vs.\ $45.9\%$ en frontera). Bajo estrés de foto-$z$, `C3` conserva $82\text{--}95\%$ de precisión ($73\text{--}86\%$ de *recall*) y $3.18\text{--}3.44\times$ de exceso radio emparejado en $z_{\mathrm{phot}}$.
* **Benchmark honesto frente a 6 *baselines* (`B1`–`B5` + `B1_errw`):** A tamaño de cola fijo (Panel~C), $K$-Means ponderado por varianza inversa (`B1_errw`) confirma que la ponderación por error impulsa la estabilidad (`MC_ARI = 0.814`) y alcanza una pureza geométrica Esquema~C comparable (`3.69×` frente a SOTA $\Psi_1$ `3.57×` y SOTA Nativo `3.53×`, dentro de ICs del 95% solapados), mientras que nuestro marco SOTA aporta de forma única calibración nativa superior sin umbralado posterior (`3.53×` vs.\ `3.23×`), coordenadas continuas multieje ($\Psi_1, \Psi_2, \Psi_3$) e incertidumbre posterior calibrada.

---

## Estructura del Repositorio

```text
Network-Analysis-of-Quasars/
├── notebooks/
│   ├── 01_data_curation_and_delta_colors.ipynb   # Curación DR16Q, UKIDSS+2MASS AB, extinción SF11 y Δc(z)
│   ├── 02_adaptive_graph_and_diffusion.ipynb     # Grafo CkNN ponderado por error, Diffusion Maps, GMM y Leiden 96k
│   ├── 03_blind_multilambda_validation.ipynb     # Validación ciega Radio/BAL/Rayos X, Wu & Shen (2022) y SEDs SMC
│   └── 04_mc_robustness_and_baselines.ipynb      # Propagación MC auto-excluida, foto-z, ablaciones y 6 baselines
├── scripts/
│   └── download_dustmaps.py                      # Descarga de mapas SFD98 (NGP/SGP) en data/dustmaps/
├── data/
│   └── processed/
│       ├── sota_archetypes_top10.csv             # 40 arquetipos centrales (top-10 por comunidad)
│       └── quasars_with_communities.csv          # Referencia v1 usada únicamente en la ablación A0
├── results/
│   ├── audit/referee_report.md                   # Auditoría interna adversarial
│   ├── figures/
│   │   ├── composite/                            # 10 figuras multipanel vectoriales (300 dpi)
│   │   └── panels/                               # 48 subfiguras individuales listas para LaTeX
│   └── tables/                                   # Tablas CSV y LaTeX (.tex) sincronizadas
├── docs/
│   ├── documentation/                            # Especificaciones matemáticas (datos, correcciones y grafo)
│   └── papers/REFERENCES.md                      # Índice de referencias bibliográficas
├── paper/
│   ├── main.tex                                  # Manuscrito completo en formato LaTeX A&A
│   ├── references.bib                            # Bibliografía BibTeX sincronizada
│   └── manuscript_draft.md                       # Borrador completo en Markdown sincronizado
├── config.yaml                                   # Configuración centralizada (rutas, seed, paleta y hardware)
├── SPEC.md                                       # Especificación y Quality Gates del proyecto
├── requirements.txt                              # Dependencias verificadas
└── README.md
```

---

## Instalación y Reproducción

```bash
# 1. Clonar el repositorio
git clone https://github.com/0xfrijolito/Network-Analysis-of-Quasars.git
cd Network-Analysis-of-Quasars

# 2. Crear y activar entorno virtual
python3 -m venv venv
source venv/bin/activate   # En Windows: venv\Scripts\Activate.ps1

# 3. Instalar dependencias exactas
pip install -r requirements.txt
```

### Datos necesarios
Los catálogos FITS originales (`data/raw/`), los mapas SFD98 (`data/dustmaps/`) y los archivos `.parquet` generados (`data/processed/*.parquet`) están excluidos de Git por tamaño:

1. **Mapas de polvo SFD98:**
   ```bash
   python scripts/download_dustmaps.py
   ```
2. **Catálogos oficiales SDSS DR16Q** en `data/raw/`:
   * `DR16Q_v4.fits` (Lyke et al. 2020 — SDSS SAS)
   * `dr16q_prop_May01_2024.fits.gz` (Wu & Shen 2022)
3. *(Opcional)* Descargar directamente los datasets procesados (`.parquet`) desde el repositorio público de datos en **Zenodo** (añadir enlace/DOI tras subirlos) en `data/processed/` para ejecutar los notebooks `02`–`04` sin reprocesar los FITS originales.
4. **Ejecutar los notebooks en orden (`01` $\to$ `04`):**
   ```bash
   jupyter nbconvert --to notebook --execute --inplace notebooks/01_data_curation_and_delta_colors.ipynb
   jupyter nbconvert --to notebook --execute --inplace notebooks/02_adaptive_graph_and_diffusion.ipynb
   jupyter nbconvert --to notebook --execute --inplace notebooks/03_blind_multilambda_validation.ipynb
   jupyter nbconvert --to notebook --execute --inplace notebooks/04_mc_robustness_and_baselines.ipynb
   ```

---

## Documentación Adicional

* [docs/OPEN_SCIENCE_GUIDE.md](docs/OPEN_SCIENCE_GUIDE.md) — **Guía de Ciencia Abierta:** explicación paso a paso de cada decisión, prueba estadística, métrica y resultado en lenguaje accesible para lectores fuera del área.
* [SPEC.md](SPEC.md) — Especificación técnica y criterios de validación (*Quality Gates*).
* [docs/documentation/](docs/documentation/) — Detalles de datos, corrección fotométrica y construcción del grafo.
* [docs/papers/REFERENCES.md](docs/papers/REFERENCES.md) — Bibliografía organizada por temática.
* [paper/main.tex](paper/main.tex) — Manuscrito LaTeX en formato A&A.
* [paper/manuscript_draft.md](paper/manuscript_draft.md) — Borrador del manuscrito en Markdown.
