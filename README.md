# D10Z

Herramienta minimalista para diseñar y ejecutar planes de conexión con la precisión de un bisturí. El proyecto expone una API de grafos, utilidades para aplicar planes declarativos y un CLI que recibe instrucciones tipo "crear", "conectar" o "eliminar" y entrega un mapa resultante.

## Características

- **API estricta** (`Graph`) para agregar nodos, crear o remover conexiones y validar cada operación.
- **Planes declarativos** en JSON reutilizables para documentar configuraciones de red o dependencias.
- **CLI** (`d10z`) que combina planes preexistentes con ajustes ad hoc desde la línea de comandos.

## Instalación local

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .[dev]
```

## Uso rápido

Crear un plan `plan.json`:

```json
{
  "add_nodes": ["core", "edge", "db"],
  "connect": [
    "core:edge",
    {"source": "edge", "target": "db", "bidirectional": false}
  ]
}
```

Aplicarlo y ajustar conexiones desde la terminal:

```bash
python -m d10z.cli --plan plan.json --connect "core->db" --remove-node db
```

El comando imprime la matriz de adyacencia final en JSON o la escribe en un archivo si se indica `--output ruta.json`.

## Pruebas

```bash
pytest
```
