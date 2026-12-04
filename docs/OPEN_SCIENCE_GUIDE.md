# Guía de Ciencia Abierta: Cómo funciona, por qué y qué significa cada resultado

> **Propósito de este documento:** Este es un *mini-artículo explicativo* y guía de lectura abierta para el proyecto **Network Analysis of Quasars**. Está pensado para cualquier persona interesada en reproducir, auditar o entender esta investigación —incluso si viene fuera de la astrofísica de núcleos galácticos activos (AGNs), la teoría espectral de grafos o la estadística aplicada—. Aquí explicamos **cada paso del flujo de trabajo**, **por qué se tomó cada decisión metodológica**, **por qué se corrió cada prueba estadística** y **qué significa realmente cada número y resultado** (incluyendo sus limitaciones honestas).

Todos los números citados en esta guía provienen directamente de la ejecución reproducible de los cuatro notebooks autocontenidos ([`01`](../notebooks/01_data_curation_and_delta_colors.ipynb) $\to$ [`04`](../notebooks/04_mc_robustness_and_baselines.ipynb)) y de las tablas en [`results/tables/`](../results/tables/).

---

## 1. El problema científico en lenguaje claro

### ¿Qué es un cuásar y cómo lo observamos?
Un **cuásar** es un agujero negro supermasivo en el centro de una galaxia lejana que está devorando gas a gran velocidad. Ese gas forma un disco caliente que brilla con muchísima energía en ultravioleta y luz visible; más afuera hay un "toroide" (anillo grueso) de polvo que absorbe parte de esa luz y la re-emite en el infrarrojo medio (MIR); y a veces el sistema lanza chorros relativistas (*jets*) o vientos potentes que brillan en ondas de **radio** o absorben luz en su camino (**vientos BAL**).

Para estudiar millones de cuásares en el cielo, los astrónomos disponen de dos tipos de datos:
1. **Fotometría (barata y masiva):** tomar "fotos" del cielo a través de unos pocos filtros de color —en este proyecto, **10 bandas**: óptico ($u, g, r, i, z$), infrarrojo cercano ($J, H, K$) e infrarrojo medio ($W1, W2$). Futuros telescopios como **Rubin LSST** y **Euclid** medirán la fotometría de millones de cuásares.
2. **Espectroscopía, Radio y Rayos X (caros y lentos):** descomponer la luz en miles de longitudes de onda o apuntar radiotelescopios y satélites espaciales. Esto revela la física fina (velocidad del gas, masa del agujero negro, vientos, chorros), pero no existe para la mayoría de los objetos nuevos.

### La pregunta central
**¿Podemos agrupar y mapear la física real de los cuásares usando *únicamente* sus colores fotométricos (las 10 fotos de color), sin mirar nunca sus espectros, ni ondas de radio, ni rayos X?**

### Por qué los métodos ingenuos fracasan (la trampa del *redshift*)
Cuando miras cuásares muy lejanos, la expansión del Universo estira su luz hacia el rojo (**desplazamiento al rojo** o *redshift*, $z$). Un mismo cuásar observado a $z = 0.3$ y a $z = 2.5$ aparece con colores completamente distintos en los mismos filtros fijos de la cámara, porque diferentes rasgos de su espectro van entrando y saliendo de cada filtro.

Si le das los colores crudos directamente a un algoritmo de *machine learning*, el algoritmo no descubre tipos físicos de cuásares: **solo redescubre la distancia ($z$)** (en nuestra versión anterior `v1`, casi la mitad de la variación entre grupos —$\varepsilon^2(z) = 0.448$— era simplemente redshift!).

### La regla de oro de este proyecto: Validación Ciega (*Blind Validation*)
Para no engañarnos a nosotros mismos, imponemos una separación estricta en el código (verificada por `assert` automáticos):
* **Lo único que ve el algoritmo de grafos y clustering:** los 9 excesos de color fotométricos ($\Delta c_b$) y sus barras de error ($\tilde{\sigma}_b$).
* **Lo que está estrictamente prohibido durante el entrenamiento:** el redshift $z$, la emisión en Radio (FIRST), los vientos BAL, los Rayos X (2RXS/XMM), qué telescopio infrarrojo observó el objeto (`UKIDSS` vs `2MASS`) y todas las mediciones espectroscópicas de Wu & Shen (2022).

Si los grupos descubiertos *a ciegas* usando solo 10 filtros de color muestran luego diferencias gigantescas en Radio, Rayos X, vientos BAL y espectros, entonces sabemos que la red descubrió **física astrofísica genuina**, y no un artefacto estadístico.

```text
[NB01: Curación]         [NB02: Grafo & Manifold]       [NB03: Validación Ciega]       [NB04: Estrés & Baselines]
DR16Q (750,414 QSOs)     Solo Δc_b y errores σ̃_b        Radio FIRST, BAL, Rayos X,     Ruido Monte Carlo (M=50),
  │                        │                            Wu & Shen (2022), Polvo SMC      Errores photo-z,
  ▼                        ▼                              │                              6 Baselines + Ablaciones
31,173 QSOs (10 bandas)  Grafo CkNN (k=150) +             ▼                                │
96,738 QSOs (7 bandas)   Diffusion Maps (Ψ1,Ψ2,Ψ3) +    ¿Son reales los 4 regímenes?       ▼
Colores Δc_b(z) limpios  GMM probabilístico (C0..C3)    Emparejamiento 1-a-1 (McNemar)   ¿Aguanta ruido y supera
                         + Leiden en 96.7k                                                alternativas simples?
```

---

## 2. Paso 1 — Curación de datos y colores invariantes al redshift (`NB01`)

Archivo: [`notebooks/01_data_curation_and_delta_colors.ipynb`](../notebooks/01_data_curation_and_delta_colors.ipynb)

### 2.1 ¿Cómo pasamos de 750,414 cuásares a 31,173 y 96,738?
Partimos del catálogo oficial **SDSS DR16Q** (Lyke et al. 2020, 750,414 cuásares) y aplicamos filtros de calidad estrictos:
* Rango de redshift $0.05 < z \le 3.0$ y buena relación señal/ruido espectroscópica (`SN_MEDIAN_ALL >= 10`) para garantizar que el redshift de referencia y la validación espectroscópica sean confiables. *(Nota honesta: este corte sesga la muestra hacia cuásares ópticamente más brillantes que los que verá Rubin LSST; lo discutimos en las limitaciones.)*
* Fotometría óptica SDSS ($u, g, r, i, z$) e infrarroja media WISE ($W1, W2$) limpias y con errores acotados $\implies$ esto define nuestra **Muestra Extendida (Óptico–MIR)** de **$N = 96{,}738$** cuásares.
* Para añadir el infrarrojo cercano ($J, H, K$), no exigimos detección simultánea en 2MASS + GALEX (lo que descarta $>99\%$ del catálogo y destruye la estadística). En su lugar, **priorizamos UKIDSS** (un sondeo más profundo) y usamos **2MASS como respaldo** donde no hay UKIDSS.

### 2.2 Tres trampas sutiles de los datos que detectamos y corregimos
1. **Falsas detecciones en 2MASS (límites superiores):** 2,368 objetos tenían magnitud positiva en 2MASS pero error `NaN` (límites superiores al 95%, no detecciones reales), lo que introducía un sesgo sistemático de `-0.130 mag` hacia el azul en $J-H$ (`-0.231 mag` en $J-K$). **Decisión:** eliminarlos explícitamente en lugar de inventarles un error.
2. **Picos de ruido en flujos forzados de UKIDSS:** UKIDSS entrega *fotometría forzada* (mide el flujo en la posición del cuásar aunque no haya nada). Si solo exiges `flujo > 0`, se cuelan fluctuaciones aleatorias de ruido $<1\sigma$ (con errores de hasta `84 mag`). Si luego recortas el error a `0.5 mag`, le mientes al algoritmo diciéndole que ruido puro es una medición real. **Decisión:** exigir $S/N \ge 3.0$ en $J, H, K$ de UKIDSS (rechazando 56 picos de ruido) y $\sigma \le 0.5\;\mathrm{mag}$ en 2MASS (rechazando 4 objetos). Así obtenemos **$N = 31{,}173$** cuásares genuinamente detectados en las 10 bandas (`19,397` UKIDSS + `11,776` 2MASS).
3. **Diferencia de apertura entre UKIDSS y 2MASS:** Al comparar los **1,162 cuásares observados por ambos telescopios**, UKIDSS es sistemáticamente más débil por $\Delta J = +0.259$, $\Delta H = +0.310$, $\Delta K = +0.282\;\mathrm{mag}$ (diferencia entre apertura forzada y magnitud total, con dispersión de $\sim 0.24\text{--}0.27\;\mathrm{mag}$). **Decisión:** restar esos desfases empíricos a UKIDSS para alinear ambos sondeos dentro de $\sim 0.2\sigma$, guardar la bandera `nir_source` fuera del entrenamiento y controlar por ella en la validación.

### 2.3 Sistema AB y extinción por polvo de nuestra propia galaxia
* **Sistema AB:** Convertimos todas las bandas a la misma escala física de flujo (**magnitudes AB**; Oke & Gunn 1983), usando los desfases de calibración estándar Vega$\to$AB de Cohen et al. (2003) para 2MASS y Jarrett et al. (2011) para WISE.
* **Polvo de la Vía Láctea:** Antes de llegar a nuestros telescopios, la luz atraviesa el polvo de nuestra propia galaxia, que enrojece artificialmente a los cuásares según hacia dónde miremos en el cielo. Lo descontamos usando los mapas de polvo SFD98 (Schlegel et al. 1998) con los coeficientes de Schlafly & Finkbeiner (2011, Tabla 6, para SDSS y UKIRT $J,H,K$) y Yuan et al. (2013, Tabla 2, para WISE $W1, W2$).
  * *Detalle técnico vital:* ambas tablas ya incluyen el factor de recalibración $0.86$ del mapa SFD98, por lo que usamos `sfdmap(..., scaling=1.0)` para **no multiplicar por 0.86 dos veces** (verificado por test automático).

### 2.4 La transformación clave: $\Delta c_b(z)$ (excesos de color relativos al redshift)
Con las 10 bandas formamos **9 colores adyacentes linealmente independientes** ($u-g$, $g-r$, $r-i$, $i-z$, $z-J$, $J-H$, $H-K$, $K-W1$, $W1-W2$). ¿Por qué 9 y no los $\binom{10}{2} = 45$ pares posibles? Porque cualquier otro color (como $g-i$) es una suma exacta de los adyacentes; meter los 45 repetiría la misma información y distorsionaría las distancias.

Ahora viene el truco central. En lugar de corregir el redshift asumiendo que todos los cuásares tienen el mismo espectro promedio (*K-corrección de un solo template*), hacemos algo mucho más simple y robusto (inspirado en Richards et al. 2003):
1. Ordenamos todos los cuásares de menor a mayor redshift $z$.
2. Para cada cuásar $i$, miramos a sus **501 vecinos más cercanos en redshift** (601 en la muestra extendida), calculamos el color típico (la **mediana móvil** $m_b(z_i)$) y la dispersión típica robusta (**MAD escalada** $s_b(z_i) = 1.4826\,\mathrm{MAD}_b(z_i)$, que no se arruina por valores extremos).
3. Calculamos cuántas "unidades de dispersión típica" está ese cuásar por encima (más rojo) o por debajo (más azul) de los cuásares de su misma época cósmica:
   $$\Delta c_{i,b} = \frac{c_{i,b} - m_b(z_i)}{s_b(z_i)}, \qquad \tilde{\sigma}_{i,b} = \frac{\sqrt{\sigma_{i,b_1}^2 + \sigma_{i,b_2}^2}}{s_b(z_i)}.$$

**Analogía cotidiana:** Es exactamente como las tablas de crecimiento pediátrico. Si comparas la altura bruta de niños de 2 a 15 años, cualquier algoritmo los agrupa por edad. Si en cambio calculas cuántas desviaciones estándar está cada niño por encima o por debajo de la mediana de su edad, eliminas la edad y te quedas solo con quién es intrínsecamente alto o bajo.

* **¿Qué significa el resultado `max |ρ_S| = 0.0184`?**  
  La correlación de Spearman ($\rho_S$, que va de `0` = ninguna relación monótona a `1` = relación perfecta) entre color y redshift caía originalmente hasta **`0.642`** en la muestra primaria (`0.833` en la extendida). Tras aplicar $\Delta c_b(z)$, la correlación máxima en todas las bandas se desploma a **`0.0184`** (prácticamente cero). En los extremos de la ventana ($z > 2.90$), la ventana móvil queda de un solo lado y deja un residuo menor (`+0.175 σ` en $u-g$), que documentamos de forma transparente.

### 2.5 Limpieza de centinelas `0.0` en el catálogo espectroscópico (Wu & Shen 2022)
En el catálogo espectroscópico de validación (750,414 filas), cuando una línea de emisión no pudo medirse, el catálogo guarda el número exacto **`0.0`** en lugar de `NaN` (dato faltante). Si no limpias esos ceros, el promedio de anchuras o masas queda contaminado por miles de ceros falsos. Convertimos todos los `0.0` exactos a `NaN`, filtramos valores no físicos (incluidos **1,573** valores explosivos de $R_{\mathrm{Fe\,II}} > 20$ causados por dividir entre casi cero) y verificamos con `assert` que quedan **0 centinelas `0.0`**.

---

## 3. Paso 2 — Grafo consciente de incertidumbre, *Diffusion Maps* y 4 regímenes (`NB02`)

Archivo: [`notebooks/02_adaptive_graph_and_diffusion.ipynb`](../notebooks/02_adaptive_graph_and_diffusion.ipynb)

### 3.1 Distancia ponderada por error fotométrico ($d_{ij}$)
No todos los colores de un cuásar se miden igual de bien: el óptico ($g-r$) puede tener un error de $0.02\;\mathrm{mag}$, mientras el infrarrojo cercano ($J-H$) en un cuásar débil puede tener $0.30\;\mathrm{mag}$. Una distancia euclidiana común trataría ambos por igual, dejando que el ruido infrarrojo domine las similitudes.

Por eso definimos la **disimilitud ponderada por error**:
$$d_{ij} = \sqrt{\frac{1}{B} \sum_{b=1}^{B} \frac{(\Delta c_{i,b} - \Delta c_{j,b})^2}{\tilde{\sigma}_{i,b}^2 + \tilde{\sigma}_{j,b}^2 + \sigma_{\mathrm{sys}}^2}}, \qquad \sigma_{\mathrm{sys}} = 0.05.$$
* **Intuición:** Dividir por la varianza combinada ($\tilde{\sigma}_i^2 + \tilde{\sigma}_j^2$) equivale a preguntar *"¿a cuántas barras de error de distancia están estos dos cuásares?"*. Las bandas precisas mandan; las bandas ruidosas se atenúan automáticamente. El piso $\sigma_{\mathrm{sys}} = 0.05$ (en unidades adimensionales $\sigma$) evita divisiones por cero si un objeto tiene errores minúsculos.
* **Por qué en dos etapas (`k_cand = 150`):** Como el denominador depende de cada par, un cuásar con errores gigantes parecería "cerca" de medio cielo si buscáramos sin restricción. Primero encontramos los 150 candidatos más cercanos en el espacio euclidiano de $\Delta c_b$ y luego re-evaluamos la fórmula exacta $d_{ij}$ sobre ellos (solo `5.91 s` de cómputo en CPU).

### 3.2 ¿Qué son el grafo CkNN y el *Self-Tuning Heat Kernel*?

Antes de ver las fórmulas, entendamos la intuición de cada pieza con una analogía sencilla. En el espacio de colores, los cuásares azules típicos viven apiñados en un **centro urbano muy denso**, mientras que los cuásares rojos polvorientos viven en una **zona rural muy dispersa**.

#### ¿Qué es un grafo CkNN (*Continuous $k$-Nearest Neighbor*)?
Un **grafo** (o red) consiste en conectar cada cuásar (un *nodo*) con los cuásares más parecidos a él mediante enlaces (*aristas*). El problema clásico es decidir **a quién conectar con quién**:
* Si usas un **radio fijo** (p. ej. *"conecta a todos los que estén a menos de 200 metros"*), en el centro urbano denso conectas a medio mundo formando una maraña saturada, mientras que en la zona rural dispersa dejas a casi todos aislados sin vecinos (en teoría espectral esto produce *localización de autovectores*, demostrada en la ablación `A2`).
* Si usas un **$k$-NN rígido** (*"conecta exactamente a los 15 vecinos más cercanos"*), la geometría se deforma en las fronteras donde la densidad cambia bruscamente.

**CkNN** (Berry & Sauer 2019) resuelve esto con una regla elegante: en vez de usar metros fijos, **mide la distancia en unidades del vecindario local de cada objeto**. Para cada cuásar $i$, definimos su escala local $\sigma_i$ como la distancia a su 15.º vecino más cercano ($k_{\mathrm{scale}} = 15$): en el centro denso $\sigma_i$ es pequeño; en la cola rural $\sigma_i$ es grande. Luego conectamos a dos cuásares $i$ y $j$ si su distancia relativa cumple:
$$\frac{d_{ij}}{\sqrt{\sigma_i\,\sigma_j}} < \delta = 1.50.$$
Así, dos vecinos separados por 2 km en el campo y dos vecinos separados por 20 m en la ciudad reciben el **mismo trato geométrico**, evitando tanto desconectar la cola de cuásares rojos como saturar el núcleo azul.

#### ¿Qué es el *Self-Tuning Heat Kernel* (núcleo de calor autoajustable)?
CkNN decide *qué* cuásares quedan conectados (sí o no), pero no **cuán fuerte** es cada enlace: dos cuásares casi gemelos deben unirse con un vínculo mucho más fuerte que dos que apenas pasaron el umbral $\delta = 1.50$.

El **Heat Kernel** (*núcleo de calor*) transforma una distancia en un peso de similitud entre `0` y `1` usando una campana exponencial suave:
$$W_{ij} = \exp\!\left(-\frac{d_{ij}^2}{\sigma_i\,\sigma_j}\right), \qquad W_{ii} = 0.$$
* Si $d_{ij} = 0$ (son prácticamente idénticos), $W_{ij} = 1$: el "calor" o la similitud fluye libremente entre ellos. A medida que se alejan, el peso cae suavemente hacia `0`.
* La parte **"Self-Tuning"** (*autoajustable*, Zelnik-Manor & Perona 2004) significa que **no fijamos un único ancho $\sigma$ global a mano**: al dividir por $\sigma_i \sigma_j$, la campana se estrecha automáticamente en el núcleo denso y se ensancha en las colas dispersas.

#### Decisiones prácticas y hallazgos sobre nuestra red
* **Por qué ampliamos `k_nn` de `50` a `150`:** Durante la auditoría interna descubrimos que guardar solo los 50 vecinos más cercanos antes de aplicar CkNN truncaba la condición $< 1.50$ en el **73.2%** de los cuásares (su vecino #50 todavía cumplía el criterio). Al ampliar a `k_cand = k_nn = 150` (usando la unión de vecindarios dirigidos), la truncación cayó a solo **`0.87%`**, dando un grafo CkNN genuino con **`1,582,025` aristas** donde el **100%** de los 31,173 cuásares forma una única **Componente Conexa Gigante (GCC)**.
* **El hallazgo de IRAS 09104+4109:** Aunque la red conecta a los 31,173 objetos, un único cuásar —`SDSS J091345.49+405628.1` (**IRAS 09104+4109**, $z = 0.442$, un famoso cuásar hiperluminoso oscurecido en una galaxia cD, brillante en radio y rayos X, con exceso MIR extremo $\Delta(W1-W2) = +8.74\sigma$)— queda colgando de un solo hilo como el **nodo periférico #1 con menor grado ponderado de toda la red** (`deg = 1`, `wdeg = 0.193`).

### 3.3 ¿Qué son los *Diffusion Maps* ($\Psi_1, \Psi_2, \Psi_3$)?

Supón que tienes una carretera serpenteante en una montaña (o una hoja de papel doblada en el espacio). Dos puntos pueden parecer muy cercanos en "línea recta por el aire" (distancia euclidiana), pero estar muy lejos si solo puedes caminar **sobre la superficie real de los datos** (a esa superficie curva la llamamos un *manifold* o variedad).

**Diffusion Maps** (*Mapas de Difusión*; Nadler et al. 2005; Coifman & Lafon 2006) descubre la geometría real de ese paisaje sin asumir que es plano. Funciona con una intuición física directa:
1. Imagina soltar un caminante aleatorio (o una gota de tinta/calor) sobre nuestra red de 31,173 cuásares. En cada paso, el caminante salta de un cuásar a un vecino con probabilidad proporcional al peso del enlace $W_{ij}$.
2. Dos cuásares están cerca en **distancia de difusión** no solo si están conectados por una arista, sino si existen **muchos caminos cortos y fuertes** que conectan sus vecindarios —esto hace que el método sea muy resistente al ruido en mediciones individuales.
3. Matemáticamente, esto se calcula extrayendo los autovectores más lentos del Laplaciano normalizado $L_{\mathrm{sym}} = I - D^{-1/2}WD^{-1/2}$. Igual que al calentar un objeto las pequeñas irregularidades térmicas desaparecen al instante mientras que el gradiente de un extremo al otro tarda mucho en igualarse, los primeros modos no triviales —las **coordenadas de difusión** $\Psi_1, \Psi_2, \Psi_3$— revelan las **grandes avenidas continuas del paisaje de cuásares** (como una latitud, longitud y altitud propias de la población):
   * **$\Psi_1$ (Eje de enrojecimiento por polvo):** correlaciona fuertemente con el color óptico $\Delta(g-r)$ ($\rho_S = +0.78$) y $\Delta(u-g)$ ($+0.71$).
   * **$\Psi_2$ (Eje de pendiente óptica–MIR / galaxia anfitriona):** separa sistemas con distinta mezcla entre disco, galaxia y toroide.
   * **$\Psi_3$ (Eje de polvo caliente en el toroide):** correlaciona fuertemente con el infrarrojo medio $\Delta(W1-W2)$ ($\rho_S = +0.74$).

#### ¿Logramos de verdad eliminar el redshift? (Prueba no lineal 9D vs. 3D)
Medir correlaciones 1D no basta, porque un algoritmo no lineal podría aún adivinar $z$ combinando varios colores a la vez. Por eso entrenamos un *Random Forest* y un *k-NN* (validación cruzada de 5 pliegues) para intentar predecir $z$ a partir de distintas representaciones:
* **9 colores crudos:** `RF R² = 0.893` (casi el 90% de la varianza de $z$ es predecible: desastre).
* **9 colores $\Delta c_b$ (entrada real del grafo):** **`RF R² = 0.114`** (`kNN R² = 0.165`) — una reducción real del **87.3%** (queda un ~11–16% residual por covarianzas conjuntas de líneas de emisión cruzando bandas adyacentes).
* **3D Diffusion Maps ($\Psi_1, \Psi_2, \Psi_3$):** **`RF R² = 0.037`** (`kNN R² = 0.019`) — reducción del **95.8%** respecto a 9D crudo y del **91.6%** respecto a una proyección PCA 3D de colores crudos (`0.442`).

### 3.4 ¿Qué es un GMM (*Gaussian Mixture Model*) y por qué elegimos 4 regímenes (`C0`–`C3`)?

Una vez que *Diffusion Maps* nos entrega el mapa continuo del paisaje de cuásares, queremos resumirlo en unos pocos regímenes manejables para poder compararlos con la literatura astrofísica.

#### ¿Qué es un GMM (*Modelo de Mezcla Gaussiana*)?
Un algoritmo clásico como *K-Means* divide el mapa trazando **muros duros** (fronteras rígidas equidistantes, como si todos los grupos fueran círculos perfectos del mismo tamaño): cada objeto es asignado 100% a un grupo sin decirte cuán segura es esa asignación.

Un **GMM** adopta una visión mucho más realista y probabilística: modela la distribución de los datos como una **superposición (mezcla) de $K$ nubes elípticas suaves** (campanas gaussianas multidimensionales, cada una con su propio centro, tamaño, alargamiento y orientación, es decir, *covarianza completa*).
* **Por qué es ideal para cuásares:** Como el paisaje de cuásares es continuo y sin abismos vacíos entre grupos, un GMM no finge fronteras absolutas. Para cada cuásar $i$ calcula su **probabilidad posterior** de pertenecer a cada nube (`comm_prob`): un cuásar en el corazón de los Red QSOs recibe algo como `99.8% C3`, mientras que uno en la zona intermedia recibe `54% C2 / 46% C3`.
* A partir de esas probabilidades calculamos la **entropía de frontera (`comm_entropy`)**: un número cercano a `0` indica un núcleo inequívoco, mientras que una entropía alta avisa honestamente que ese objeto es transicional.

Siguiendo a Ng, Jordan & Weiss (2001), ajustamos el GMM sobre los primeros $K$ autovectores normalizados por fila (lo que proyecta las direcciones principales sobre una esfera unitaria y limpia efectos de escala).

#### ¿Por qué elegimos **$K = 4$** y qué significan las métricas de estabilidad?
* **Eigengap ($\Delta\lambda_K = \lambda_K - \lambda_{K-1}$):** Un salto grande en los autovalores del Laplaciano indica una separación natural de escalas. Tras el corte binario trivial $K=2$ ($\Delta\lambda_2 = 0.0399$, solo "rojos vs. azules"), el mayor salto para $K \ge 3$ aparece nítidamente en **$K = 4$ ($\Delta\lambda_4 = 0.0369$)** y luego cae bruscamente ($\Delta\lambda_5 = 0.0111$).
* **Estabilidad frente a semillas aleatorias (`Seed ARI`):** El *Adjusted Rand Index* (ARI) mide cuánto coinciden dos particiones (`1.0` = idénticas, `0.0` = azar). Como el ARI tiene un tope estricto en `1.0` y 14 de 15 semillas coinciden casi al `100%` (solo 1 semilla cae en un mínimo local en `0.8654`), lo estadísticamente correcto es reportar la **mediana y el rango intercuartílico (IQR)** en vez de un `media ± desviación` simétrico que superaría `1.0`. Usando exactamente el mismo esfuerzo de inicialización (`n_init = 15`) para todos los $K \in [3, 10]$, $K = 4$ logra en los 105 pares posibles entre 15 semillas una **mediana `Seed ARI = 0.9999`**, **`IQR = [0.9998, 1.0000]`**, **`mín = 0.8654`** (media `0.9820`; media 1-vs-0 `0.9903`).
* **Estabilidad frente a hiperparámetros (`Cross-k ARI`):** Si cambiamos la escala local $k_{\mathrm{scale}}$ a 10 o 20, las comunidades apenas cambian: **`Cross-k ARI = 0.9629`**.
* **Modularidad ($Q = 0.5201$ vs. $Q_{\max,\mathrm{vol}} = 0.7050$):** La modularidad mide qué fracción de las aristas cae dentro de las comunidades comparada con una red aleatoria. Para 4 comunidades con estos tamaños, el techo teórico absoluto (incluso si estuvieran 100% desconectadas!) es $Q_{\max,\mathrm{vol}} = 1 - \sum v_c^2 = 0.7050$ (Newman & Girvan 2004). Alcanzamos el **73.8% del techo teórico**. *Ojo crítico:* en redes geométricas de vecinos, $Q \sim 0.5$ **no prueba que existan islas separadas** (cortar una sola nube gaussiana en 4 sectores también da $Q \sim 0.5$); por eso insistimos en que los cuásares forman un **continuo** y que `C0`–`C3` son 4 regímenes reproducibles sobre ese continuo.
* **Invarianza al redshift ($\varepsilon^2(z) = 0.00331$):** Solo el **0.33%** de la varianza de redshift se explica por pertenecer a `C0`–`C3` — una reducción de **$135\times$** frente al modelo `v1` (`0.4479`).
* **Sensibilidad a la densidad ($\alpha = 1$):** Nuestro operador usa el peso estándar de Fokker–Planck ($\alpha = 0$). Si aplicamos la normalización puramente geométrica de Coifman–Lafon ($\alpha = 1$), los ejes continuos $\Psi_{1..3}$ son prácticamente idénticos ($|\rho_S| \ge 0.975$), aunque las fronteras discretas del GMM rotan (`ARI = 0.508`), lo que confirma que el objeto matemático más robusto es el *manifold* continuo $\Psi$.
* **Escalabilidad a 96,738 cuásares (Leiden, $\gamma = 0.20$):** En la muestra extendida de 7 bandas (sin NIR), aplicamos **Leiden** (Traag et al. 2019), un algoritmo rápido de detección de comunidades en grafos enormes que agrupa vecindarios densamente enlazados garantizando matemáticamente que ninguna comunidad quede partida en pedazos desconectados. A resolución $\gamma = 0.20$ recupera también $K = 4$ poblaciones con $Q = 0.6286$, $\varepsilon^2(z) = 0.00050$ (0.05%!) y replica el **94.3%** de nuestros Red QSOs (`C3` $\to$ `L3`).

### Los 4 regímenes recuperados a ciegas (ordenados de azul a rojo)
| Régimen | $N$ (%) | Color óptico $\Delta(g-r)$ | Color MIR $\Delta(W1-W2)$ | Identidad fotométrica intuitiva |
| :--- | :---: | :---: | :---: | :--- |
| **`C0`** | 11,611 (37.3%) | `-0.50 σ` | `+0.45 σ` | **Núcleo Azul / Toroide Caliente:** el cuásar clásico sin enrojecer. |
| **`C1`** | 9,435 (30.3%) | `-0.09 σ` | **`-0.95 σ`** | **Diluido por Galaxia / Pobre en Polvo Caliente:** óptico normal, pero notablemente azul/débil en el infrarrojo medio. |
| **`C2`** | 6,107 (19.6%) | `+0.66 σ` | `+0.36 σ` | **Transición Moderadamente Enrojecida:** polvo moderado con toroide aún caliente. |
| **`C3`** | 4,020 (12.9%) | **`+2.51 σ`** | `-0.32 σ` | **Cuásares Rojos (*Red QSOs*):** cola ópticamente muy enrojecida por polvo. |

---

## 4. Paso 3 — Validación astrofísica ciega: ¿son reales estas poblaciones? (`NB03`)

Archivo: [`notebooks/03_blind_multilambda_validation.ipynb`](../notebooks/03_blind_multilambda_validation.ipynb)

Ahora abrimos la "caja sellada" con los datos que el algoritmo nunca vio (Radio FIRST, vientos BAL, Rayos X 2RXS/XMM, espectroscopía de Wu & Shen 2022 y SEDs de polvo).

### 4.1 Por qué comparamos mediante Emparejamiento 1-a-1 (*Matched Control*) y 3 esquemas
No es justo comparar directamente la tasa de detección en radio de `C3` contra `C0` sin controlar por distancia y brillo, porque un cuásar más brillante o más cercano es más fácil de detectar en radio. Siguiendo a Klindt et al. (2019), para cada cuásar de `C1`, `C2` o `C3`, buscamos **un gemelo único** en `C0` con el mismo redshift ($|\Delta z| < 0.05$) y el mismo brillo, sin repetición.

Pero ¿con qué banda medimos el "brillo" sin hacer trampa? Aquí descubrimos algo crucial y por eso reportamos **tres esquemas complementarios**:
1. **Esquema A — Emparejado en luminosidad óptica $(z, \log L_{\mathrm{bol}})$:** Es la luminosidad del catálogo Wu & Shen (2022), pero **no está corregida por polvo**. En `C3`, el polvo atenúa la luz óptica y hace que un cuásar rojo muy luminoso parezca más débil, emparejándolo con controles `C0` intrínsecamente menos luminosos e **inflando** la razón de radio (`4.99×`).
2. **Esquema C — Emparejado en infrarrojo medio libre de polvo $(z, W2_0, \mathrm{nir\_source})$:** El polvo apenas absorbe en $W2$ ($4.6\,\mu\mathrm{m}$), eliminando el sesgo de polvo en `C3` (el radio baja a un realista **`3.49×`**). **PERO atención:** como `C1` es *intrínsecamente pobre en polvo caliente* (`+0.345 mag` más débil en $W2$), emparejar `C1` con `C0` a igual $W2_0$ empareja a `C1` con controles `C0` que son `-0.271 mag` más débiles en el infrarrojo cercano $K_0$, inflando ligeramente el radio de `C1` (`3.14×`).
3. **Esquema K — Emparejado en infrarrojo cercano libre de polvo $(z, K_0, \mathrm{nir\_source})$:** Al emparejar en $K_0$ (menos afectado tanto por el polvo óptico como por el déficit de polvo caliente del toroide), se limpia el sesgo en `C1`: su exceso radio se estabiliza en un muy sólido **`2.45×`** (y el de `C3` en **`2.84×`**). Mostrar los tres esquemas juntos garantiza transparencia científica total.

### 4.2 Por qué usamos McNemar, Bootstrap Pareado y BH-FDR ($q_{\mathrm{BH}}$)
* **Test pareado exacto de McNemar:** Como cada cuásar objetivo está emparejado 1-a-1 con su propio control, las observaciones vienen en **pares**, no en dos grupos independientes. Un test de Fisher o $\chi^2$ no pareado ignora la correlación dentro de cada par; el test correcto es **McNemar**, que solo cuenta los pares donde uno se detecta y el otro no ($n_{10}$ vs. $n_{01}$).
* **Bootstrap pareado (IC 95%):** Re-muestreamos los *pares* completos 1,000 veces con reemplazo para estimar el rango de incertidumbre del 95% de cada razón (por ejemplo, `3.49× [3.05, 4.07]`).
* **Benjamini–Hochberg FDR ($q_{\mathrm{BH}}$):** Cuando haces decenas de pruebas estadísticas, alguna podría parecer "significativa" por pura suerte. La corrección BH-FDR ajusta todos los $p$-valores a una tasa esperada de falsos descubrimientos ($q_{\mathrm{BH}} < 0.05$). Nuestras señales principales tienen $q_{\mathrm{BH}} < 10^{-50}$ (virtualmente imposibles por azar).

### 4.3 El gran hallazgo físico: dos caminos distintos hacia la emisión de radio
Sin haber visto jamás un radiotelescopio, un satélite de rayos X ni un espectro, la red fotométrica separa limpiamente **dos poblaciones astrofísicas radio-brillantes completamente diferentes**:

| Propiedad ciega (vs. `C0` emparejado) | **`C3` — Red QSOs (Explosión polvorienta)** | **`C1` — Pobres en polvo caliente / Pop B** | Qué significa físicamente |
| :--- | :---: | :---: | :--- |
| **Radio FIRST** (Sch. C / Sch. K / Sch. A) | **`3.49×`** / **`2.84×`** / `4.99×` (`3.66×` en *footprint*) | **`3.14×`** / **`2.45×`** / `2.86×` | **Ambas** emiten mucho más en radio que los cuásares azules típicos (`C0`). |
| **Intensidad radio** ($\mathrm{med}\,\log_{10} R_i$) | Moderada (`1.31`; aún menor tras corregir polvo) | **La más alta (`1.81`** vs. `1.16` en `C0`) | `C1` aloja los verdaderos *jets* clásicos *radio-loud*; `C3` tiene emisión radio compacta/intermedia. |
| **Vientos BAL ($z \ge 1.57$)** / Clásico $\mathrm{BI}_{\mathrm{C\,IV}}$ | **`3.57×`** / **`8.34×`** (`10.06×` Sch. A) | `1.19×` / **`1.02×` (nulo**, $q=0.94$) | `C3` está dominado por vientos masivos de gas expulsado; `C1` **no** tiene exceso de vientos clásicos BAL. |
| **Rayos X blandos** (2RXS all-sky / combinado) | **`0.46×`** / **`0.55×`** (déficit fuerte) | **`1.02×` (sin absorción**, $q=0.60$) | En `C3`, el gas y polvo nuclear absorben los rayos X blandos; en `C1` vemos el núcleo sin obstrucción. *(En XMM-Newton profundo apuntado, `C3` es `0.90×`, confirmando que la señal proviene del sondeo uniforme 2RXS).* |
| **Ajuste de polvo SMC (Pei 1992)** ($1.2 \le z \le 1.6$) | **$E(B-V) = 0.101 \pm 0.007\;\mathrm{mag}$** | Pobre ajuste SMC; **déficit MIR $\Delta m_{W2} = +0.345\;\mathrm{mag}$** | `C3` sigue la curva clásica de extinción por polvo tipo Nube Pequeña de Magallanes (SMC); `C1` simplemente carece de polvo caliente en el toroide. |
| **Espectroscopía H$\beta$ FWHM** (EV1, Pop A $<4000$, Pop B $>4000\;\mathrm{km\,s^{-1}}$) | **`4,373 km/s`** (Pop B; `4,349` en muestra conjunta) | **`4,280 km/s`** (Pop B; `4,320` en conjunta) vs. `C0` **`3,583 km/s`** (Pop A) | Tanto `C1` como `C3` cruzan a la **Población B** de la Secuencia Principal de Cuásares (líneas más anchas, menor tasa de acreción relativa o distinta orientación). |

**Interpretación astrofísica intuitiva:**
* **Secuencia `C0` $\to$ `C2` $\to$ `C3` (*Dusty Blow-Out*):** A medida que aumenta el polvo ($E(B-V) = 0 \to 0.040 \to 0.101\;\mathrm{mag}$), suben en bloque la emisión radio compacta ($1\times \to 1.9\times \to 3.5\times$), los vientos BAL ($1\times \to 2.5\times \to 3.6\times$, y hasta $8.3\times$ en $\mathrm{BI}_{\mathrm{C\,IV}}$) y la absorción de rayos X ($1\times \to 0.63\times \to 0.55\times$). Esto encaja con la hipótesis evolutiva (Klindt et al. 2019; Fawcett et al. 2020, 2023; Rosario et al. 2020) de una fase breve y violenta en la que los vientos del cuásar chocan contra el polvo y el gas denso que lo envuelve, generando emisión radio compacta por choques antes de "soplar" el capullo y convertirse en un cuásar azul (`C0`).
* **Régimen `C1` (AGN *Population B* pobre en polvo caliente y *radio-loud*):** Un fenómeno distinto: sin polvo en la línea de visión, sin absorción en rayos X, sin vientos BAL, con galaxia anfitriona visible a bajo $z$ (`1.53×`), déficit de polvo caliente en el toroide y los chorros radio más potentes ($\log_{10} R_i = 1.81$).

### 4.4 Tres matices espectroscópicos honestos que conviene entender
1. **¿Por qué $R_{\mathrm{Fe\,II}}$ sale nulo ($\varepsilon^2 = 0.0009$)?** Tanto la anchura equivalente de Fe II como la de H$\beta$ caen fuerte de `C0` a `C3` (`-40%` y `-43%` por dilución del continuo de la galaxia anfitriona y polvo), pero como $R_{\mathrm{Fe\,II}} = \mathrm{EW}_{\mathrm{Fe\,II}} / \mathrm{EW}_{\mathrm{H}\beta}$ es el **cociente** de ambas, la caída se cancela arriba y abajo.
2. **La paradoja de la galaxia anfitriona a bajo $z$ ($z \le 0.8$):** La tasa de *detección* de galaxia por PCA es mayor en `C3` (`61.4%`) que en `C1` (`46.8%` en emparejamiento directo), pero entre los objetos donde se detecta ($f_{\mathrm{host},5100} > 0$), la fracción mediana *baja* en `C3` (`0.635` vs `0.743` en `C0`). ¿Por qué? Porque el polvo nuclear atenúa el brillo óptico del cuásar respecto a su galaxia (empujando al $28.6\%$ de `C3` a bajo $z$ fuera de la caja MIR de AGN, con $\mathrm{H}\beta$ muy diluida de `31.6 Å`) y además un continuo enrojecido por polvo confunde a las plantillas PCA de galaxias rojas.
3. **Ejes continuos sin necesidad de clusters:** Las correlaciones parciales de Spearman controlando por $(z, L_{\mathrm{bol}})$ y también por $(z, W2_0)$ demuestran que incluso **sin cortar en 4 grupos**, $\Psi_1$ mide polvo/vientos/radio/rayos X (`BAL +0.38`, `Fe II -0.30`, `Radio +0.15`), $\Psi_2$ mide galaxia/Pop A$\leftrightarrow$B (`C IV FWHM -0.23`, `Hβ FWHM +0.20`), y $\Psi_3$ mide toroide/gas altamente ionizado (`C IV EW -0.25`, `C IV FWHM +0.25`, `[O III] EW +0.15`).

---

## 5. Paso 4 — Pruebas de estrés, ablaciones y competencia contra 6 alternativas (`NB04`)

Archivo: [`notebooks/04_mc_robustness_and_baselines.ipynb`](../notebooks/04_mc_robustness_and_baselines.ipynb)

### 5.1 Propagación Monte Carlo del ruido fotométrico: ¿cuánto tiemblan los grupos?
En la realidad, cada magnitud medida tiene incertidumbre $\sigma_X$. ¿Qué pasa si repetimos el experimento añadiendo ruido gaussiano realista $\mathcal{N}(0, \sigma_X^2)$ a las 10 bandas **50 veces**? *(Nota conservadora: sumar ruido sobre datos ya ruidosos duplica la varianza total respecto al valor verdadero $2\sigma_X^2$, así que es una prueba estricta.)*
* **Proyección Nyström ($M = 50$, excluyendo estrictamente el auto-vecino `j = i` para evitar fugas):** La extensión de *Nyström* funciona como ubicar un punto nuevo (o con ruido) en un mapa ya existente triangulando respecto a sus vecinos más cercanos del mapa original sin tener que reconstruirlo entero cada vez. Resultado: **`MC ARI = 0.7705 ± 0.0030`** (`91.1%` de estabilidad media; `82.4%` de los cuásares mantienen su etiqueta en $\ge 80\%$ de las corridas).
* **Reconstrucción completa desde cero ($M = 10$, recalculando $\Delta c_b(z)$, grafo, autovectores y GMM):** **`MC ARI = 0.7406 ± 0.0065`**.
* **Cero confusión extrema:** En cientos de miles de realizaciones con ruido, el porcentaje de cuásares rojos (`C3`) que saltan por error al núcleo azul (`C0`) es **`0.000%`**.
* **Entropía calibrada:** Los cuásares que el GMM marca como "seguros" en el núcleo ($H < 0.05$) solo cambian de grupo en el **`4.5%`** de las corridas con ruido, mientras que los que el GMM marca como "fronterizos" ($H > 0.50$) cambian en el **`45.9%`** ($\rho_S = +0.663$). Es decir, la incertidumbre matemática del modelo predice honestamente dónde hay ambigüedad física.

### 5.2 Prueba de estrés de *redshift fotométrico* ($z_{\mathrm{phot}}$): ¿sirve sin espectroscopía?
En Rubin LSST o *Euclid* no tendremos redshifts espectroscópicos exactos, sino estimaciones fotométricas ($z_{\mathrm{phot}}$) con dispersión y errores catastróficos. Probamos 3 escenarios recalculando $\Delta c_b(z_{\mathrm{phot}})$ desde cero y **emparejando también con $z_{\mathrm{phot}}$** (sin hacer trampa usando $z_{\mathrm{spec}}$):
1. **Dispersión típica** $\sigma_z = 0.05(1+z)$: FullRebuild `ARI = 0.624`, recuperación de `C3` con **precisión `89.6%`** y ***recall* `86.0%`** (`F1 = 0.878`), saltos `C3`$\to$`C0` `0.00%`, exceso Radio `3.44×` y BAL `3.11×`.
2. **10% de *outliers* catastróficos aleatorios** $z_{\mathrm{phot}} \sim U(0.1, 3.0)$: FullRebuild `ARI = 0.505`, `C3` **precisión `82.0%`**, ***recall* `77.7%`** (`F1 = 0.798`), saltos `C3`$\to$`C0` `0.12%`, Radio `3.30×`, BAL `3.26×`.
3. **Peor caso sesgado por polvo (15% de Red QSOs desplazados $+1.0\text{--}1.5$ en $z$):** FullRebuild `ARI = 0.600`, `C3` **precisión `84.1%`**, ***recall* `80.9%`** (`F1 = 0.825`), saltos `C3`$\to$`C0` `0.85%`, Radio `3.37×`, BAL `2.67×`.

**Lectura honesta:** Aunque la partición global pierde nitidez bajo errores catastróficos de $z_{\mathrm{phot}}$ (y perdemos ~14–27% de completitud/*recall* en `C3`), la pureza de los Red QSOs y su exceso físico en Radio y BAL sobreviven con holgura.

### 5.3 Estudio de ablación (`A0`–`A5`): probando cada pieza por separado
Quitar cada ingrediente de nuestro método uno por uno demuestra qué hace exactamente:
* **Quitar $\Delta c_b(z)$ (`A0`, K-corrección 1-template):** el sesgo por redshift se dispara **$135\times$** ($\varepsilon^2(z) = 0.448$ vs. `0.0033`).
* **Quitar Self-Tuning (`A2`, $\sigma$ global fijo):** el soporte efectivo mínimo de los autovectores colapsa **$1,086\times$** ($6.4\times 10^{-5}$ vs. $0.0697$): los autovectores se quedan atrapados en un puñado de 354 outliers y el exceso Radio en Scheme C cae a `2.28×`.
* **Quitar pesos por error (`A3a` Euclídea):** la estabilidad Monte Carlo se hunde (`MC ARI = 0.527` vs. `0.771`) y Radio cae a `2.27×`.
* **Aplicar UMAP antes del grafo (`A4`):** un error muy común en la literatura; distorsiona la geometría y destruye la reproducibilidad (`MC ARI = 0.300 ± 0.047`).
* **Usar *K-Means* duro sobre Diffusion Maps (`A5`):** pierde probabilidades/entropía y debilita Radio (`2.38×`) y BAL (`2.71×`).

### 5.4 Comparación justa contra 6 *baselines* (y la verdad honesta sobre `B1_errw`)
Comparamos nuestro método (`12.13 s` en CPU) contra 6 alternativas entrenadas sobre los **mismos 9 colores $\Delta c_b$**:
* **Baselines sin ponderación por error (`B1` K-Means, `B2` GMM 9D, `B4` SOM, `B5` cortes 2D clásicos):** Nuestro método los supera a todos en clusters nativos (`3.53×` de pureza geométrica Radio$\times$BAL en Scheme C frente a `2.40×–2.82×` de `B1`, `B2`, `B4`, `B5`) y tiene $4\times$ menos sesgo en $z$ que los cortes 2D (`B5`).
* **`B3` HDBSCAN (clustering por densidad):** Colapsa a **`76.5%` de ruido** (y `100%` para `min_cluster_size >= 25`), encontrando solo un bloque gigante y 15 puntos sueltos. **¿Por qué es un resultado científico importante?** Porque prueba que los cuásares no forman islas separadas por valles vacíos, sino una **distribución unimodal continua** donde los algoritmos de densidad fallan por diseño.
* **`B1_errw` (*K-Means* ponderado por varianza mediana de error — el rival más fuerte):** Añadir este *baseline* reveló una lección científica clave y muy honesta:
  * **Dónde gana `B1_errw`:** Es más rápido (`3.0 s`), más estable frente al ruido (`MC ARI = 0.814`, Full-Refit `0.808` vs. nuestro `0.771 / 0.741`), tiene mayor separación en $[\mathrm{O\,\textsc{iii}}]$ (`0.0215` vs. `0.0124`) y, **cuando forzamos a todos los métodos a elegir exactamente los mismos 4,020 cuásares más rojos (Panel C a cola fija)**, `B1_errw` obtiene una pureza Radio$\times$BAL de **`3.69×`** (`3.55×` Radio, `3.83×` BAL), empatando o superando ligeramente a nuestro eje $\Psi_1$ (`3.57×`: `3.15×` Radio, `4.04×` BAL) y a nuestro `C3` nativo (`3.53×`) dentro de intervalos de confianza solapados!
  * **Qué demuestra esto y por qué sigue valiendo la pena nuestro marco CkNN + Diffusion Maps + GMM:** Demuestra que gran parte de la estabilidad al ruido proviene de la **ponderación por error fotométrico**. Sin embargo, `B1_errw` en modo nativo produce una cola Voronoi $3\times$ demasiado pequeña (`n = 1,204`, pureza nativa `3.23×` vs. nuestro `3.53×` sobre `n = 3,619`), **no ofrece coordenadas físicas continuas ortogonales** ($\Psi_1, \Psi_2, \Psi_3$) para estudiar gradientes sin cortar clusters, **no entrega probabilidades posteriores ni entropía de frontera calibrada** (`4.5%` vs. `45.9%`), y **no detecta anomalías topológicas periféricas** como IRAS 09104+4109.

---

## 6. Glosario rápido de todas las métricas del proyecto

| Símbolo / Métrica | ¿Qué mide en una frase? | Rango típico | Nuestro valor clave | Cómo leerlo |
| :--- | :--- | :---: | :---: | :--- |
| **$\rho_S$** (Spearman) | Fuerza de una relación monótona (creciente o decreciente), resistente a extremos. | `[-1, +1]` | $\max|\rho_S(z, \Delta c)| = 0.0184$ | `0` = sin tendencia; `0.018` = invarianza 1D casi perfecta. |
| **$R^2$** (5-fold CV) | Fracción de varianza de $z$ que un modelo no lineal logra predecir en datos nunca vistos. | `(-∞, 1]` | `0.893` (crudo) $\to$ `0.114` (9D $\Delta c$) $\to$ `0.037` (3D $\Psi$) | Reducción del `87.3%` en 9D y `95.8%` en 3D $\Psi$. |
| **$\varepsilon^2$** (Kruskal–Wallis) | Fracción de varianza de una variable explicada por pertenecer a distintos grupos (no paramétrico). | `[0, 1]` | $\varepsilon^2(z) = 0.00331$ (31k); `0.00050` (96k) | Menos del `0.33%` de varianza de $z$ en los grupos (`135×` menos que `v1`). |
| **$\Delta\lambda_K$** (Eigengap) | Salto entre autovalores consecutivos del Laplaciano del grafo. | `[0, 2]` | $\Delta\lambda_4 = 0.0369$ | Pico dominante para $K \ge 3$, respaldando 4 regímenes. |
| **$\mathrm{Supp}_{\mathrm{eff}}$** | Fracción efectiva de nodos sobre los que se extiende un autovector. | `[1/N, 1]` | `min = 0.0697` (vs. `6.4e-5` en `A2`) | Valores altos = modos globales reales, no atrapados en outliers. |
| **ARI** (*Adjusted Rand Index*) | Similitud entre dos particiones corrigiendo por azar. | `[-1, 1]` | Seed `0.990`; Cross-$k$ `0.963`; MC `0.771 / 0.741` | `>0.95` = prácticamente idéntico; `~0.75` bajo ruido = robusto. |
| **$Q$ / $Q_{\max,\mathrm{vol}}$** | Modularidad ponderada frente al techo teórico de sus volúmenes de grado. | `[-0.5, Q_max]` | `0.520 / 0.705` (`73.8%`) | Alto para $K=4$, pero no implica islas desconectadas. |
| **Cramér's $V$** | Asociación entre dos variables categóricas (comunidad vs. `UKIDSS/2MASS`). | `[0, 1]` | `0.122` | Asociación débil/modesta, controlada explícitamente en Schemes C/K. |
| **Cliff's $|d|$** | Tamaño de efecto no paramétrico entre dos distribuciones. | `[0, 1]` | `C IV FWHM`: `0.41`, `Fe II EW`: `0.44` | `~0.15` pequeño, `~0.33` mediano, `>0.47` grande. |
| **$q_{\mathrm{BH}}$** (McNemar) | $p$-valor pareado exacto ajustado por pruebas múltiples (BH-FDR). | `[0, 1]` | `< 10^{-50}` en Radio/BAL/Host | `< 0.05` significativo; `< 10^{-50}` señal abrumadora. |
| **$E(B-V)$** (SMC) | Cantidad de enrojecimiento por polvo en la línea de visión (magnitudes). | `≥ 0` mag | `C3`: `0.101 ± 0.007` mag | Coincide con el umbral clásico `≥ 0.1` mag de Red QSOs. |
| **$\log_{10} R_i$** | Logaritmo de la razón de flujo radio $1.4\;\mathrm{GHz}$ a óptico $i_0$ (marco observado). | `~0 a 4` | `C1`: `1.81` vs. `C0`: `1.16`, `C3`: `1.31` | Mayor valor = emisión radio más potente respecto al óptico (*radio-loud*). |
| **Entropía $H$** | Incertidumbre de Shannon de las probabilidades del GMM para un objeto. | `[0, ln 4]` | Core `H<0.05`: `4.5%` flips; `H>0.50`: `45.9%` | Calibra con precisión qué objetos son fronterizos ($\rho_S = +0.663$). |

---

## 7. Limitaciones honestas (qué NO demuestra este trabajo)

La ciencia abierta exige decir con la misma claridad lo que funciona y dónde están los límites:
1. **Sesgo de selección espectroscópica (`SN_MEDIAN_ALL >= 10`):** Nuestra muestra de entrenamiento exige espectros SDSS de alta señal/ruido; los cuásares extremadamente débiles o hiper-oscurecidos que descubrirán Rubin LSST y *Euclid* tendrán barras de error mayores.
2. **Requisito de redshift por objeto:** Aunque $\Delta c_b(z)$ elimina la dependencia en $z$ del clustering, necesita una estimación de $z$ para calcular la mediana móvil; bajo $z_{\mathrm{phot}}$ ruidosos la precisión de `C3` se mantiene alta (`82%–90%`), pero el *recall* cae a `73%–86%`. Propagar $\sigma_{z_{\mathrm{phot}}}$ dentro de $\tilde{\sigma}_{i,b}$ es el paso natural siguiente.
3. **Covarianza entre bandas adyacentes y sensibilidad de fronteras:** Dos colores adyacentes como $g-r$ y $r-i$ comparten la banda $r$, introduciendo covarianza de error negativa ($-\sigma_r^2$); además, cambiar de $\alpha=0$ a $\alpha=1$ preserva casi idéntico el *manifold* continuo ($|\rho_S| \ge 0.975$), pero desplaza las fronteras discretas del GMM (`ARI = 0.508`).
4. **Heterogeneidad residual UKIDSS/2MASS y degeneración PCA:** Sondeos infrarrojos uniformes como *Euclid* eliminarán el desfase UKIDSS/2MASS, y la descomposición de imágenes de alta resolución resolverá la degeneración óptica entre polvo y galaxia anfitriona a bajo $z$.
5. **Simplicidad frente a complejidad:** El benchmark `B1_errw` demuestra que si alguien *solo* busca una lista rápida de candidatos a Red QSOs con un corte fijo, un *K-Means* ponderado por error ofrece una pureza competitiva (`3.69×`) en `3 s`; nuestro grafo CkNN + Diffusion Maps + GMM justifica su costo (`12.1 s`) cuando se requieren **coordenadas físicas continuas, calibración nativa sin ajuste manual y probabilidades/entropía calibradas**.

---

## 8. Cómo reproducir todo desde cero (100% Open Science)

Todos los parámetros del proyecto viven en un único archivo maestro ([`config.yaml`](../config.yaml)) con semilla determinista `SEED = 42`. Para reproducir íntegramente los datos, tablas y figuras desde la raíz del repositorio:

```bash
# 1. Crear entorno e instalar dependencias exactas
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt

# 2. Descargar mapas de polvo galáctico SFD98 (y colocar DR16Q_v4.fits + dr16q_prop_May01_2024.fits.gz en data/raw/)
python scripts/download_dustmaps.py

# 3. Ejecutar los 4 notebooks autocontenidos en orden (guardan figuras, tablas y muestran gráficos inline)
MPLCONFIGDIR=/tmp/mpl ./venv/bin/jupyter nbconvert --to notebook --execute --inplace notebooks/01_data_curation_and_delta_colors.ipynb
MPLCONFIGDIR=/tmp/mpl ./venv/bin/jupyter nbconvert --to notebook --execute --inplace notebooks/02_adaptive_graph_and_diffusion.ipynb
MPLCONFIGDIR=/tmp/mpl ./venv/bin/jupyter nbconvert --to notebook --execute --inplace notebooks/03_blind_multilambda_validation.ipynb
MPLCONFIGDIR=/tmp/mpl ./venv/bin/jupyter nbconvert --to notebook --execute --inplace notebooks/04_mc_robustness_and_baselines.ipynb
```

Para detalles técnicos más profundos, véase [`paper/manuscript_draft.md`](../paper/manuscript_draft.md), [`docs/documentation/GRAPH_CONSTRUCTION.md`](documentation/GRAPH_CONSTRUCTION.md) y [`docs/papers/REFERENCES.md`](papers/REFERENCES.md).
