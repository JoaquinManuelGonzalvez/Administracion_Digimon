# Datos de prueba

Tres archivos para probar tu importación **sin depender de internet**. Todos tienen la estructura de la Digimon API (`name`, `img`, `level`).

| Archivo | Contenido | Para qué sirve |
|---|---|---|
| `datos_api_digimon_completo.json` | Volcado **real** de la API: 209 digimones. | Probar la importación completa. |
| `muestra_api_digimon.json` | 16 registros reales extraídos del volcado (los dos primeros de cada nivel). | Pruebas rápidas de importación y de repositorios. |
| `muestra_api_casos_limite.json` | 10 registros **deliberadamente problemáticos** (apoyados en nombres reales o inventados). | Comprobar que tu importación no se rompe y trata cada caso con criterio. |

Notas:

- El volcado completo se hizo en un momento concreto: la API puede cambiar. Compáralo con lo que devuelve hoy.
- Los datos reales también pueden tener rarezas. Examínalos antes de programar.
- Las imágenes de los datos reales están alojadas en un servidor externo.
- El archivo de casos límite es **sintético**: algunos registros se han alterado a propósito.
