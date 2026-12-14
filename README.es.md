# Predicción del Gran Premio de Las Vegas 2026

[English version](README.md)

El trabajo final de *Laboratorio de Datos* (Licenciatura en Ciencias Físicas, Universidad de Buenos Aires, 2026), hecho con Lucas Virzi y Franco Villegas; los tres trabajamos en todas las partes. Días antes de la clasificación, intentamos responder cuatro preguntas sobre la carrera de Fórmula 1 en Las Vegas: cómo iba a quedar la grilla de salida, quiénes iban a ganar más posiciones en la primera vuelta, si iba a haber safety car y cómo iba a terminar la carrera.

La regla que nos pusimos fue que cada modelo tenía que ganarle a un baseline simple, con un intervalo de confianza que no incluyera el cero. Si no, decíamos que el modelo no aportaba nada, y eso pasó más de una vez. La carrera ya se corrió, así que esta página también compara la predicción con lo que pasó de verdad.

![Predicción contra resultado real](figures/prediction_vs_race_es.png)

## Datos

Dos fuentes públicas, de 2021 a 2026: [Jolpica](https://api.jolpi.ca/ergast/) para grillas, clasificación, posiciones al final de la vuelta 1 y resultados, y [OpenF1](https://openf1.org) para clima, neumáticos, ritmo en prácticas y mensajes de dirección de carrera (de ahí salen los safety car). OpenF1 recién arranca en 2023. Cada sesión de OpenF1 se asigna a la carrera de Jolpica más cercana por fecha, y los pilotos se unen por su código de tres letras: quedaron unidas 455 de 495 sesiones y 85 de 86 combinaciones de piloto y temporada. En total son 134 carreras y 2718 filas, una por piloto y carrera.

La regla más importante es que para predecir una carrera solo se puede usar lo que se sabía antes de ella. Todas las variables históricas se calculan con un corrimiento de una carrera, y los promedios se hacen primero por carrera para que dos compañeros de equipo no se contaminen entre sí. Las filas de Las Vegas se agregan a la tabla con el resultado vacío y pasan exactamente por las mismas cuentas que cualquier carrera pasada.

## Método

Con esas filas armamos variables en varios grupos: la forma reciente del piloto y del equipo en las últimas 5 y 15 carreras, el historial en el circuito, la pelea por el campeonato, choques y abandonos, y el clima. Algunas costaron trabajo. En las temporadas recientes Jolpica ya no dice "accidente" o "colisión" cuando un auto abandona, solo "Retired", así que el conteo de choques salía vacío. Lo recuperamos cruzando con los mensajes de dirección de carrera que nombran al piloto en un incidente, y en 2026 pasamos de 0 choques detectados a 37. Los valores de un novato con una sola carrera se mezclan con los de su equipo, que vale como 8 carreras del piloto; ese 8 lo elegimos viendo qué valor anticipaba mejor el resultado siguiente de los pilotos con menos de 10 carreras.

Las variables se quedaron solo si existían en al menos la mitad de las filas y para Las Vegas, si no eran redundantes con otra mejor (correlación mayor a 0.85) y, en el caso de cuadrados e interacciones, si bajaban el error en validación cruzada. Varias variables que nos gustaban, como las del clima, no pasaron el filtro.

La partición es temporal dentro de cada temporada: el primer 70% de las carreras para entrenar y el último 30% para evaluar. Cada modelo se compara con un baseline, y la diferencia se calcula con un bootstrap de 2000 sorteos de carreras.

| Pregunta | Baseline | Mejor modelo | Resultado en las carreras de prueba |
|---|---|---|---|
| Grilla de salida | promedio de las últimas 5 clasificaciones | Ridge | 3.40 contra 3.59 puestos de error por piloto; una mejora chica pero real |
| Posiciones ganadas en la vuelta 1 | ganancia típica de esa casilla | Ridge | correlación de Spearman 0.34 contra 0.27, IC 95% de la diferencia [0.024, 0.115] |
| Safety car | predecir siempre el 48% histórico | ninguno | ningún modelo lo supera: AUC 0.50 y p-valor 0.50 en el test de permutación |
| Orden de llegada | llegan en el orden en que largan | Ridge | 3.61 contra 3.65 puestos con la grilla predicha; no se distinguen |

## Lo que encontramos en el camino

**Ganar posiciones no es lo mismo que largar bien.** Los que más posiciones ganan en la vuelta 1 son los que largan atrás, simplemente porque tienen más autos para pasar. Por eso armamos una calidad de largada que compara cada largada solo con las que salieron desde la misma casilla y la expresa como un percentil. Ganar un puesto saliendo 3º es excepcional, y ganarlo saliendo 19º es lo normal. Con esa medida, los mejores largadores son los que uno esperaría, con Verstappen y Leclerc arriba. Antes de la corrección, Sainz y Pérez estaban primeros solo porque suelen largar atrás.

![Calidad de largada de cada piloto](figures/start_quality_es.png)

**Una hipótesis que no se sostuvo.** Esperábamos que los equipos con motor fuerte clasificaran mejor en los circuitos de potencia (Spa, Monza, Las Vegas). Clasifican unos 2.7 puestos adelante, pero en todos los circuitos por igual: la diferencia entre los circuitos de potencia y el resto dio −0.010, con un intervalo del 95% de [−0.080, 0.062]. En el gráfico, cada barra es la ventaja de los motores fuertes en una temporada, en los circuitos de potencia (naranja) y en el resto (azul).

![Ventaja de los motores fuertes por temporada](figures/hipotesis_motor.png)

**El safety car no tiene señal en estos datos.** Probamos regresión logística, random forest, XGBoost, SVM y KNN. Ninguno le ganó a la tasa histórica, y al mezclar las etiquetas al azar vimos que su AUC era lo mismo que da el azar. Para Las Vegas usamos el 48% de base.

**Neumáticos blandos en la largada.** A igual casilla, largar con blandos se asoció con 0.36 posiciones menos en la vuelta 1, pero el intervalo incluye el cero, así que no hay evidencia ni a favor ni en contra.

## La predicción

Para la llegada, con el error que tuvo el modelo con cada piloto en las carreras de prueba simulamos la carrera 5000 veces, y de ahí salen una probabilidad y un rango del 80% para cada piloto. En las carreras de prueba, el 83% de las llegadas reales cayó dentro de ese rango.

![Grilla final predicha antes de la clasificación](figures/grid_final_predicho.png)

Antes de la clasificación, el modelo ponía a Antonelli en la pole y como el ganador más probable (41%), con Hamilton y Leclerc completando el podio. Verstappen, predicho cuarto, era el pronóstico más seguro: 97% de probabilidad de sumar puntos.

## Lo que pasó

Antonelli hizo el mejor tiempo en la clasificación, como predijimos, pero una penalización de cinco puestos por cambiar el motor lo mandó 6º en la grilla, y otros cuatro pilotos también fueron penalizados ([grilla oficial](https://formula1.com/en/latest/article/official-grid-who-starts-where-in-las-vegas-after-multiple-penalties.1PRdR9E7qYRjHoRh1NlDR4)). Verstappen largó desde la pole y ganó delante de Norris y Piastri, en una carrera caótica con safety car, un choque entre los Ferrari y cuatro autos que no terminaron o no largaron ([resultado oficial](https://www.formula1.com/en/results/2026/races/1300/aa/race-result)). Comparándolo con la predicción ([`tools/compare_with_race.py`](tools/compare_with_race.py)):

- La grilla predicha coincidió con la clasificación mejor que en la prueba: 2.7 puestos de error por piloto (3.4 en la prueba), con una correlación de rangos de 0.83, y la pole predicha fue correcta. Lo que cambió el orden de largada fueron las penalizaciones, que el modelo no tiene en cuenta.
- El orden de llegada predicho le erró por 4.2 puestos por piloto, con una correlación de rangos de 0.70. Usar el orden real de la clasificación como llegada le habría errado por 4.4, y usar la grilla real de largada, por 5.0.
- 15 de los 22 pilotos terminaron dentro de su rango del 80% (68%, contra 83% en la prueba). Entre los que quedaron afuera están los que remontaron desde muy atrás después de sus penalizaciones, como Piastri del 17º al 3º y Sainz del 20º al 8º, y Lindblad, que hizo un trompo detrás del safety car y abandonó.
- Hubo safety car. Le habíamos dado 48%, que es todo lo que permitían los datos.

Una sola carrera no alcanza para confirmar ni para descartar un modelo. Aun así, el resultado coincide con lo que nos decía la prueba: el modelo sirve para decir quiénes son candidatos al podio y a los puntos, no para acertar el orden exacto.

## Repositorio

El [notebook](notebooks/f1_las_vegas_2026.ipynb) es la versión final que presentamos, con las salidas de su ejecución en Google Colab; los números de esta página salen de esa ejecución. En [`data/`](data) están los archivos de Jolpica y OpenF1 tal como estaban antes del fin de semana de Las Vegas (hasta São Paulo 2026), y el notebook los lee cuando se corre fuera de Colab. La descarga está apagada por defecto: con las carreras que se corrieron después, Las Vegas dejaría de ser una carrera futura.

Volver a correrlo con `data/` da números algo distintos. Después de la presentación se completaron los archivos de clima y neumáticos de 2023 a 2025 (las carreras con clima pasaron de 29 a 87), así que algunas variables ahora pasan el filtro de selección. La mayoría de los resultados casi no se mueven: correlación de la vuelta 1 de 0.344 en vez de 0.342, error de llegada de 3.68 en vez de 3.61, el mismo veredicto sobre el safety car y Antonelli sigue favorito con 41%. El podio predicho pasa a ser Antonelli, Leclerc y Russell, y Random Forest pasa a ser el mejor modelo para la grilla.

Las tablas que produjo la predicción están en [`results/`](results), junto a la clasificación y el resultado reales, y la [presentación](presentation/presentacion_grupo9.pdf) es la que dimos en clase.

```bash
pip install -r requirements.txt
cd notebooks && jupyter nbconvert --to notebook --execute f1_las_vegas_2026.ipynb --output rerun.ipynb   # unos 2 minutos
cd .. && python tools/compare_with_race.py      # predicción contra carrera, y las figuras de esta página
```
