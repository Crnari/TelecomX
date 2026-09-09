# Telecom X — Análisis de evasión de clientes

Análisis exploratorio de la evasión (churn) de una empresa de telecomunicaciones.
El objetivo no es predecir, es entender: identificar y cuantificar qué factores se
asocian al abandono para que un modelo posterior parta de una base explicada.

**Telecom X perdió 1.869 de sus 7.043 clientes: una tasa de evasión del 26,5%.**

---

## Hallazgos

### 1. El tipo de contrato marca la diferencia más grande

El **42,7%** de los clientes con contrato mes a mes abandona, frente al **2,8%** de
los de contrato a dos años. Cuarenta puntos porcentuales entre los extremos.

El contrato mes a mes concentra 3.875 clientes: el 55% de la cartera. Es el grupo
más numeroso y el que peor se comporta.

![Evasión según tipo de contrato](images/churn_contrato.png)

### 2. Casi la mitad de los clientes nuevos se va en el primer año

El **48,3%** de los clientes con menos de 12 meses abandona, 21,7 puntos sobre la
tasa base. Son 2.069 clientes, el 29,4% de la cartera.

La evasión desciende de forma sostenida con la antigüedad: 48,3% → 29,5% → 20,9% →
9,6%.

![Evasión según antigüedad](images/churn_antiguedad.png)

La distribución de antigüedad tiene forma de U: la cartera se concentra en los
clientes recién llegados y en los de más de cinco años, con pocos en el medio.

![Distribución de la antigüedad](images/distribucion_antiguedad.png)

### 3. Cuantos más servicios contrata el cliente, menos abandona

Entre los 5.517 clientes con internet, la relación es monótona sin excepciones: del
**52,2%** de evasión con cero servicios adicionales al **5,3%** con seis.

![Evasión según servicios contratados](images/churn_servicios.png)

Este cruce excluye a los 1.526 clientes sin internet: no pueden contratar
adicionales, así que un valor de cero significa algo distinto en su caso. Mezclarlos
habría producido una tasa engañosa.

### 4. El cheque electrónico rompe el patrón esperado

El **45,3%** de quienes pagan con cheque electrónico abandona, la cifra más alta de
todos los métodos.

La hipótesis previa era que los métodos manuales evadirían más que los automáticos.
**Los datos la desmienten en parte**: el cheque por correo también es manual y su
evasión es del 19,1%, por debajo de la tasa base. No es la manualidad lo que explica
el patrón, es un método concreto.

![Evasión según método de pago](images/churn_pago.png)

### 5. La fibra óptica evade más que cualquier otro servicio (hallazgo abierto)

El **41,9%** de los clientes con fibra óptica abandona, frente al 19,0% de DSL. Son
3.096 clientes, el 44% de la cartera.

Este hallazgo no estaba entre las hipótesis y **no puede explicarse con los datos
disponibles**. Determinar la causa requeriría información que el dataset no
contiene: incidencias técnicas, reclamos, motivo declarado de baja.

---

## Limitación principal

Los factores no son independientes. El 47,7% de los clientes mes a mes paga con
cheque electrónico, frente al 9,9% de los de dos años.

No son el mismo grupo, pero se solapan lo suficiente como para que **un análisis
exploratorio no pueda separar el efecto de cada factor**. Las cifras de este informe
describen asociaciones, no causas aisladas.

---

## Recomendaciones

1. **Intervenir en los primeros meses.** El primer año concentra 2.069 clientes con
   48,3% de evasión: el mayor alcance y el mayor margen de mejora.
2. **Impulsar servicios adicionales.** Los 693 clientes con internet y ningún
   adicional son el segmento más crítico del análisis.
3. **Migrar contratos mes a mes.** Incentivo por permanencia dirigido a quienes ya
   superaron los 12 meses y siguen sin contrato largo.
4. **Revisar el proceso de cheque electrónico.** Entender antes de actuar: comparar
   el perfil de esos 2.365 clientes con el resto.
5. **Investigar la fibra óptica.** Sin diagnóstico previo no hay recomendación
   posible.

---

## Metodología

**Datos.** 7.267 registros en JSON anidado en cuatro bloques, con un nivel extra
dentro de `account`. Aplanado con `pd.json_normalize()` sobre la lista cruda.

**Decisiones de limpieza** (documentadas con su justificación en la bitácora del
notebook):

| Problema | Decisión |
|---|---|
| 224 registros (3,08%) con `churn` vacío | Excluidos. Un target no se imputa. Se verificó antes que su perfil no difiere del resto: diferencia máxima de 4,46 pp y mediana de antigüedad idéntica. |
| 11 registros (0,15%) con `total_charges` vacío | Asignado `0`. No es imputación sino deducción: los 11 tienen `tenure = 0`. |
| `senior_citizen` como entero 0/1 | Convertida a `Yes`/`No`. Como número aparecía en `describe()` como si fuera numérica. |
| `No internet service` en seis columnas de servicios | Normalizado a `No`. Sin internet, el adicional no es contratable. |

**Variables derivadas.** `service_count` (0-6 servicios adicionales) y
`tenure_grupo` (cuatro tramos de antigüedad). Los cortes de los tramos son una
elección del análisis, no reglas de negocio, y así queda declarado.

**Base de análisis:** 7.043 registros.

---

## Alcance

Análisis exploratorio. Identifica asociaciones, no relaciones de causa y efecto.
Todas las cifras provienen del dataset entregado, sin fuentes externas.

El siguiente paso natural es un modelo predictivo que estime la probabilidad de
evasión por cliente. Este análisis provee las variables candidatas.

---

## Estructura del repositorio

```
TelecomX_LATAM/
├── data/
│   ├── TelecomX_diccionario.md Diccionario de datos
│   ├── raw/                    JSON original
│   └── processed/              Dataset limpio (CSV)
├── images/                     Gráficos exportados
├── notebooks/
│   └── TelecomX_LATAM.ipynb    Análisis completo
├── requirements.txt
└── README.md
```

## Cómo ejecutarlo

```bash
pip install -r requirements.txt
jupyter notebook notebooks/TelecomX_LATAM.ipynb
```

Las rutas del notebook son relativas: funciona sin configurar nada.

## Stack

Python · Pandas · NumPy · Matplotlib · Seaborn · Jupyter

---

**Cristian Cruz** — Tecnólogo en Análisis y Desarrollo de Software

**Linkedin**: https://www.linkedin.com/in/cristian-cruz-n/

Proyecto desarrollado como parte del challenge de Data Science de Alura Latam.