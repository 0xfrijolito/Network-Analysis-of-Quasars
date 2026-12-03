# Corrección Fotométrica, Extinción Galáctica e Invarianza al Redshift $\Delta c_b(z)$ — SOTA v2

Este documento formaliza las transformaciones físicas implementadas en [`notebooks/01_data_curation_and_delta_colors.ipynb`](../../notebooks/01_data_curation_and_delta_colors.ipynb) para homogenizar la fotometría SDSS+UKIDSS+2MASS+WISE al sistema AB, corregir la extinción de la Vía Láctea y construir **excesos de color invariantes al redshift $\Delta c_b(z)$** libres de los residuales introducidos por las K-correcciones de template único.

---

## 1. Unificación al Sistema Fotométrico AB

Siguiendo a *Oke & Gunn (1983, ApJ 266, 713)*, $m_{\mathrm{AB}} = -2.5\log_{10}(f_\nu / 3631\;\mathrm{Jy})$:

1. **SDSS (`u, g, r, i, z`):** Magnitudes PSF nativas en el sistema AB (*Gunn et al. 1998*).
2. **UKIDSS (`J, H, K` — NIR prioritario):** Conversión exacta desde densidad de flujo $f_\nu$ en $\mathrm{W\,m^{-2}\,Hz^{-1}}$ (*Lawrence et al. 2007*; *Lyke et al. 2020*):
   $$f_\nu[\mathrm{Jy}] = 10^{26}\,f_\nu[\mathrm{W\,m^{-2}\,Hz^{-1}}], \qquad m_{\mathrm{AB}} = -2.5\log_{10}\!\left(\frac{f_\nu[\mathrm{Jy}]}{3631}\right), \qquad \sigma_m = \frac{2.5}{\ln 10}\frac{\sigma_{f_\nu}}{f_\nu}$$
   con recorte conservador de errores en $[0.005, 0.5]\;\mathrm{mag}$, seguido de la calibración cruzada de apertura hacia el sistema total AB de 2MASS derivada sobre los $N = 1{,}164$ objetos con detección dual ($\Delta J = +0.2593$, $\Delta H = +0.3107$, $\Delta K = +0.2823\;\mathrm{mag}$).
3. **2MASS (`J, H, K_s` — NIR fallback):** Conversión Vega $\to$ AB (*Skrutskie et al. 2006*; *Blanton et al. 2005*):
   $$J_{\mathrm{AB}} = J_{\mathrm{Vega}} + 0.894, \qquad H_{\mathrm{AB}} = H_{\mathrm{Vega}} + 1.374, \qquad K_{\mathrm{AB}} = K_{\mathrm{Vega}} + 1.840.$$
4. **WISE (`W1, W2`):** Conversión Vega $\to$ AB (*Wright et al. 2010*):
   $$W1_{\mathrm{AB}} = W1_{\mathrm{Vega}} + 2.699, \qquad W2_{\mathrm{AB}} = W2_{\mathrm{Vega}} + 3.339.$$
5. **GALEX (`FUV, NUV` — estrictamente auxiliar, fuera del grafo):** Conversión de flujos en nanomaggies (`nmgy`) y varianzas inversas (`IVAR`) a **luptitudes (*asinh* magnitudes)** según *Lupton, Gunn & Szalay (1999)* con parámetro de suavizado $b = 1.042\,\sigma$, evitando `log(0)` en flujos nulos o negativos:
   $$m_{\mathrm{asinh}} = -\frac{2.5}{\ln 10}\left[\operatorname{arcsinh}\!\left(\frac{f / f_0}{2b}\right) + \ln b\right].$$

---

## 2. Extinción Galáctica ($A_X$) y Convención `scaling=1.0`

Para cada cuásar, el enrojecimiento galáctico $E(B-V)_{\mathrm{SFD}}$ se evalúa sobre los mapas locales SFD98 (*Schlegel, Finkbeiner & Davis 1998*, `data/dustmaps/`) mediante `sfdmap.SFDMap(..., scaling=1.0)`:

$$m_{X,0} = m_{X,\mathrm{AB}} - A_X, \qquad A_X = R_X\,E(B-V)_{\mathrm{SFD}}.$$

> **Regla crítica anti-doble-corrección:** Los coeficientes $R_X = A_X / E(B-V)_{\mathrm{SFD}}$ de la **Tabla 6 de Schlafly & Finkbeiner (2011, ApJ 737, 103; $R_V = 3.1$)** ya incorporan el factor de recalibración $0.86$ de SFD98. Por tanto, es obligatorio usar `scaling=1.0` en `sfdmap` (verificado mediante prueba unitaria *inline* con cociente exacto `0.860000`).

| Misión | Banda | $R_X = A_X / E(B-V)_{\mathrm{SFD}}$ | Referencia exacta verificada | Uso en el grafo |
| :--- | :--- | :---: | :--- | :---: |
| SDSS | `u, g, r, i, z` | `4.239, 3.303, 2.285, 1.698, 1.263` | Schlafly & Finkbeiner (2011), Tabla 6 ($R_V = 3.1$) | Activo |
| UKIDSS / 2MASS | `J, H, K` | `0.709, 0.449, 0.302` | Schlafly & Finkbeiner (2011), Tabla 6 (`UKIRT`)* | Activo (Primaria) |
| WISE | `W1, W2` | `0.18, 0.16` | Yuan, Liu & Xiang (2013), Tabla 2 | Activo |
| GALEX | `FUV, NUV` | `8.24, 8.20` | Wyder et al. (2007) / Cardelli, Clayton & Mathis (1989)** | **No usado** (solo auxiliar) |

*\*Los valores 2MASS de Yuan et al. (2013, Tabla 2: `0.72, 0.46, 0.306`) difieren en $\le 0.01\;\mathrm{mag}/E(B-V)$, despreciable a alta latitud galáctica.*  
*\*\*Nota de atribución auditada (`referee_report.md`): `8.24 / 8.20` corresponden a Cardelli et al. (1989) / Wyder et al. (2007) (cf. Seibert et al. 2005 `8.29 / 8.18`), mientras que los coeficientes empíricos estelares de Yuan et al. (2013, Tabla 2) son `4.89 / 7.24`. Dado que `FUV_lupt_0` y `NUV_lupt_0` son columnas auxiliares no empleadas en ninguna fase de entrenamiento o validación, su impacto numérico es exactamente `0.00%`.*

---

## 3. Excesos de Color Invariantes al Redshift $\Delta c_b(z)$

### 3.1 Por qué abandonamos las K-correcciones de template único (v1 $\to$ v2)
En el pipeline v1 (`notebooks/photometric_cleaning.ipynb`), la magnitud absoluta en reposo $M_X = m_{X,\mathrm{AB}} - A_X - \mu(z) - K_X(z)$ con integración en $f_\lambda$ (*Hogg et al. 2002*) sobre un único template compuesto (*Vanden Berk et al. 2001* + *Selsing et al. 2016*) inducía un sesgo residual dependiente de $z$ por la diversidad de líneas anchas y del mínimo a $1\,\mu\mathrm{m}$, resultando en una varianza explicada por redshift de $\varepsilon^2(z) = 0.4479$ entre comunidades.

### 3.2 Formulación adaptativa en SOTA v2 (Richards et al. 2003; Krawczyk et al. 2015)
Sobre la base linealmente independiente de colores des-enrojecidos adyacentes ($B = 9$ en Primaria; $B = 6$ en Extendida), ordenamos cada muestra por $z$ y estimamos la mediana móvil $m_b(z)$ y escala robusta $s_b(z) = 1.4826\,\mathrm{MAD}_b(z)$ en una ventana adaptativa ($W = 501$ cuásares en Primaria; $W = 601$ en Extendida):

$$\boxed{\Delta c_{i,b} = \frac{c_{i,b} - m_b(z_i)}{s_b(z_i)}, \qquad \tilde{\sigma}_{i,b} = \frac{\sqrt{\sigma_{i,b_1}^2 + \sigma_{i,b_2}^2}}{s_b(z_i)}}$$

Esta transformación absorbe de manera no paramétrica el desplazamiento de líneas de emisión y la evolución media del continuo con $z$, preservando íntegramente las desviaciones intrínsecas (enrojecimiento por polvo SMC, dilución por galaxia anfitriona y déficit de polvo caliente).

### 3.3 Verificación de Invarianza (Quality Gate 1)
- **Muestra Primaria ($N = 31{,}232$, 9 colores):** La correlación máxima con $z$ cae de $|\rho_S| = 0.6423$ (`k-W1` crudo) a **$\max_b |\rho_S(Z, \Delta c_b)| = 0.01838$** (`dc_u_g`; rango $[-0.0184, +0.0163]$).
- **Muestra Extendida ($N = 96{,}738$, 6 colores):** Cae de $|\rho_S| = 0.8331$ (`z-W1` crudo) a **$\max_b |\rho_S(Z, \Delta c_b)| = 0.01783$** (`dc_z_W1`; rango $[-0.0101, +0.0178]$).
- Los valores atípicos extremos ($|\Delta c_b| > 15$) se etiquetan explícitamente (`is_extreme_outlier`: 39 en Primaria, 103 en Extendida) sin borrado silencioso. La figura [`results/figures/sota_01_delta_color_invariance.pdf`](../../results/figures/sota_01_delta_color_invariance.pdf) documenta la eliminación completa de tendencias con $z$.

---

## 4. Cosmología de Referencia (Solo Diagnóstico Ciego)

Para la magnitud absoluta de referencia `M_i_ref` (nunca usada en el grafo) se adopta la cosmología plana **`astropy.cosmology.Planck18`** (*Planck Collaboration 2020*, $H_0 = 67.66\;\mathrm{km\,s^{-1}\,Mpc^{-1}}$, $\Omega_{m,0} = 0.3097$).

---

## Referencias

- Blanton, M. R. et al. (2005), *AJ*, 129, 2562.
- Cardelli, J. A., Clayton, G. C., & Mathis, J. S. (1989), *ApJ*, 345, 245.
- Gunn, J. E. et al. (1998), *AJ*, 116, 3040.
- Hogg, D. W. et al. (2002), [arXiv:astro-ph/0210394](https://arxiv.org/abs/astro-ph/0210394).
- Krawczyk, C. M. et al. (2015), *AJ*, 149, 203.
- Lawrence, A. et al. (2007), *MNRAS*, 379, 1599.
- Lupton, R. H., Gunn, J. E., & Szalay, A. S. (1999), *AJ*, 118, 1406.
- Lyke, B. W. et al. (2020), *ApJS*, 250, 8.
- Oke, J. B., & Gunn, J. E. (1983), *ApJ*, 266, 713.
- Planck Collaboration (2020), *A&A*, 641, A6.
- Richards, G. T. et al. (2003), *AJ*, 126, 1131.
- Schlafly, E. F., & Finkbeiner, D. P. (2011), *ApJ*, 737, 103.
- Schlegel, D. J., Finkbeiner, D. P., & Davis, M. (1998), *ApJ*, 500, 525.
- Seibert, M. et al. (2005), *ApJ*, 619, L55.
- Selsing, J. et al. (2016), *A&A*, 585, A87.
- Skrutskie, M. F. et al. (2006), *AJ*, 131, 1163.
- Vanden Berk, D. E. et al. (2001), *AJ*, 122, 549.
- Wright, E. L. et al. (2010), *AJ*, 140, 1868.
- Wyder, T. K. et al. (2007), *ApJS*, 173, 293.
- Yuan, H. B., Liu, X. W., & Xiang, M. S. (2013), *MNRAS*, 430, 2188.
