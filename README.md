# Vaca Muerta, pozo a pozo

Cuánto se puede saber de un pozo de petróleo o gas de Vaca Muerta (Neuquén, Argentina) usando solo datos públicos: antes de que produzca y mirando sus primeros meses.

- **[Tablero interactivo](https://inteljoa.github.io/vaca-muerta-produccion/tablero/):** mapa con 2.013 pozos, semáforo, pronóstico de cada uno y calculadora de cuánto tarda en pagarse.
- **[Informe](https://inteljoa.github.io/vaca-muerta-produccion/):** los datos, los métodos, los resultados y los límites, explicados.
- **[Notebook](notebooks/vaca_muerta_pipeline.ipynb):** las 16 celdas del trabajo, de los CSV oficiales al tablero.

El código de las dos páginas está en `docs/`. Para verlas en una copia local hace falta un servidor web, por ejemplo `python -m http.server --directory docs`.

| | Pregunta | Resultado |
|---|---|---|
| **Lectura temprana** | Con 3 meses de producción, ¿cuánto va a dar en los 3 siguientes? | Error típico de **12,7 %** y orden de 0,90. **Aprobó** el examen a ciegas, con 31 pozos |
| **Antes de producir** | ¿Cuánto va a producir en sus primeros 12 meses? | Error de 26,6 %, mejor que dos métodos simples, pero **no sirve para elegir dónde perforar**: no aprobó el examen de 2026 |
| **Con más historia** | ¿Cuánto va a acumular a 12, 24 y 36 meses? | El promedio de una red neuronal, Arps, curva tipo y LightGBM fue lo más preciso |

Es la continuación de un trabajo previo de clasificación de litología con perfiles de pozo (concurso FORCE 2020). Varias decisiones de validación vienen de ahí.

**Autor:** Joaquín Federico Emanuel Sánchez · Fowren Analytics (proyecto personal) · Jujuy, Argentina
[inteligenciajoa@gmail.com](mailto:inteligenciajoa@gmail.com) · [LinkedIn](https://www.linkedin.com/in/joaquin-f-e-sanchez-97a121290) · +54 9 2966 44-6149

> **Nota del autor.** Este es un trabajo prototipo. La idea surgió al ver una entrevista al CEO de YPF, en la que contaba que la empresa necesita muchos analistas de datos especializados en machine learning y deep learning, porque genera muchísimos datos para analizar. Lo hice para presentárselo a YPF y mostrar qué pueden aportar el machine learning y las redes neuronales al análisis de esos datos. Usa solo datos públicos de la Secretaría de Energía y no tiene ningún dato interno de una empresa. Fowren Analytics es el nombre de mi proyecto personal, no una empresa constituida.

---

## Segunda etapa: exámenes a ciegas (diciembre de 2026)

Cada examen se tomó una sola vez, con pozos que no se habían usado para nada y condiciones escritas antes de correrlo.

| Qué veía el modelo | Pozos | Error típico | Método simple | Orden (Spearman) | Dentro del rango del 80 % | |
|---|---|---|---|---|---|---|
| Nada, antes de producir | 167 | 27,1 % | 25,5 % | 0,19 | 66 % | No aprobado |
| 1 mes | 101 | 22,8 % | 33,8 % | 0,57 | 66 % | No aprobado |
| 2 meses | 57 | 21,1 % | 31,3 % | 0,75 | 67 % | No aprobado |
| **3 meses** | 31 | **12,7 %** | 18,0 % | **0,90** | 84 % | **Aprobado** |

El método simple es el promedio del área en la primera fila, y suponer que el pozo sigue al ritmo que trae en las demás.

- **La muestra aprobada es chica.** En las pruebas con 1.404 pozos anteriores, con 3 meses, el error fue de 17 % y el orden de 0,75. Con 31 pozos no se puede asegurar que el modelo le gane al método simple.
- **Por qué cayó el modelo previo a producir.** Las pruebas contaban con la capa de navegación, que tienen entre el 76 % y el 89 % de los pozos de 2021 a 2023 y ninguno de 2026. No explica toda la caída.
- **Qué no funcionó.** Los mapas geológicos predicen bien el fluido (R² 0,91) y la profundidad (0,71) en yacimientos nuevos, pero no mejoraron la predicción de producción según la regla fijada. En gas, el modelo nuevo fue peor.

### Pronósticos con huella digital

| Archivo en `resultados/etapa_2/` | Qué pronostica | SHA-256 |
|---|---|---|
| `pronosticos_tempranos_2026-12-26.csv` | 80 pozos, petróleo de diciembre de 2026 a febrero de 2027 | `a1c0ea060c243a3c4ae05099a9a05f11998ef77e89881bfcb6c77160a183d0a8` |
| `pronosticos_2026-12-26.csv` | 300 pozos, petróleo de los primeros 12 meses, con el modelo que no aprobó | `80d4069eb0555f122db0e4f9aca70511bfe8ff92c997ea48d692b2332d37c439` |

En el primero, la columna `semaforo` tiene un error de comparación que se corrige en la Celda 16. Los m³ son los válidos.

---

## Primera etapa: resultados (noviembre de 2026)

### Tarea A: antes de producir

**Test final:** pozos que arrancaron entre 2024-11 y 2025-10. Se evaluó **una sola vez**, con el modelo congelado.

| Fluido | Pozos | Modelo (ensamble) | Mediana del área (línea base de la tesis) | Productividad por metro del área | Cobertura P10–P90 |
|---|---|---|---|---|---|
| Petróleo | 370 | **26,6 %** | 34,3 % | 29,6 % | 81,4 % (conformal) |
| Gas | 68 | 28,7 % | 27,6 % | 36,1 % | 75,0 % (conformal) |

La métrica es el error porcentual mediano de Q12. En gas, el modelo empata con la línea base. En petróleo, el R² en este test fue cercano a cero (−0,01 en escala logarítmica): el modelo acierta el nivel típico, pero no distingue los pozos buenos de los malos.

### Por qué el R² depende tanto del protocolo

La tesis de referencia reporta R² 0,754 sobre un holdout que intercala 1 de cada 5 pozos en orden cronológico. Con ese protocolo, el mismo LightGBM da 0,759. Al medirlo como se usaría en la práctica:

| Protocolo | R² | Error mediano |
|---|---|---|
| Split de la tesis (intercalado) | 0,759 | 23 % |
| Último 20 % de los pozos | 0,33 | 23 % |
| Último 20 % con brecha de 12 meses | 0,16 | 26 % |

El R² se desploma, pero el error mediano casi no cambia. La varianza del set de evaluación cambia con el protocolo, y el R² la refleja tanto como al modelo.

### Tarea B: valor de la información

Error del acumulado total con el mejor método, según cuántos meses produjo ya el pozo. **Incluye lo que el pozo ya había producido.** Sobre lo que faltaba producir es mayor: en petróleo, cerca de 15 % para Q12 con 6 meses vistos y cerca de 16 % para Q36 con 12.

| | 0 meses (Tarea A) | 3 meses | 6 meses | 12 meses |
|---|---|---|---|---|
| Petróleo, Q12 | 26,6 % | 18,0 % | 5,4 % | — |
| Petróleo, Q36 | — | 22,8 % | 13,6 % | 7,2 % |
| Gas, Q12 | 28,7 % | 19,0 % | 9,7 % | — |
| Gas, Q36 | — | 29,6 % | 16,0 % | 13,0 % |

### Tarea B: ranking de métodos

Error mediano promedio sobre el volumen **futuro**, en los 16 casos de fluido × k × h:

| Método | Error |
|---|---|
| Ensamble: red v2 + Arps + curva tipo + LightGBM | **23,7 %** |
| Ensamble: red v2 + LightGBM | 23,8 % |
| Ensamble: Arps + curva tipo + LightGBM | 24,4 % |
| Red v2 (Transformer normalizado por pozo) | 25,9 % |
| LightGBM sobre los primeros k meses | 26,6 % |
| Curva tipo del área | 29,3 % |
| Arps (declinación hiperbólica) | 31,7 % |
| Red v1 (log de volúmenes absolutos) | 36,8 % |

### Hallazgos sobre la formación

- **Evolución tecnológica.** Entre 2014 y 2026, la rama horizontal pasó de 1.113 m a 3.009 m y las etapas de fractura, de 14 a 51.
- **Productividad por metro.** El petróleo de los primeros 12 meses por cada 1.000 m de rama tocó su máximo en 2020 (16,6) y cayó a 12,9 en 2025, un 22 % menos, mientras las ramas siguieron creciendo.
- **Capa de navegación.** La rama colocada en U1 (la base de Vaca Muerta, el intervalo más rico en materia orgánica) da alrededor de un 10 % más de petróleo que en U2, según SHAP.
- **Efecto padre-hijo.** Tiene el signo esperado una vez que se condiciona por la distancia al pozo anterior, pero es chico: alrededor de un 2 %.

---

## Datos

Fuente: [datos.gob.ar](https://datos.gob.ar), Secretaría de Energía de la Nación. Los archivos se alojan en `datos.energia.gob.ar`.

| Dataset (slug CKAN) | Archivos usados |
|---|---|
| [`energia-produccion-petroleo-gas-por-pozo-capitulo-iv`](https://datos.gob.ar/dataset/energia-produccion-petroleo-gas-por-pozo-capitulo-iv) | Producción mensual: 21 archivos anuales 2006–2026 ("DDJJ abiertas y cerradas") y el de no convencionales. Capítulo IV, padrón de pozos con fecha de primera producción, listado de pozos de las operadoras. |
| [`energia-datos-fractura-pozos-hidrocarburos-adjunto-iv`](https://datos.gob.ar/dataset/energia-datos-fractura-pozos-hidrocarburos-adjunto-iv) | Fractura de pozos (Adjunto IV) |
| [`energia-trayectorias-pozo-vaca-muerta`](https://datos.gob.ar/dataset/energia-trayectorias-pozo-vaca-muerta) | Trayectorias de los pozos de Vaca Muerta |

**Mapas:** ficha de pozos de Vaca Muerta, ventanas de fluido y concesiones del [servidor de mapas de la Provincia del Neuquén](https://hidrocarburos.energianeuquen.gob.ar/portalgis/web/).

**Códigos de navegación y de tipo de pozo:** instructivo de la Resolución SE 319/93.

**Escala de la primera etapa** (datos hasta septiembre de 2026; la segunda llega a noviembre, con 3.398 pozos):
- 85.883 pozos del país y 17,7 millones de filas mensuales.
- Universo de Vaca Muerta: 3.300 pozos no convencionales con arranque desde 2006, de los cuales 2.703 son horizontales.

**Unidades:**
- `prod_pet` en m³ y `prod_gas` en miles de m³.
- BOE: 6,2898 bbl por m³ de petróleo y 5,886 boe por cada mil m³ de gas.

Los datos no se incluyen en el repositorio. El notebook los descarga.

> **Fuera de Argentina**, `datos.energia.gob.ar` no responde desde Colab. La Celda 1 prueba la conexión directa, después las copias de la Wayback Machine, y al final lista lo que falta. Esos archivos se bajan a mano desde un navegador y se suben a `data_raw/`.

---

## Método

### Validación

La regla es nunca validar por fila.
- **Temporal:** 6 bloques, con una brecha de 12 meses entre entrenamiento y validación.
- **Espacial:** GroupKFold por yacimiento.
- **Test final:** los últimos 12 meses de arranques, que se miran una sola vez.
- **Tarea B, "as-of":** en cada fecha de corte T, cada método ve solo lo que se conocía en T.

### Tarea A

- LightGBM con objetivo **por metro de rama**, que corrige la deriva tecnológica.
- Restricciones de monotonía.
- Intervalos P10–P90 calibrados con **conformal (CQR)**.
- Chequeo físico con SHAP (`pred_contrib`).
- Ablaciones por grupo de variables.

### Tarea B

- **Arps:** declinación hiperbólica ajustada con `scipy.optimize.least_squares`.
- **Curva tipo por área.**
- **LightGBM** sobre log(cum_h / cum_k).
- **Transformer v1:** preentrenamiento enmascarado sobre unas 145 mil ventanas de curvas de todo el país. Falló: el objetivo eran log-volúmenes absolutos.
- **Transformer v2:** cada curva normalizada por su propio nivel (RevIN) y objetivo log(cum_m / cum_k).
- **Ensambles** por promedio simple.

### Lectura temprana

- Cuenta los meses desde el **arranque real**: el 9 % de los pozos figura con unos pocos m³ dos meses o más antes de producir en serio.
- Promedia una regresión lineal regularizada y árboles de decisión (`HistGradientBoostingRegressor`), sobre el ritmo por día abierto y por metro de rama, el gas, el agua, el diseño y la ubicación.
- El rango del 80 % sale de los errores de validación cruzada en los pozos de los últimos 24 meses.
- A más de 3 meses usa, en cada caso, el método con menor error entre el modelo, la regla simple y el promedio de los dos.

---

## Estructura

```
notebooks/vaca_muerta_pipeline.ipynb   las 16 celdas, cada una con su explicación
docs/index.html                        informe
docs/tablero/                          tablero interactivo y sus datos
resultados/etapa_1/                    reportes de las Celdas 2 a 10
resultados/etapa_2/                    reportes de las Celdas 11 a 16 y pronósticos con huella digital
herramientas/preparar_datos.py         convierte la salida de la Celda 16 en los datos del tablero
requirements.txt
LICENSE
```

| Celda | Qué hace | Reporte |
|---|---|---|
| 1 | Descarga a Google Drive (CKAN + Wayback) | — |
| 2 | Verificación de los datos y conversión a Parquet | `verificacion_datos.txt` (primera pasada, antes de subir los archivos faltantes) |
| 3 | Tablas maestras limpias | `construccion_tablas.txt` |
| 4 | Dataset de modelado, particiones y tensores | `dataset_modelado.txt` |
| 5 | Tarea A: LightGBM, ablaciones y SHAP | `tarea_A_lightgbm.txt` |
| 6 | Tarea A: mejoras, CQR y réplica de la tesis | — (la salida se revisó en pantalla) |
| 7 | Tarea A: test final | `tarea_A_final.txt` |
| 8 | Tarea B: Arps, curva tipo y LightGBM | `tarea_B_lineas_base.txt` |
| 9 | Tarea B: Transformer v1 preentrenado | `tarea_B_redes.txt` |
| 10 | Tarea B: red v2, ensambles y ranking | `tarea_B_v2.txt`, `tarea_B_v2.csv` |
| 11 | Mapas geológicos y unión con los datos de Neuquén | `geologia.txt` |
| 12 | Modelo que separa roca, diseño y operadora | `geologia_modelo.txt` |
| 13 | Examen a ciegas antes de producir | `examen_ciego.txt` |
| 14 | Revisión de los datos guardados | `revision_drive.txt` |
| 15 | Lectura temprana y su examen a ciegas | `lectura_temprana.txt` |
| 16 | Validación a 12, 24 y 36 meses y datos del tablero | `tablero_datos.txt` |

Los reportes `construccion_tablas.txt` y `dataset_modelado.txt` están en las dos carpetas: los de `etapa_2/` son de la actualización de diciembre.

### Diferencias con la corrida original

Las Celdas 11 a 16 están como se corrieron. En la Celda 15 eso incluye un error conocido, explicado en el notebook, para que los pronósticos sigan coincidiendo con su huella. Las Celdas 1 a 10 tienen estos arreglos ya aplicados:
- **Celda 2:** reconoce la clave `idpo` del archivo de trayectorias.
- **Celda 3:** detecta los huecos comparando cada mes con el mismo mes del año anterior y del siguiente.
- **Celda 6:** las secciones 4 y 5 son las de la Celda 6b. Los cuantiles usan la variante v2, porque LightGBM no admite `monotone_constraints` con `objective='quantile'`.
- **Celda 8:** el resumen es el de la Celda 8b, que reemplaza un `groupby.apply` que devolvía una serie apilada.
- **Celda 0** (el primer intento de descarga): se quitó, porque la Celda 1 la reemplaza.

---

## Cómo reproducir

1. Abrir `notebooks/vaca_muerta_pipeline.ipynb` en Google Colab, con GPU para las celdas 9 y 10. Se usó una L4. Las Celdas 11 a 16 no necesitan GPU.
2. Correr las celdas en orden. Montan Drive y trabajan en `/MyDrive/VacaMuerta/`. Cada celda lee del disco lo que dejó la anterior, así que se puede reiniciar el entorno entre celdas.
3. Cada celda escribe su reporte en `/MyDrive/VacaMuerta/reports/`.

Colab ya trae todas las dependencias. `requirements.txt` sirve para correrlo en otro entorno, donde hay que reemplazar el montaje de Drive por una ruta local.

---

## Límites

- **No dice dónde perforar.** El modelo previo a producir no aprobó el examen a ciegas.
- **Lectura temprana:** con 1 y 2 meses los rangos quedan demasiado angostos, y el examen aprobado tiene 31 pozos.
- **Economía del tablero:** es una cuenta simple, sin descuento, gas, impuesto a las ganancias ni instalaciones de superficie. El costo del pozo, la operación y los impuestos iniciales son supuestos que el usuario puede cambiar.
- **Año 2023 del país:** en la actualización de diciembre se leyó cortado. No afecta a los pozos de Vaca Muerta.
- **Gas:** el test final tiene solo 68 pozos. El modelo no supera a la mediana del área.
- **Sesgo en áreas nuevas:** el modelo sobrepredice 2025 en algunas áreas, como Loma Colorada (+68 %) y La Amarga Chica (+32 %).
- **Datos que faltan:** no hay presiones de fondo, ni perfiles petrofísicos, ni espaciamiento real entre ramas. Las trayectorias cubren cerca de la mitad de los pozos y ninguno de los que arrancaron en 2026.
- **Calidad de la fuente:** los datos los declaran las operadoras y tienen errores, que se limpian con reglas explícitas y contadas en la Celda 3. El último mes publicado suele estar incompleto.

## Referencias

- Fernández Gazzaniga (2026). Tesis de maestría, Universidad Torcuato Di Tella. Predicción de Q12 en pozos de gas de Vaca Muerta. Es la línea base y el protocolo que se replica en las celdas 6 y 7.
- Secretaría de Energía de la Nación. Resolución 319/93 y su instructivo (códigos de navegación y de tipo de pozo).
- Arps, J. J. (1945). *Analysis of Decline Curves*. Transactions of the AIME, 160.
- Romano, Patterson y Candès (2019). *Conformalized Quantile Regression*. NeurIPS.
- Kim et al. (2022). *Reversible Instance Normalization for Accurate Time-Series Forecasting against Distribution Shift* (RevIN). ICLR.

## Licencia

El código está bajo licencia [MIT](LICENSE). Los datos de origen son públicos y los publica la Secretaría de Energía en datos.gob.ar.
