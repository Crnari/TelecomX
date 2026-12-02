# Telecom X: por qué se van los clientes

Análisis exploratorio de la evasión de clientes (churn) de una empresa de
telecomunicaciones, de los datos crudos a un panel de Power BI con recomendaciones.

La pregunta no es *quién se va a ir*, sino *qué tienen en común los que se fueron*.
El objetivo es que el modelo predictivo que venga después parta de variables ya
entendidas, no de una caja negra.

![Panel de Power BI: resumen](images/powerbi_resumen.png)

---

## Resultados

**Telecom X perdió 1.869 de sus 7.043 clientes, una tasa de evasión del 26,5%.**
Como pagaban más que el promedio, esos clientes se llevaron el **30,5% de la
facturación mensual**.

Cinco segmentos concentran el riesgo. Todos superan con holgura la tasa base:

| Segmento | Evasión | Clientes |
|---|---:|---:|
| Con internet y sin ningún servicio adicional | 52,2% | 693 |
| Primer año de permanencia (0-11 meses) | 48,3% | 2.069 |
| Pago con cheque electrónico | 45,3% | 2.365 |
| Contrato mes a mes | 42,7% | 3.875 |
| Internet por fibra óptica | 41,9% | 3.096 |

**Recomendaciones**, en orden de alcance:

1. **Intervenir en los primeros meses.** El primer año concentra 2.069 clientes con
   un 48,3% de evasión: es donde una acción de retención llega a más gente.
2. **Impulsar los servicios adicionales.** Los 693 clientes con internet y ningún
   adicional son el segmento más crítico del análisis.
3. **Migrar contratos mes a mes.** Incentivo de permanencia para quienes ya superaron
   los 12 meses y siguen sin contrato largo.
4. **Revisar el cheque electrónico.** Antes de actuar, entender si el problema es el
   método o el perfil de quien lo elige.
5. **Investigar la fibra óptica.** Sin datos de incidencias técnicas no hay
   diagnóstico posible, y así se declara.

---

## Hallazgos

Los tres primeros responden a hipótesis escritas *antes* de mirar los datos; el
cuarto y el quinto surgieron del análisis.

### 1. El contrato mes a mes evade 15 veces más que el de dos años

42,7% frente a 2,8%. Y no es un grupo marginal: el contrato mes a mes reúne al 55%
de la cartera.

![Evasión según tipo de contrato](images/churn_contrato.png)

### 2. El cheque electrónico rompe la hipótesis inicial

La hipótesis era que los métodos de pago manuales evadirían más que los automáticos.
Los datos la desmienten en parte: el cheque electrónico llega al 45,3%, pero el
cheque por correo, también manual, queda en 19,1%, por debajo de la base. No es la
manualidad lo que explica el patrón, es un método concreto.

![Evasión según método de pago](images/churn_pago.png)

### 3. Casi la mitad de los clientes nuevos se va en el primer año

La evasión cae de forma sostenida con la antigüedad: 48,3%, 29,5%, 20,9% y 9,6% en
los cuatro tramos. La cartera tiene forma de U, con muchos clientes recién llegados,
muchos de más de cinco años y pocos en el medio. Por eso hablar del "cliente promedio
de 32 meses" describiría a un cliente que casi no existe.

![Evasión según antigüedad](images/churn_antiguedad.png)

### 4. Cada servicio adicional se asocia a menos evasión, sin excepciones

Entre los clientes con internet, la evasión baja escalón a escalón, del 52,2% con
cero servicios adicionales al 5,3% con seis.

![Evasión según servicios contratados](images/churn_servicios.png)

### 5. La fibra óptica evade más que cualquier otro servicio (hallazgo abierto)

41,9% frente al 19,0% de DSL, sobre el 44% de la cartera. No estaba entre las
hipótesis y el dataset no permite explicarlo: haría falta información de incidencias
técnicas, reclamos o motivos de baja.

---

## Decisiones de criterio

Las partes del análisis que más importaron no fueron los gráficos, sino estas
decisiones. Todas están justificadas por escrito en la bitácora del notebook.

- **Un target no se imputa.** 224 registros (3,08%) no tenían la variable de evasión,
  escrita como texto vacío, que `isna()` no detecta. Antes de excluirlos comprobé que
  no fueran un grupo distinto: la mayor diferencia de perfil fue de 4,46 puntos y la
  mediana de antigüedad era idéntica.
- **Deducir no es imputar.** Los 11 registros sin cargo acumulado tenían todos 0 meses
  de antigüedad. Su valor no se estima, se deduce: es 0.
- **Comparar contra la población correcta.** Un cliente sin internet tiene cero
  servicios adicionales porque no puede contratarlos, no porque no quiera. Mezclar a
  los dos grupos en el mismo "cero" habría inflado el hallazgo de servicios, así que
  ese cruce usa solo a los 5.517 clientes con internet.
- **Hipótesis antes que datos.** Las tres hipótesis quedaron escritas y fechadas
  antes del análisis exploratorio. Cuando los datos contradijeron una, se documentó
  la contradicción en lugar de reescribir la hipótesis.
- **Los factores no son independientes.** El 47,7% de los clientes mes a mes paga con
  cheque electrónico, frente al 9,9% de los de dos años. Un análisis exploratorio no
  puede separar el efecto de cada uno, y el informe lo declara como limitación.

Todas las cifras describen **asociaciones, no causas**.

---

## El panel de Power BI

Tres páginas: resumen, factores de evasión y dónde intervenir. En cada gráfico, las
barras rojas son segmentos por encima de la tasa base y las azules, por debajo; la
línea punteada es la tasa base de toda la cartera.

| Factores de evasión | Dónde intervenir |
|---|---|
| ![Panel: factores de evasión](images/powerbi_factores.png) | ![Panel: dónde intervenir](images/powerbi_intervenir.png) |

[Ver el panel completo en PDF](powerbi/TelecomX_Churn.pdf)

Algunos detalles técnicos:

- **Formato `.pbip`.** El modelo (TMDL), las medidas DAX y el diseño de cada página
  (PBIR) son archivos de texto versionados en git, no un binario opaco.
- **El diseño es código.** Las páginas se generan con
  [`powerbi/scripts/generar_informe.py`](powerbi/scripts/generar_informe.py), validado
  contra los esquemas JSON oficiales de Power BI.
- **Nada escrito a mano.** La tasa base es una medida DAX que ignora los filtros, así
  que la línea de referencia sigue siendo la de toda la cartera aunque se filtre por
  género o edad.
- **Una sola fuente.** El panel lee el mismo CSV que genera el notebook. Las medidas
  están en [`powerbi/medidas.dax`](powerbi/medidas.dax) en versión legible.

---

## Cómo se hizo

| Fase | Qué se hizo | Entregable |
|---|---|---|
| 1. Extracción | JSON anidado en cuatro bloques, aplanado con `json_normalize` | DataFrame de 7.267 filas |
| 2. Diagnóstico | Auditoría completa *sin modificar nada*: vacíos invisibles, tipos, duplicados | Lista de 5 problemas |
| 3. Limpieza | Una decisión por problema, cada una justificada | CSV limpio y bitácora |
| 4. Hipótesis | Tres hipótesis escritas antes del análisis | Hipótesis fechadas |
| 5. Exploración | Univariada (perfil de la cartera) y bivariada (cada variable frente a la evasión) | Hallazgos cuantificados |
| 6. Visualización | Gráficos con la tasa base como referencia y el tamaño de cada grupo | 6 gráficos |
| 7. Informe | Conclusiones, recomendaciones y panel de Power BI | Informe y panel |

**Base del análisis:** 7.043 clientes. Variables derivadas: `service_count` (0 a 6
servicios adicionales) y `tenure_grupo` (cuatro tramos de antigüedad, cuyos cortes
son una elección del análisis y no reglas de negocio).

---

## Cómo ejecutarlo

```bash
pip install -r requirements.txt
jupyter notebook notebooks/TelecomX_LATAM.ipynb
```

El notebook usa rutas relativas, así que funciona sin configurar nada.

Para el panel, hay que abrir `powerbi/TelecomX_Churn.pbip` con Power BI Desktop.
Como Power BI exige rutas absolutas, la carpeta del repositorio se indica en el
parámetro `RutaProyecto` (*Transform data → Edit parameters*), con la ruta terminada
en `\`. Después, *Refresh*.

## Estructura

```
TelecomX_LATAM/
├── data/
│   ├── raw/                        JSON original
│   ├── processed/                  CSV limpio (lo genera el notebook)
│   └── TelecomX_diccionario.md     Diccionario de datos
├── notebooks/
│   └── TelecomX_LATAM.ipynb        Análisis completo, con bitácora de decisiones
├── powerbi/
│   ├── TelecomX_Churn.pbip         Proyecto de Power BI
│   ├── TelecomX_Churn.SemanticModel/   Modelo y medidas DAX (TMDL)
│   ├── TelecomX_Churn.Report/      Páginas y visuales (PBIR)
│   ├── TelecomX_Churn.pdf          Panel exportado
│   ├── scripts/generar_informe.py  Generador de las páginas
│   ├── consulta_clientes.pq        Consulta de Power Query (M)
│   ├── medidas.dax                 Medidas en versión legible
│   └── tema_telecomx.json          Tema de colores
├── images/                         Gráficos del notebook y capturas del panel
└── requirements.txt
```

## Stack

Python (pandas, NumPy, Matplotlib, Seaborn) · Jupyter · Power BI (Power Query, DAX,
formato PBIP)

## Uso de IA

Usé Claude Code (Anthropic) como asistente en tres tareas concretas:

- **Depuración:** revisión de código y resolución de errores.
- **Documentación:** mejora de la redacción del informe y de este README.
- **Visualización:** mejoras de diseño en los gráficos y en el panel de Power BI.

El análisis, las hipótesis, las decisiones de limpieza y las conclusiones son mías.
Revisé cada sugerencia y la contrasté con los datos antes de incorporarla.

## Próximo paso

La segunda parte del proyecto construye un modelo predictivo que estime la
probabilidad de evasión de cada cliente, a partir de las variables que identificó
este análisis.

---

**Cristian Cruz**, Data Analyst ·
[LinkedIn](https://www.linkedin.com/in/cristian-cruz-n/)

Proyecto desarrollado a partir del challenge de Data Science de Alura Latam.
