#!/usr/bin/env python3
"""
Script para completar el contenido de los subagentes de Claude Code
desde los archivos originales en la carpeta 'archivos'.
"""

import shutil
from pathlib import Path

# Mapeo de archivos originales a subagentes
AGENT_MAPPING = {
    "archivos/agente_depuracion_grafo.md": ".claude/agents/graph-deduplication-agent.md",
    "archivos/agente_preprocessing_grafo.md": ".claude/agents/graph-preprocessing-agent.md",
    "archivos/agente_schema_csv.md": ".claude/agents/csv-schema-designer-agent.md",
    "archivos/agente_carga_csv_neo4j.md": ".claude/agents/csv-neo4j-loader-agent.md",
    "archivos/agente_diseño_schema.md": ".claude/agents/ontology-schema-designer-agent.md",
    "archivos/agente_bdvectorial.md": ".claude/agents/vector-db-builder-agent.md",
    "archivos/agente_graphrag_assistant.md": ".claude/agents/graphrag-assistant-agent.md",
    "archivos/agente_ingesta_datos.md": ".claude/agents/graph-ingestion-agent.md",
}

def get_agent_header(agent_name):
    """Genera el header YAML del subagente según su nombre."""
    headers = {
        "graph-deduplication-agent.md": """---
name: graph-deduplication-agent
description: Experto en Entity Resolution y depuración de grafos de conocimiento. Genera scripts Python para consolidar duplicados usando algoritmos determinísticos, fuzzy, contextuales y semánticos.
tools: Read, Write, Edit, Bash, Grep, Glob
model: sonnet
permissionMode: default
---

""",
        "graph-preprocessing-agent.md": """---
name: graph-preprocessing-agent
description: Experto en análisis de grafos que crea scripts Python para pre-procesar grafos con algoritmos de detección de comunidades, métricas de centralidad y generación de resúmenes.
tools: Read, Write, Edit, Bash, Grep, Glob
model: sonnet
permissionMode: default
---

""",
        "csv-schema-designer-agent.md": """---
name: csv-schema-designer-agent
description: Arquitecto experto en grafos y bases de datos relacionales. Diseña schemas de grafos a partir de archivos CSV usando LLM y validación Human-in-the-Loop.
tools: Read, Write, Edit, Bash, Grep, Glob
model: sonnet
permissionMode: default
---

""",
        "csv-neo4j-loader-agent.md": """---
name: csv-neo4j-loader-agent
description: Ingeniero experto en Neo4j y carga de datos. Crea scripts Python para cargar datos masivos desde CSV a Neo4j con optimización batch y validación de integridad.
tools: Read, Write, Edit, Bash, Grep, Glob
model: sonnet
permissionMode: default
---

""",
        "ontology-schema-designer-agent.md": """---
name: ontology-schema-designer-agent
description: Arquitecto de ontologías experto en diseño de schemas para grafos de conocimiento. Crea schemas genéricos y robustos aplicando principios ontológicos formales. Soporta Rules as Tests opcional.
tools: Read, Write, Edit, Bash, Grep, Glob, AskUserQuestion
model: sonnet
permissionMode: default
---

""",
        "vector-db-builder-agent.md": """---
name: vector-db-builder-agent
description: Experto en bases de datos vectoriales. Crea scripts Python simplificados para vectorizar documentos PDF/texto con chunking inteligente, embeddings OpenAI y almacenamiento en Chroma.
tools: Read, Write, Edit, Bash, Grep, Glob
model: sonnet
permissionMode: default
---

""",
        "graphrag-assistant-agent.md": """---
name: graphrag-assistant-agent
description: Experto en GraphRAG que crea asistentes inteligentes combinando búsqueda semántica vectorial con consultas estructurales de grafos. Implementa 5-6 estrategias adaptativas con logging completo.
tools: Read, Write, Edit, Bash, Grep, Glob, AskUserQuestion
model: sonnet
permissionMode: default
---

""",
        "graph-ingestion-agent.md": """---
name: graph-ingestion-agent
description: Ingeniero especialista en ingesta de datos para grafos de conocimiento. Genera scripts Python profesionales que extraen información de documentos usando LLMs, normalizan, validan y cargan a Neo4j con trazabilidad completa.
tools: Read, Write, Edit, Bash, Grep, Glob
model: sonnet
permissionMode: default
---

"""
    }
    return headers.get(agent_name, "")


def complete_agent_files():
    """Completa los archivos de subagentes con el contenido original."""
    base_dir = Path(__file__).parent

    for source_file, target_file in AGENT_MAPPING.items():
        source_path = base_dir / source_file
        target_path = base_dir / target_file

        if not source_path.exists():
            print(f"⚠️  Archivo fuente no encontrado: {source_file}")
            continue

        # Leer contenido original
        with open(source_path, 'r', encoding='utf-8') as f:
            original_content = f.read()

        # Obtener header del agente
        agent_filename = target_path.name
        header = get_agent_header(agent_filename)

        # Combinar header + contenido original
        full_content = header + original_content

        # Escribir al archivo del subagente
        target_path.parent.mkdir(parents=True, exist_ok=True)
        with open(target_path, 'w', encoding='utf-8') as f:
            f.write(full_content)

        print(f"[OK] Completado: {target_file}")

    print(f"\n[SUCCESS] Todos los subagentes han sido completados exitosamente!")
    print(f"\n[INFO] Para activar los agentes, reinicia Claude Code.")


if __name__ == "__main__":
    complete_agent_files()
