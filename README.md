# scriptum_reader

Analizador de textos en Python con selección de modo de análisis y niveles editoriales configurables.

## Descripción

`scriptum_reader` es una herramienta de línea de comandos para:
- leer archivos de texto,
- analizar palabras o párrafos,
- calcular métricas básicas (densidad, diversidad, repetición),
- y clasificar resultados según un perfil editorial seleccionado.

El programa **no traduce**, **no interpreta semánticamente** ni incluye datos de ejemplo.

## Características

- Modo de análisis:
  - palabras
  - párrafos
- Niveles editoriales:
  - lector
  - editor
  - academico
- Perfiles inmutables de criterio
- Validación robusta de entradas
- Ejecución local (sin dependencias externas)

## Requisitos

- Python 3.10 o superior

Instalar dependencias (si aplica):

```bash
pip install -r requirements.txt