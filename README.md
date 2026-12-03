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

1. **Invarianza al redshift por construcción ($\Delta c(z)$):** En lugar de K-correcciones de un solo *template*, se calculan excesos de color normalizados respecto a la mediana y MAD móviles en $z$ sobre colores linealmente independientes (SDSS + UKIDSS/2MASS calibrados + WISE), reduciendo la varianza explicada por redshift en **134×** ($\varepsilon^2(z) = 0.00335$).
2. **Grafo adaptativo consciente de incertidumbre:** Se construye un grafo **Continuous $k$-NN (CkNN)** con pesos *Self-Tuning* ($\sigma_i \sigma_j$) y distancias ponderadas por las incertidumbres fotométricas reales de cada banda, seguido de **Diffusion Maps** y **GMM** para obtener comunidades suaves con incertidumbre calibrada y detección de anomalías (dejando UMAP 2D solo para visualización).
3. **Validación astrofísica ciega:** Sin usar espectroscopía, radio ni rayos X durante el entrenamiento, se evalúan las comunidades resultantes frente a **Radio FIRST**, **vientos BAL**, **Rayos X (`XMM`/`2RXS`)** y propiedades espectroscópicas de **Wu & Shen (2022)** emparejadas 1-a-1 en $(z, L_{\mathrm{bol}})$ y en MIR libre de polvo.
4. **Robustez y *benchmarks*:** Propagación Monte Carlo de errores fotométricos, estudio de ablación y comparación justa contra `K-Means`, `GMM`, `HDBSCAN`, `SOM` y cortes fotométricos clásicos 2D.

---

## Resultados Clave (Muestra Primaria $N = 31{,}232$ y Extendida $N = 96{,}738$)

El grafo primario (**31,231** cuásares en la GCC, 9 colores $\Delta c(z)$) identifica **4 comunidades intrínsecas** ($\varepsilon^2(Z) = 0.00335$, `Seed_ARI = 0.9794`, `Cross_k_ARI = 0.9246`, replicadas en **96,738** cuásares con Leiden):

| Comunidad | $N$ (%) | $z_{\mathrm{med}}$ | Perfil Fotométrico | Validación Ciega (vs. `C0` emparejado en $z, L_{\mathrm{bol}}$) |
| :--- | :---: | :---: | :--- | :--- |
| **C0** | 11,718 (37.5%) | 1.24 | Núcleo Azul / Polvo Caliente | Control de referencia (Radio `3.85%`, BAL `19.4%`, `Hβ` Pop A) |
| **C1** | 9,287 (29.7%) | 1.24 | Diluido por Galaxia / Pobre en Polvo Caliente | Radio **`2.85×`** (mayor radio-loudness `log10 R = 1.82`), sin exceso `BI_CIV` (`1.02×`), déficit MIR `+0.35 mag`, `Hβ` Pop B |
| **C2** | 6,255 (20.0%) | 1.37 | Transición Moderadamente Enrojecida | Radio **`2.33×`**, BAL **`2.47×`**, `BI_CIV` **`6.83×`**, polvo SMC $E(B-V) = 0.046\;\mathrm{mag}$ |
| **C3** | 3,971 (12.7%) | 1.22 | **Cuásares Rojos (*Red QSOs*)** | Radio **`5.10×`** (**`3.46×`** en MIR), BAL **`3.32×`**, `BI_CIV` **`9.82×`**, Rayos X **`0.59×`** (absorbidos), polvo SMC $E(B-V) = 0.112\;\mathrm{mag}$ |

* **Anomalía topológica única fuera de la GCC:** El algoritmo aísla automáticamente a `091345.49+405628.1` (**IRAS 09104+4109**, un cuásar hiperluminoso oscurecido y radio-brillante clásico).
* **Estabilidad Monte Carlo:** `MC_ARI = 0.7735` (#1 frente a los 5 *baselines*; `0.00%` de saltos entre `C3` y `C0`), con la entropía analítica del GMM calibrando la probabilidad empírica de cambio ($\rho_S = +0.658$).

---

## Estructura del Repositorio

```text
Network-Analysis-of-Quasars/
├── notebooks/
│   ├── 01_data_curation_and_delta_colors.ipynb   # Curación DR16Q, UKIDSS+2MASS AB, extinción SF11 y Δc(z)
│   ├── 02_adaptive_graph_and_diffusion.ipynb     # Grafo CkNN ponderado por error, Diffusion Maps, GMM y Leiden 96k
│   ├── 03_blind_multilambda_validation.ipynb     # Validación ciega Radio/BAL/Rayos X, Wu & Shen (2022) y SEDs SMC
│   └── 04_mc_robustness_and_baselines.ipynb      # Propagación Monte Carlo, ablaciones y 5 baselines
├── scripts/
│   └── download_dustmaps.py                      # Descarga de mapas SFD98 (NGP/SGP) en data/dustmaps/
├── data/
│   └── processed/
│       ├── sota_archetypes_top10.csv             # 40 arquetipos centrales (top-10 por comunidad)
│       └── quasars_with_communities.csv          # Referencia v1 usada únicamente en la ablación A0
├── results/
│   ├── audit/referee_report.md                   # Auditoría interna adversarial (VERDICT: APPROVED)
│   ├── figures/
│   │   ├── composite/                            # 10 figuras multipanel vectoriales (300 dpi)
│   │   └── panels/                               # 48 subfiguras individuales listas para LaTeX
│   └── tables/                                   # Tablas CSV y LaTeX (.tex) sincronizadas
├── docs/
│   ├── documentation/                            # Especificaciones matemáticas (datos, correcciones y grafo)
│   └── papers/REFERENCES.md                      # Índice de referencias bibliográficas
├── paper/
│   └── manuscript_draft.md                       # Borrador completo de artículo (estilo MNRAS/A&A)
├── config.yaml                                   # Configuración centralizada (rutas, seed, paleta y hardware)
├── SPEC.md                                       # Especificación y Quality Gates del proyecto
├── requirements.txt                              # Dependencias verificadas
└── README.md
```

---

## Instalación y Reproducción

```bash
# 1. Clonar el repositorio
git clone https://github.com/<tu-usuario>/Network-Analysis-of-Quasars.git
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

* [SPEC.md](SPEC.md) — Especificación técnica y criterios de validación (*Quality Gates*).
* [docs/documentation/](docs/documentation/) — Detalles de datos, corrección fotométrica y construcción del grafo.
* [docs/papers/REFERENCES.md](docs/papers/REFERENCES.md) — Bibliografía organizada por temática.
* [results/audit/referee_report.md](results/audit/referee_report.md) — Reporte completo de auditoría científica.
* [paper/manuscript_draft.md](paper/manuscript_draft.md) — Borrador del manuscrito.
