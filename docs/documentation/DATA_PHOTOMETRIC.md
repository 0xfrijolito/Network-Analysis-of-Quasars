# Descripción de los Datos Fotométricos y Espectroscópicos — Pipeline SOTA v2 (SDSS DR16Q)

Este documento describe el origen, los criterios de selección, la unificación multi-survey **UKIDSS + 2MASS** y el esquema exacto de los artefactos curados generados por el notebook autocontenido [`notebooks/01_data_curation_and_delta_colors.ipynb`](../../notebooks/01_data_curation_and_delta_colors.ipynb) a partir del catálogo oficial **SDSS DR16Q** (*Lyke et al. 2020*, `data/raw/DR16Q_v4.fits`, $750{,}414$ cuásares) y el catálogo de propiedades espectroscópicas de **Wu & Shen (2022)** (`data/raw/dr16q_prop_May01_2024.fits.gz`, $750{,}414$ filas).

---

## 1. Definición de Muestras SOTA v2

A diferencia del pipeline histórico v1 (que exigía detección simultánea en 2MASS + GALEX, reteniendo solo $N = 5{,}869$ objetos brillantes y azules), el pipeline **SOTA v2** elimina el sesgo de supervivencia UV/2MASS definiendo dos muestras complementarias con errores fotométricos exactos:

### 1.1 Cortes base de calidad (Muestra Extendida Óptico–MIR: $N = 96{,}738$)
Sobre los $750{,}414$ cuásares de `DR16Q_v4.fits` se exigen simultáneamente:
- Redshift espectroscópico: $0.05 < Z \le 3.0$.
- Relación señal-a-ruido espectroscópica mediana: `SN_MEDIAN_ALL >= 10`.
- Fotometría óptica SDSS PSF (`u, g, r, i, z`): $0 < m_X < 30$ y $0 < \sigma_X < 1.0$.
- Fotometría MIR WISE (`W1, W2`): $W1, W2 > 0$ y $0 < \sigma_{W1}, \sigma_{W2} < 0.5$.

Esto genera **`data/processed/dr16q_sota_optmir_96k.parquet`** (**$96{,}738$ filas $\times$ $63$ columnas**, 6 colores adyacentes: `u-g, g-r, r-i, i-z, z-W1, W1-W2`).

### 1.2 Muestra Primaria Óptico–NIR–MIR completa ($N = 31{,}232$)
Subconjunto de la muestra base con cobertura NIR completa en $J, H, K$ unificando dos *surveys* infrarrojos:
1. **UKIDSS prioritario ($N = 19{,}453$, $62.3\%$):** Flujos forzados `JFLUX, HFLUX, KFLUX` ($\mathrm{W\,m^{-2}\,Hz^{-1}}$; *Lawrence et al. 2007*) estrictamente positivos con errores finitos positivos.
2. **2MASS fallback ($N = 11{,}779$, $37.7\%$):** Donde falta cobertura UKIDSS, se usan `JMAG, HMAG, KMAG` (*Skrutskie et al. 2006*) exigiendo incertidumbres finitas positivas `J/H/KMAG_ERR > 0`.
   - **Rechazo riguroso de $2{,}366$ límites superiores 2MASS:** Entre los candidatos 2MASS con `J/H/KMAG > 0`, exactamente $2{,}366$ fuentes presentan `NaN` en `J/H/KMAG_ERR` y `J/H/KSNR` (límites superiores al 95%, `PH_QUAL='U'`, sistemáticamente azulados $\sim 0.13\;\mathrm{mag}$). Se rechazan para garantizar $100\%$ detecciones reales con errores exactos (sin fabricar errores).
3. **Calibración cruzada de apertura UKIDSS $\to$ 2MASS ($N = 1{,}164$ solapamiento dual):** Sobre los $1{,}164$ cuásares detectados simultáneamente con errores válidos en ambos *surveys*, los flujos forzados de UKIDSS presentan un desplazamiento casi acromático respecto a las magnitudes totales AB de 2MASS:
   $$\Delta J = +0.2593\;\mathrm{mag}, \qquad \Delta H = +0.3107\;\mathrm{mag}, \qquad \Delta K = +0.2823\;\mathrm{mag}.$$
   Restar estos puntos cero empíricos alinea las medianas de $\Delta c_b$ entre UKIDSS y 2MASS dentro de $\sim 0.1\text{--}0.2\sigma$, evitando comunidades espurias separadas por *survey*. La procedencia se registra en la bandera ciega `nir_source` $\in \{\texttt{UKIDSS}, \texttt{2MASS}\}$.

Esto genera **`data/processed/dr16q_sota_nir_33k.parquet`** (**$31{,}232$ filas $\times$ $81$ columnas**, 9 colores adyacentes: `u-g, g-r, r-i, i-z, z-J, J-H, H-K, K-W1, W1-W2`).

---

## 2. Resumen de Bandas Fotométricas

| Misión | Bandas ($\lambda_{\mathrm{eff}}$) | Columnas FITS (`DR16Q_v4`) | Sistema original | Rol en SOTA v2 | Referencia |
| :--- | :--- | :--- | :---: | :--- | :--- |
| **SDSS** | $u$ ($3551\,\mathrm{\AA}$), $g$ ($4686\,\mathrm{\AA}$), $r$ ($6165\,\mathrm{\AA}$), $i$ ($7481\,\mathrm{\AA}$), $z$ ($8931\,\mathrm{\AA}$) | `PSFMAG`, `PSFMAGERR` | AB | Activo (Primaria y Extendida) | Gunn et al. (1998); York et al. (2000) |
| **UKIDSS** | $J$ ($1.248\,\mu\mathrm{m}$), $H$ ($1.631\,\mu\mathrm{m}$), $K$ ($2.201\,\mu\mathrm{m}$) | `JFLUX`, `HFLUX`, `KFLUX` (+ `ERR`) | $\mathrm{W\,m^{-2}\,Hz^{-1}}$ | Activo prioritario (Primaria) | Lawrence et al. (2007) |
| **2MASS** | $J$ ($1.235\,\mu\mathrm{m}$), $H$ ($1.662\,\mu\mathrm{m}$), $K_s$ ($2.159\,\mu\mathrm{m}$) | `JMAG`, `HMAG`, `KMAG` (+ `ERR`) | Vega | Activo fallback (Primaria) | Skrutskie et al. (2006) |
| **WISE** | $W1$ ($3.35\,\mu\mathrm{m}$), $W2$ ($4.60\,\mu\mathrm{m}$) | `W1_MAG`, `W2_MAG` (+ `ERR`) | Vega | Activo (Primaria y Extendida) | Wright et al. (2010) |
| **GALEX** | $\mathrm{FUV}$ ($1528\,\mathrm{\AA}$), $\mathrm{NUV}$ ($2271\,\mathrm{\AA}$) | `FUV`, `NUV`, `FUV_IVAR`, `NUV_IVAR` | nMgy (AB) | **Solo auxiliar** (*asinh* luptitudes, nunca en grafo) | Martin et al. (2005); Lupton et al. (1999) |

---

## 3. Separación Estricta de Columnas (Contrato de Ceguera)

Las tablas parquet distinguen explícitamente cuatro grupos disjuntos de columnas:

1. **Variables de entrada al grafo (únicas permitidas en Fase 2 y Fase 4):**
   - Excesos de color invariantes al redshift: `dc_u_g, dc_g_r, dc_r_i, dc_i_z, dc_z_j, dc_j_h, dc_h_k, dc_k_W1, dc_W1_W2` (9 en Primaria; 6 en Extendida con `dc_z_W1`).
   - Incertidumbres fotométricas normalizadas: `err_dc_*` correspondientes (`0` NaN, `0` Inf verificados).
2. **Columnas de propagación Monte Carlo (Fase 4):** Magnitudes AB des-enrojecidas (`u_0 .. W2_0`) y errores observacionales (`err_u .. err_W2`).
3. **Columnas auxiliares fotométricas (diagnóstico / baseline `B5`):** `aux_delta_g_i` (Richards et al. 2003), `aux_W1_W2_vega_0` (Stern et al. 2012), `FUV_lupt_0`, `NUV_lupt_0`, `is_extreme_outlier` ($|\Delta c_b| > 15$: 39 en Primaria, 103 en Extendida).
4. **Columnas de validación ciega (PROHIBIDAS durante el entrenamiento del grafo):**
   `SDSS_NAME`, `RA`, `DEC`, `Z`, `SN`, `PLATE`, `MJD`, `FIBER`, `FIRST_FLUX` (mJy, con sesgo CLEAN $0.25\;\mathrm{mJy}$), `BAL_PROB`, `BI_CIV`, `XMM_SOFT_FLUX`, `2RXS_SRC_FLUX`, `nir_source`, `M_i_ref` (`Planck18`).

---

## 4. Limpieza del Catálogo Espectroscópico (`dr16q_spec_clean.parquet`)

El archivo `data/raw/dr16q_prop_May01_2024.fits.gz` (*Wu & Shen 2022*, $750{,}414$ filas) almacena valores no medidos mediante centinelas exactos `0.0` (y errores `-1`). El notebook `01` convierte todos los `0.0` exactos a `NaN` en 18 columnas espectroscópicas + `FHOST_5100`, aplica filtros físicos de rango, calcula `R_FEII = FEII_OPT_EW / HBETA_BR_EW` y exporta **`data/processed/dr16q_spec_clean.parquet`** ($750{,}414 \times 24$, clave única `SDSS_NAME`, **`0` centinelas `0.0` verificados** en las 20 columnas numéricas). Dentro de la Muestra Primaria ($31{,}232$), los conteos válidos son: `LOGLBOL` ($31{,}231$), `LOGMBH` ($31{,}158$), `MGII_BR_FWHM` ($26{,}778$), `CIV_FWHM` ($14{,}826$), `HBETA_BR_FWHM` ($12{,}427$), `R_FEII` ($11{,}992$) y `OIII5007_EW` ($11{,}383$).

---

## Referencias clave

- Gunn, J. E. et al. (1998), *AJ*, 116, 3040.
- Lawrence, A. et al. (2007), *MNRAS*, 379, 1599.
- Lupton, R. H., Gunn, J. E., & Szalay, A. S. (1999), *AJ*, 118, 1406.
- Lyke, B. W. et al. (2020), *ApJS*, 250, 8.
- Martin, D. C. et al. (2005), *ApJ*, 619, L1.
- Richards, G. T. et al. (2003), *AJ*, 126, 1131.
- Skrutskie, M. F. et al. (2006), *AJ*, 131, 1163.
- Stern, D. et al. (2012), *ApJ*, 753, 30.
- Wright, E. L. et al. (2010), *AJ*, 140, 1868.
- Wu, Q., & Shen, Y. (2022), *ApJS*, 263, 42.
- York, D. G. et al. (2000), *AJ*, 120, 1579.
