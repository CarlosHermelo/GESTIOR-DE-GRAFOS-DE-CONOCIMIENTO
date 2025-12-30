# Sistema de Grafos de Conocimiento - Claude Code

## Descripción General

Este proyecto es un **sistema completo de construcción de grafos de conocimiento** que utiliza múltiples agentes especializados de Claude Code para orquestar todo el proceso, desde la definición de objetivos hasta la consulta del grafo final.

El sistema soporta dos tipos de proyectos:
- **TEXTO**: Construcción de grafos a partir de documentos PDF/TXT
- **CSV**: Construcción de grafos a partir de vuelcos de bases de datos relacionales

---
## API de google
- En la generacion de script cuando Use la API de Google debe usar la nueva google.genai

## Subagentes Disponibles

### 1. **orquestador**
**Archivo**: `.claude/agents/orquestador.md`

**Propósito**: Coordinador maestro de todos los subagentes del sistema.

**Responsabilidades**:
- Gestiona el ciclo de vida completo de proyectos de grafos
- Orquesta 7 fases para proyectos TEXTO
- Orquesta 3 fases para proyectos CSV
- Configura entorno (.env, estructura de directorios)
- Copia archivos fuente a ubicaciones correctas
- Ejecuta agentes en el orden correcto
- Valida pre-condiciones antes de cada fase

**Cuándo usar**: Al iniciar cualquier proyecto nuevo de grafo de conocimiento.

**Dependencias**: Coordina con todos los demás agentes.

---

### 2. **objetivo**
**Archivo**: `.claude/agents/objetivo.md`

**Propósito**: Captura, valida y refina objetivos de usuario para construir grafos de conocimiento.

**Responsabilidades**:
- Define el objetivo del grafo (¿qué preguntas debe responder?)
- Identifica el dominio (healthcare, legal, financiero, etc.)
- Lista entidades esperadas
- Implementa validación interactiva con el usuario
- Genera `resultados/objetivo_validado.md`

**Cuándo usar**: Primera fase de cualquier proyecto, antes de diseñar el schema.

**Salida**: `resultados/objetivo_validado.md`

---

### 3. **ontologia_txt**
**Archivo**: `.claude/agents/ontologia_txt.md`

**Propósito**: Diseña schemas ontológicos para grafos de conocimiento a partir de documentos de texto.

**Responsabilidades**:
- Analiza documentos del dominio (PDFs, TXTs)
- Diseña estructura de nodos y relaciones
- Define propiedades y constraints
- Genera reglas de validación opcionales
- Crea `resultados/schema_ontologia_validado.json`

**Cuándo usar**: Fase 2 de proyectos TEXTO, después de definir objetivos.

**Dependencias**: Requiere `objetivo_validado.md`

**Salida**: `resultados/schema_ontologia_validado.json`

---

### 4. **ontologia_csv**
**Archivo**: `.claude/agents/ontologia_csv.md`

**Propósito**: Diseña schemas de grafos a partir de archivos CSV (bases de datos relacionales).

**Responsabilidades**:
- Analiza estructura de CSVs con pandas
- Detecta Primary Keys y Foreign Keys
- Usa LLM para proponer schema óptimo
- Implementa validación Human-in-the-Loop (HITL)
- Aplica convenciones Neo4j (PascalCase, UPPER_SNAKE_CASE)
- Genera `resultados/schema_csv_validado.json`

**Cuándo usar**: Fase 2 de proyectos CSV, cuando tienes vuelcos de BD relacional.

**Dependencias**: Requiere `objetivo_validado.md` y archivos CSV en subcarpeta

**Salida**: `resultados/schema_csv_validado.json`

---

### 5. **crear_BDVl**
**Archivo**: `.claude/agents/crear_BDVl.md`

**Propósito**: Crea scripts para construir bases de datos vectoriales con embeddings.

**Responsabilidades**:
- Genera `scripts/vectorial_builder_simple.py`
- Implementa chunking inteligente según tipo de documento
- Usa OpenAI embeddings directamente (sin Langchain)
- Almacena vectores en Chroma
- Extrae metadata rica (tipo_normativa, artículo, año, etc.)

**Cuándo usar**: Fase 3 de proyectos TEXTO, para habilitar búsqueda semántica.

**Dependencias**: Solo dependencias esenciales (openai, chromadb, pdfplumber, python-dotenv)

**Variables de entorno**:
- `OPENAI_API_KEY` (requerido)
- `EMBEDDING_MODEL` (opcional, default: text-embedding-3-small)
- `VECTOR_DB_PATH` (opcional, default: ./chroma_db/)

**Salida**:
- `scripts/vectorial_builder_simple.py`
- `README_BDVECTORIAL.md`

---

### 6. **ingesta_txt**
**Archivo**: `.claude/agents/ingesta_txt.md`

**Propósito**: Crea scripts de ingesta de datos desde PDFs/TXTs a Neo4j.

**Responsabilidades**:
- Genera `scripts/ingestor_mejorado.py`
- Extracción LLM-based con normalización
- Validación contra schema ontológico
- Tracking de costos de API
- Manejo robusto de errores
- Logging detallado

**Cuándo usar**: Fase 4 de proyectos TEXTO, después de tener schema y BD vectorial.

**Dependencias**:
- Requiere `schema_ontologia_validado.json`
- Requiere BD vectorial para contexto semántico
- Requiere Neo4j configurado

**Variables de entorno**:
- `OPENAI_API_KEY`
- `NEO4J_URI`, `NEO4J_USER`, `NEO4J_PASSWORD`
- `VECTOR_DB_PATH`

**Salida**:
- `scripts/ingestor_mejorado.py`
- Logs de costos y errores

---

### 7. **ingesta_csv**
**Archivo**: `.claude/agents/ingesta_csv.md`

**Propósito**: Crea scripts para cargar datos de CSV a Neo4j según schema validado.

**Responsabilidades**:
- Genera `scripts/csv_loader.py`
- Crea constraints e índices automáticamente
- Optimización batch para grandes volúmenes
- Validación de integridad referencial
- Manejo transaccional

**Cuándo usar**: Fase 3 de proyectos CSV, después de validar schema.

**Dependencias**:
- Requiere `schema_csv_validado.json`
- Requiere archivos CSV
- Requiere Neo4j configurado

**Variables de entorno**:
- `NEO4J_URI`, `NEO4J_USER`, `NEO4J_PASSWORD`
- `CSV_DIR`

**Salida**:
- `scripts/csv_loader.py`
- `README_CSV_LOADER.md`

---

### 8. **deduplicador**
**Archivo**: `.claude/agents/deduplicador.md`

**Propósito**: Experto en Entity Resolution para deduplicar nodos en grafos.

**Responsabilidades**:
- Crea `scripts/deduplicador_entidades.py`
- Estrategia de 4 capas:
  1. Determinística (claves exactas)
  2. Fuzzy matching (similaridad de strings)
  3. Contextual (relaciones compartidas)
  4. Semántica (embeddings vectoriales)
- Preserva provenance y aliases
- Genera auditoría completa

**Cuándo usar**: Fase 5 de proyectos TEXTO, después de ingesta inicial.

**Dependencias**:
- Requiere grafo cargado en Neo4j
- Puede usar BD vectorial para matching semántico

**Variables de entorno**:
- `NEO4J_URI`, `NEO4J_USER`, `NEO4J_PASSWORD`
- `OPENAI_API_KEY` (opcional, para capa semántica)

**Salida**:
- `scripts/deduplicador_entidades.py`
- Reportes de duplicados fusionados

---

### 9. **preprocesador**
**Archivo**: `.claude/agents/preprocesador.md`

**Propósito**: Pre-procesa grafos con análisis de comunidades y métricas de centralidad.

**Responsabilidades**:
- Crea `scripts/graph_preprocessor.py`
- Algoritmos de detección de comunidades:
  - Louvain
  - Label Propagation
  - Weakly Connected Components (WCC)
- Cálculo de métricas de centralidad:
  - PageRank
  - Betweenness Centrality
  - Degree Centrality
- Generación de resúmenes LLM para comunidades

**Cuándo usar**: Fase 6 de proyectos TEXTO, después de deduplicación.

**Dependencias**:
- Requiere grafo limpio en Neo4j
- Graph Data Science (GDS) library de Neo4j

**Variables de entorno**:
- `NEO4J_URI`, `NEO4J_USER`, `NEO4J_PASSWORD`
- `OPENAI_API_KEY` (para resúmenes)

**Salida**:
- `scripts/graph_preprocessor.py`
- Nuevas propiedades en nodos (community_id, pagerank, etc.)

---

### 10. **asistente**
**Archivo**: `.claude/agents/asistente.md`

**Propósito**: Asistente de consultas GraphRAG que combina búsqueda semántica y estructural.

**Responsabilidades**:
- Crea `scripts/graphrag_assistant.py`
- Implementa 5-6 estrategias adaptativas de consulta:
  1. Vector + Local Graph Traversal
  2. Vector + Community Summaries
  3. Pure Graph Traversal
  4. Hybrid Vector + Global Communities
  5. Fallback Strategies
- Logging completo de queries Cypher
- Modo interactivo con selección de estrategia
- Expansión de parámetros Cypher en logs

**Cuándo usar**: Fase final de proyectos TEXTO/CSV, para consultar el grafo.

**Dependencias**:
- Requiere grafo completo en Neo4j
- Requiere BD vectorial con embeddings
- Requiere comunidades pre-procesadas (opcional pero recomendado)

**Variables de entorno**:
- `NEO4J_URI`, `NEO4J_USER`, `NEO4J_PASSWORD`
- `OPENAI_API_KEY`
- `VECTOR_DB_PATH`

**Salida**:
- `scripts/graphrag_assistant.py`
- Logs de consultas con Cypher expandido
- Respuestas con trazabilidad de fuentes

---

## Flujo de Trabajo Recomendado

### Para Proyectos TEXTO (PDFs/TXTs)

```
1. orquestador
   └─ Inicializa proyecto tipo TEXTO

2. objetivo
   └─ Define objetivo → objetivo_validado.md

3. ontologia_txt
   └─ Diseña schema → schema_ontologia_validado.json

4. crear_BDVl
   └─ Genera script → vectorial_builder_simple.py
   └─ Usuario ejecuta: python scripts/vectorial_builder_simple.py

5. ingesta_txt
   └─ Genera script → ingestor_mejorado.py
   └─ Usuario ejecuta: python scripts/ingestor_mejorado.py

6. deduplicador
   └─ Genera script → deduplicador_entidades.py
   └─ Usuario ejecuta: python scripts/deduplicador_entidades.py

7. preprocesador
   └─ Genera script → graph_preprocessor.py
   └─ Usuario ejecuta: python scripts/graph_preprocessor.py

8. asistente
   └─ Genera script → graphrag_assistant.py
   └─ Usuario ejecuta: python scripts/graphrag_assistant.py
   └─ Consultas interactivas al grafo completo
```

### Para Proyectos CSV (Bases de Datos Relacionales)

```
1. orquestador
   └─ Inicializa proyecto tipo CSV

2. objetivo
   └─ Define objetivo → objetivo_validado.md

3. ontologia_csv
   └─ Analiza CSVs → schema_csv_validado.json

4. ingesta_csv
   └─ Genera script → csv_loader.py
   └─ Usuario ejecuta: python scripts/csv_loader.py

5. asistente (opcional)
   └─ Genera script → graphrag_assistant.py
   └─ Usuario ejecuta: python scripts/graphrag_assistant.py
```

---

## Variables de Entorno Globales

Crear archivo `scripts/.env` con:

```bash
# === OpenAI ===
OPENAI_API_KEY=sk-tu-api-key-aqui
EMBEDDING_MODEL=text-embedding-3-small
LLM_MODEL=gpt-4-turbo

# === Neo4j ===
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=tu-password

# === Directorios ===
PDF_DIR=../fuente/pdf
CSV_DIR=./csv_data/
OUTPUT_DIR=../resultados
VECTOR_DB_PATH=./chroma_db/

# === Proyecto ===
VECTOR_DB_NAME=mi_proyecto_vectordb
```

---

## Estructura de Directorios del Proyecto

```
gestor_de_grafos/
├── .claude/
│   └── agents/
│       ├── orquestador.md
│       ├── objetivo.md
│       ├── ontologia_txt.md
│       ├── ontologia_csv.md
│       ├── crear_BDVl.md
│       ├── ingesta_txt.md
│       ├── ingesta_csv.md
│       ├── deduplicador.md
│       ├── preprocesador.md
│       └── asistente.md
├── scripts/
│   ├── .env
│   ├── vectorial_builder_simple.py
│   ├── ingestor_mejorado.py
│   ├── csv_loader.py
│   ├── deduplicador_entidades.py
│   ├── graph_preprocessor.py
│   └── graphrag_assistant.py
├── fuente/
│   └── pdf/
│       └── (tus archivos PDF/TXT)
├── csv_data/
│   └── (tus archivos CSV)
├── resultados/
│   ├── objetivo_validado.md
│   ├── schema_ontologia_validado.json
│   └── schema_csv_validado.json
├── chroma_db/
│   └── (base de datos vectorial)
└── claude.md (este archivo)
```

---

## Cómo Usar los Agentes

### Invocar un agente específico:

```bash
# Desde la línea de comandos de Claude Code
@orquestador inicializa un proyecto tipo TEXTO para analizar normativas PAMI

@objetivo define el objetivo del grafo

@ontologia_txt diseña el schema basado en los PDFs de normativas

@crear_BDVl crea el script de BD vectorial

# ... y así sucesivamente
```

### Dejar que el orquestador maneje todo:

```bash
@orquestador crea un proyecto completo tipo TEXTO para normativas de salud
```

El orquestador ejecutará automáticamente todos los agentes necesarios en el orden correcto.

---

## Tecnologías Utilizadas

- **Neo4j**: Base de datos de grafos
- **Chroma**: Base de datos vectorial
- **OpenAI API**: Embeddings y LLM para extracción
- **Python**: Lenguaje principal para scripts
- **pandas**: Análisis de CSVs
- **pdfplumber**: Extracción de PDFs
- **Cypher**: Lenguaje de consultas de Neo4j
- **Graph Data Science (GDS)**: Algoritmos de grafos en Neo4j

---

## Ventajas del Sistema

1. **Modular**: Cada agente tiene una responsabilidad específica
2. **Automatizado**: El orquestador coordina todo el flujo
3. **Validado**: Human-in-the-Loop en fases críticas
4. **Trazable**: Logs completos de todas las operaciones
5. **Optimizado**: Estrategias inteligentes de chunking, batching, y consulta
6. **Transparente**: Costos de API visibles
7. **Flexible**: Soporta múltiples dominios y tipos de datos

---

## Próximos Pasos

1. Ejecutar `@orquestador` para iniciar tu proyecto
2. Configurar `scripts/.env` con tus credenciales
3. Seguir las fases propuestas por el orquestador
4. Ejecutar los scripts generados
5. Consultar el grafo con `graphrag_assistant.py`

---

**Última actualización**: 2025-12-24
**Versión del sistema**: 1.0
**Autor**: Sistema Claude Code con 10 agentes especializados
