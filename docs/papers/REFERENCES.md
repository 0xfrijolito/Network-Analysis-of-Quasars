# Biblioteca de Referencias — Network Analysis of Quasars

Índice estructurado de los artículos utilizados como documentación y soporte científico del proyecto, organizados en 4 carpetas temáticas dentro de `docs/papers/` (los PDFs locales están ignorados en `.gitignore` para mantener ligero el repositorio de GitHub; cada entrada incluye su identificador abierto).

---

## 1. Catálogos y Datos Observacionales (`docs/papers/01_catalogs_and_data/`)

| Archivo | Referencia | ID / Fuente | Aporte al proyecto |
| :--- | :--- | :--- | :--- |
| `Lyke_2020_ApJS_250_8.pdf` | Lyke et al. (2020), *The SDSS Quasar Catalog: Sixteenth Data Release (DR16Q)* | ApJS 250, 8 | Catálogo maestro fotométrico y de banderas (`DR16Q_v4.fits`). |
| `Wu_2022_ApJS_263_42.pdf` | Wu & Shen (2022), *A Catalog of Quasar Properties from SDSS DR16* | ApJS 263, 42 | Propiedades espectroscópicas (`dr16q_prop_May01_2024.fits.gz`) usadas en validación ciega. |
| `Rakshit_2020_ApJS_249_17.pdf` | Rakshit et al. (2020), *Spectral Properties of Quasars from SDSS DR14* | ApJS 249, 17 | Referencia de medición de líneas anchas y continuo en SDSS. |
| `1910.10395v2.pdf` | Rakshit, Stalin & Kotilainen (2020), *Spectral Properties of Quasars from SDSS DR14* (preprint) | arXiv:1910.10395 | Preprint arXiv del catálogo espectroscópico DR14 (misma referencia que `Rakshit_2020_ApJS_249_17.pdf`). |

---

## 2. Física de Cuásares, SEDs, Extinción, Colores Relativos y Red QSOs (`docs/papers/02_quasar_physics_and_sed/`)

| Archivo | Referencia | ID / Fuente | Aporte al proyecto |
| :--- | :--- | :--- | :--- |
| `1983ApJ...268..582M` | Malkan (1983), *The Ultraviolet Excess of Luminous Quasars. II. Evidence for Massive Accretion Disks* | ApJ 268, 582–590 *(PDF sin extensión `.pdf`)* | Referencia clásica de emisión del disco de acreción UV–óptico–IR en cuásares luminosos. |
| `Lupton_1999_Asinh_Magnitudes.pdf` | Lupton, Gunn & Szalay (1999), *A Modified Magnitude System (asinh / Luptitudes)* | arXiv:astro-ph/9903081 | Manejo riguroso de flujos nulos o negativos (GALEX auxiliar). |
| `VandenBerk_2001_Composite_Quasar_Spectra.pdf` | Vanden Berk et al. (2001), *Composite Quasar Spectra from the SDSS* | arXiv:astro-ph/0105231 | Espectro compuesto óptico–UV de referencia para cuásares SDSS. |
| `0210394v1.pdf` | Hogg et al. (2002), *The K correction* | arXiv:astro-ph/0210394 | Formalismo de K-corrección y referencia de comparación en la ablación `A0`. |
| `Richards_2003_Red_Reddened_Quasars_SDSS.pdf` | Richards et al. (2003), *Red and Reddened Quasars in the SDSS* | arXiv:astro-ph/0305305 | Base de los excesos de color relativos al redshift $\Delta c(z)$ y enrojecimiento SMC. |
| `Richards_2006_Quasar_SEDs_Multiwavelength.pdf` | Richards et al. (2006), *SEDs and Multiwavelength Selection of Type 1 Quasars* | arXiv:astro-ph/0601558 | SEDs medias UV–MIR y diversidad de emisión térmica del toroide. |
| `Glikman_2007_FIRST_2MASS_Red_Quasar_Survey.pdf` | Glikman et al. (2007), *The FIRST-2MASS Red Quasar Survey* | arXiv:0706.3222 | Selección clásica de cuásares enrojecidos por polvo mediante FIRST + 2MASS. |
| `0901.4121v2.pdf` | Hickox et al. (2009), *Host Galaxies, Clustering, Eddington Ratios, and Evolution of Radio, X-Ray, and Infrared-Selected AGNs* | arXiv:0901.4121 (ApJ 696, 891) | Relación entre galaxias anfitrionas, razón de Eddington y evolución en AGNs seleccionados en radio, rayos X e IR. |
| `Farrah_2009_ApJ_700_395.pdf` | Farrah et al. (2009), *An Evolutionary Paradigm for Dusty Active Galaxies at Low Redshift* | ApJ 700, 395–416 | Inferencia bayesiana y teoría de grafos aplicadas a espectros MIR de ULIRGs y galaxias activas polvorientas. |
| `0909.3849v3.pdf` | Assef et al. (2010), *Low-Resolution Spectral Templates for Galaxies and AGN* | arXiv:0909.3849 | Templates empíricos de galaxia anfitriona y AGN en óptico–MIR. |
| `1101.2855v1.pdf` | Deo et al. (2011), *Dusty Tori of Luminous Type 1 Quasars at $z \sim 2$* | arXiv:1101.2855 (ApJ 729, 108) | Espectros MIR de *Spitzer* y SEDs UV–MIR de toroides de polvo en cuásares Tipo 1 luminosos. |
| `1107.1855v2.pdf` | Shang et al. (2011), *The Next Generation Atlas of Quasar Spectral Energy Distributions from Radio to X-rays* | arXiv:1107.1855 (ApJS 196, 2) | Atlas multibanda de SEDs de cuásares (radio a rayos X) actualizando Elvis et al. (1994). |
| `Schlafly_Finkbeiner_2011_Recalibrating_SFD.pdf` | Schlafly & Finkbeiner (2011), *Recalibrating SFD* | arXiv:1012.4804 | Coeficientes de extinción $R_X$ (Tabla 6) usados con `sfdmap(scaling=1.0)`. |
| `Glikman_2012_FIRST_2MASS_Red_Quasars_Transitional.pdf` | Glikman et al. (2012), *FIRST-2MASS Red Quasars: Transitional Objects* | arXiv:1207.2175 | Interpretación evolutiva de los Red QSOs como fase de transición post-fusión. |
| `Stern_2012_ApJ_753_30.pdf` | Stern et al. (2012), *Mid-Infrared Selection of AGN with WISE* | ApJ 753, 30 | Criterio clásico $W1 - W2 \ge 0.8$ (Vega) usado en *baseline* `B5` e interpretación de `C1`. |
| `Yuan_2013_Empirical_Extinction_GALEX_SDSS_2MASS_WISE.pdf` | Yuan, Liu & Xiang (2013), *Empirical Extinction Coefficients* | arXiv:1301.1427 | Coeficientes empíricos de extinción galáctica en WISE (`W1=0.18, W2=0.16`, Tabla 2). |
| `Krawczyk_2013_Mean_SEDs_Bolometric_Corrections.pdf` | Krawczyk et al. (2013), *Mean SEDs and Bolometric Corrections* | arXiv:1304.5573 | SEDs UV–MIR sobre ~120,000 cuásares y unificación UKIDSS/2MASS. |
| `1406.2078v1.pdf` | Koshida et al. (2014), *Reverberation Measurements of the Inner Radius of the Dust Torus in 17 Seyfert Galaxies* | arXiv:1406.2078 (ApJ 788, 159) | Mapeo de reverberación en polvo del radio interno del toroide (bandas $V$ y $K$). |
| `Shen_Ho_2014_Quasar_Main_Sequence_EV1.pdf` | Shen & Ho (2014), *The Diversity of Quasars Unified by Accretion and Orientation* | arXiv:1409.2887 | Secuencia Principal de Cuásares (*Eigenvector 1*: Pop A vs. Pop B, Fe II, H$\beta$, [O III]). |
| `Krawczyk_2015_Mining_for_Dust_Type1_Quasars.pdf` | Krawczyk et al. (2015), *Mining for Dust in Type 1 Quasars* | arXiv:1412.7039 | Distribución de $E(B-V)$ intrínseco en SDSS y relación polvo–BAL. |
| `Selsing_2016_Xshooter_Quasar_Composite.pdf` | Selsing et al. (2016), *An X-shooter Composite of Bright $1 < z < 2$ Quasars* | arXiv:1510.08058 | Espectro compuesto UV–NIR de referencia. |
| `1707.07134v1.pdf` | Padovani et al. (2017), *Active Galactic Nuclei: what's in a name?* | arXiv:1707.07134 | Revisión taxonómica general de AGNs a través del espectro electromagnético. |
| `Assef_2018_WISE_AGN_Catalog.pdf` | Assef et al. (2018), *The WISE AGN Catalog* | arXiv:1706.09901 | Criterios de selección MIR en AllWISE y dilución por galaxia anfitriona. |
| `Klindt_2019_Radio_Properties_Red_Blue_Quasars.pdf` | Klindt et al. (2019), *Radio Properties of Red and Blue Quasars* | arXiv:1905.12108 | Exceso ~3× en detección radio FIRST en Red QSOs (reproducido en `C3` vs `C0`). |
| `Rosario_2020_Radio_Red_Blue_Quasars_LOFAR.pdf` | Rosario et al. (2020), *Radio Properties of Red and Blue Quasars (LOFAR)* | arXiv:2004.01196 | Confirmación de emisión radio compacta en Red QSOs con LOFAR. |
| `Fawcett_2020_Radio_Red_Blue_Quasars_VLA.pdf` | Fawcett et al. (2020), *Enhanced Compact AGN Emission in Red Quasars (VLA)* | arXiv:2004.01197 | Alta resolución VLA confirmando exceso radio compacto nuclear en Red QSOs. |
| `Rosario_2021_Red_Quasars_Evolution.pdf` | Fawcett, Alexander, Rosario & Klindt (2021), *How Are Red and Blue Quasars Different? The Radio Properties* | Galaxies 9, 107 (arXiv:2111.10384) | Revisión de diferencias radio entre Red y Blue QSOs. **Nota:** este PDF corresponde a Fawcett et al. (2021); `Rosario et al. (2021, MNRAS 505, 5283)` citado en `references.bib` no tiene copia PDF local. |
| `Fawcett_2023_DESI_Red_QSOs_Dust_Radio.pdf` | Fawcett et al. (2023), *Dust Extinction and Radio Detection in DESI QSOs* | arXiv:2308.14790 | Relación continua $E(B-V)$–radio en DESI (evidencia de fase *dusty blow-out*). |
| `Miller_2026_ApJ_997_62.pdf` | Miller et al. (2026), *Continuum Reverberation Mapping of 18 Active Galactic Nuclei over 4 Yr* | ApJ 997, 62 | Mapeo de reverberación del continuo en 18 AGNs durante 4 años. |

---

## 3. Teoría de Grafos, Clustering Espectral y Aprendizaje de Manifolds (`docs/papers/03_graph_and_manifold/`)

| Archivo | Referencia | ID / Fuente | Aporte al proyecto |
| :--- | :--- | :--- | :--- |
| `Ng_2001_Spectral_Clustering.pdf` | Ng, Jordan & Weiss (2001), *On Spectral Clustering: Analysis and an Algorithm* | NeurIPS 2001 | Clustering espectral con normalización $L_2$ por filas (ablación `A5`). |
| `ZelnikManor_2004_Self_Tuning_Spectral_Clustering.pdf` | Zelnik-Manor & Perona (2004), *Self-Tuning Spectral Clustering* | NeurIPS 2004 | Escala adaptativa local $\sigma_i \sigma_j$ para densidades no uniformes. |
| `Coifman_Lafon_2005_Diffusion_Maps.pdf` | Nadler, Lafon, Coifman & Kevrekidis (2005), *Diffusion Maps, Spectral Clustering and Eigenfunctions of Fokker-Planck Operators* | arXiv:math/0506090 (NeurIPS 2005) | Coordenadas de difusión $\Psi_t$ para gradientes físicos continuos en el *manifold*. **Nota:** este PDF corresponde a Nadler et al. (2005); `Coifman & Lafon (2006, ACHA 21, 5)` citado en `references.bib` no tiene copia PDF local. |
| `Newman_2006_Modularity_Community_Structure.pdf` | Newman (2006), *Modularity and Community Structure in Networks* | arXiv:physics/0602124 | Definición y análisis espectral de la modularidad $Q$. |
| `von_Luxburg_2007_Tutorial_Spectral_Clustering.pdf` | von Luxburg (2007), *A Tutorial on Spectral Clustering* | arXiv:0711.0189 | Referencia base de Laplacianos normalizados y heurística *eigengap*. |
| `Delvenne_2010_Markov_Stability.pdf` | Delvenne, Yaliraki & Barahona (2010), *Stability of Graph Communities Across Time Scales* | arXiv:0812.1811 | Detección multiescala de comunidades vía difusión. |
| `De_Domenico_2013_Multilayer_Networks.pdf` | De Domenico et al. (2013), *Mathematical Formulation of Multi-Layer Networks* | arXiv:1307.4977 | Formalismo de redes multicapa para extensiones futuras. |
| `Peixoto_2014_Nested_SBM.pdf` | Peixoto (2014), *Hierarchical Block Structures (Nested SBM)* | arXiv:1310.4377 | Referencia de modelos generativos bayesianos de bloques en redes. |
| `McInnes_Healy_2017_Accelerated_HDBSCAN.pdf` | McInnes & Healy (2017), *Accelerated Hierarchical Density Clustering* | arXiv:1705.07321 | *Baseline* `B3` (HDBSCAN*). |
| `McInnes_2018_UMAP.pdf` | McInnes, Healy & Melville (2018), *UMAP* | arXiv:1802.03426 | Visualización 2D del grafo (y ablación `A4` contra UMAP previo al grafo). |
| `Traag_2019_Leiden_Algorithm.pdf` | Traag, Waltman & van Eck (2019), *From Louvain to Leiden* | arXiv:1810.08473 | Escalabilidad de comunidades en la muestra extendida de 96,738 cuásares. |
| `Berry_Sauer_2019_CkNN_Manifold.pdf` | Berry & Sauer (2019), *Consistent Manifold Representation (CkNN)* | arXiv:1606.02353 | Construcción de grafo Continuous $k$-NN (`delta = 1.50`) usada en el pipeline principal. |

#### Redes y grafos en astrofísica (archivos locales en `03_graph_and_manifold/`)

| Archivo | Referencia | ID / Fuente | Aporte al proyecto |
| :--- | :--- | :--- | :--- |
| `sty801.pdf` | de Regt et al. (2018), *Network analysis of the COSMOS galaxy field* | MNRAS 477, 4738–4748 | Análisis de redes complejas aplicado al campo de galaxias COSMOS. |
| `stac2083.pdf` | Jagvaral et al. (2022), *Galaxies and haloes on graph neural networks: Deep generative modelling of scalar and vector quantities for intrinsic alignment* | MNRAS 516, 2406–2419 | Modelado generativo con GNNs sobre galaxias y halos de materia oscura. |
| `2307.14746v1.pdf` | Pavlou et al. (2023), *Graph Theoretical Analysis of local ultraluminous infrared galaxies and quasars* | arXiv:2307.14746 | Grafos de similitud sobre espectros MIR de ULIRGs y cuásares locales. |

#### Revisiones generales de ciencia de redes y GNNs (no astrofísica; en `03_graph_and_manifold/`)

| Archivo | Referencia | ID / Fuente | Aporte al proyecto |
| :--- | :--- | :--- | :--- |
| `1908.08478v2.pdf` | Molontay & Nagy (2020), *Two Decades of Network Science as seen through the co-authorship network of network scientists* | arXiv:1908.08478 | Revisión bibliométrica general de ciencia de redes (contexto metodológico, no astrofísica). |
| `2307.03759v3.pdf` | Jin et al. (2024), *A Survey on Graph Neural Networks for Time Series: Forecasting, Classification, Imputation, and Anomaly Detection* | arXiv:2307.03759 | Revisión general de GNNs para series temporales (contexto metodológico, no astrofísica). |

#### ML astronómico no basado en grafos archivado en `03_graph_and_manifold/`

| Archivo | Referencia | ID / Fuente | Nota de clasificación |
| :--- | :--- | :--- | :--- |
| `1603.00882v3.pdf` | Lochner et al. (2016), *Photometric Supernova Classification with Machine Learning* | arXiv:1603.00882 | ML astronómico no basado en grafos (clasificación fotométrica de supernovas). |
| `1709.05834v1.pdf` | Hocking et al. (2018), *An automatic taxonomy of galaxy morphology using unsupervised machine learning* | arXiv:1709.05834 | ML astronómico no basado en grafos (taxonomía no supervisada de morfología de galaxias). |
| `1908.03610v2.pdf` | Cheng et al. (2020), *Optimising Automatic Morphological Classification of Galaxies with Machine Learning and Deep Learning using Dark Energy Survey Imaging* | arXiv:1908.03610 | ML astronómico no basado en grafos (clasificación morfológica de galaxias en DES). |
| `2211.07890v1.pdf` | Melchior et al. (2022), *Autoencoding Galaxy Spectra I: Architecture (`spender`)* | arXiv:2211.07890 | ML astronómico no basado en grafos (autoencoder `spender` para espectros de galaxias). |

---

## 4. Astro-ML No Supervisado y Arquitecturas Modernas (`docs/papers/04_astro_ml_and_architectures/`)

| Archivo | Referencia | ID / Fuente | Aporte al proyecto |
| :--- | :--- | :--- | :--- |
| `1611.07526v1.pdf` | Baron & Poznanski (2017), *The Weirdest SDSS Galaxies* | arXiv:1611.07526 | Detección no supervisada de anomalías astronómicas. |
| `Clarke_2020_SDSS_WISE_ML_Classification.pdf` | Clarke et al. (2020), *Identifying Galaxies, Quasars, and Stars (SDSS+WISE)* | arXiv:1909.10963 | Clasificación fotométrica SDSS+WISE a gran escala. |
| `Logan_Fotopoulou_2020_Unsupervised_HDBSCAN_QSO.pdf` | Logan & Fotopoulou (2020), *Unsupervised Star, Galaxy, QSO Classification with HDBSCAN* | arXiv:1911.05107 | Referencia del *baseline* `B3` (HDBSCAN en cuásares). |
| `2002.10464v2.pdf` | Portillo et al. (2020), *Dimensionality Reduction of SDSS Spectra with VAEs* | arXiv:2002.10464 | Referencia de aprendizaje latente no supervisado en espectros SDSS. |
| `Leung_Bovy_2024_Astronomical_Foundation_Model_Transformer.pdf` | Leung & Bovy (2024), *Towards an Astronomical Foundation Model (Transformer)* | arXiv:2308.10944 | Referencia de arquitecturas Transformer con enmascaramiento para *forks* futuros. |
| `Parker_2024_AstroCLIP_Foundation_Model.pdf` | Parker et al. (2024), *AstroCLIP: Cross-Modal Foundation Model* | arXiv:2310.03024 | Referencia de modelos contrastivos multimodales. |
| `Fotopoulou_2024_Review_Unsupervised_Learning_Astronomy.pdf` | Fotopoulou (2024), *A Review of Unsupervised Learning in Astronomy* | arXiv:2406.17316 | Protocolo de validación, ablación y *benchmarks* seguido en la Fase 4. |
| `Chen_2025_Bolometric_Luminosities_QSO_SOM.pdf` | Chen et al. (2025), *Bolometric Luminosities of Type 1 Quasars with SOMs* | arXiv:2506.04329 | Referencia del *baseline* `B4` (SOM sobre DR16Q). |
| `Hemmati_2026_AGN_Lightcurve_Manifolds.pdf` | Hemmati et al. (2026), *Reducing the Dimensions of AGN Lightcurve Manifolds* | arXiv:2601.08037 | Aprendizaje de manifolds no supervisado en AGNs multibanda. |
| `Jespersen_2026_GNNs_Astrophysics_Cosmology_Review.pdf` | Jespersen (2026), *Graph Neural Networks for Astrophysics and Cosmology* | arXiv:2610.27051 | Revisión de GNNs en astrofísica para extensiones futuras. |

---

## 5. Referencias primarias en `paper/references.bib` sin copia PDF local

Las siguientes referencias citadas en `paper/references.bib` (calibración fotométrica, polvo, teoría de redes y catálogos de referencia) no disponen de copia PDF en `docs/papers/`:

- **Calibración fotométrica y sistemas de magnitudes:** `Oke1983` (Oke & Gunn 1983, ApJ 266, 713 — sistema AB), `Cohen2003` (Cohen, Wheaton & Megeath 2003, AJ 126, 1090 — calibración absoluta 2MASS Vega$\to$AB), `Jarrett2011` (Jarrett et al. 2011, ApJ 735, 112 — calibración WISE Vega$\to$AB).
- **Relevamientos y catálogos de soporte:** `Gunn1998` (Gunn et al. 1998, AJ 116, 3040 — cámara SDSS), `York2000` (York et al. 2000, AJ 120, 1579 — SDSS), `Skrutskie2006` (Skrutskie et al. 2006, AJ 131, 1163 — 2MASS), `Lawrence2007` (Lawrence et al. 2007, MNRAS 379, 1599 — UKIDSS), `Wright2010` (Wright et al. 2010, AJ 140, 1868 — WISE), `Planck2020` (Planck Collaboration 2020, A&A 641, A6).
- **Polvo, extinción y física de AGN:** `Cardelli1989` (Cardelli, Clayton & Mathis 1989, ApJ 345, 245), `Pei1992` (Pei 1992, ApJ 395, 130 — ley SMC), `Schlegel1998` (Schlegel, Finkbeiner & Davis 1998, ApJ 500, 525 — mapa SFD), `Sulentic2000` (Sulentic et al. 2000, ApJL 536, L5 — Eigenvector 1), `Seibert2005` (Seibert et al. 2005, ApJL 619, L55), `Wyder2007` (Wyder et al. 2007, ApJS 173, 293), `Rosario2021` (Rosario et al. 2021, MNRAS 505, 5283 — e-MERLIN Red/Blue QSOs).
- **Teoría de redes y manifolds:** `Newman2004` (Newman & Girvan 2004, Phys. Rev. E 69, 026113 — modularidad $Q$ y techo $Q_{\max}$), `Coifman2006` (Coifman & Lafon 2006, ACHA 21, 5 — Diffusion Maps).
