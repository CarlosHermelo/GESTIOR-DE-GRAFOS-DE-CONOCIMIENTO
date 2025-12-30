# Ontologia Builder - Diseñador Automatizado de Schemas

Script automatizado que usa **Gemini 1.5 Flash** para diseñar schemas ontológicos optimizados para grafos de conocimiento y GraphRAG.

---

## Características

✅ **Procesa PDFs completos** (no chunking) hasta ~800 páginas
✅ **Contexto de 1M tokens** con Gemini Flash
✅ **Análisis multimodal** (texto, imágenes, tablas en PDFs)
✅ **Diseño ontológico automático** con validación LLM
✅ **Validación interactiva** con contenido real del PDF
✅ **Consultas Cypher clasificadas** por estrategia GraphRAG
✅ **Rules as Tests** (opcional)
✅ **Provenance obligatorio** (nodo :Evidencia)

---

## Pre-requisitos

### 1. Objetivo Validado
**Ubicación:** `../resultados/objetivo_validado.md`

Si no existe, ejecuta primero:
```bash
python objetivo_generator.py
```

### 2. Archivos de Contexto del Dominio
**Ubicación:** `../contexto_dominio/`

Debe contener:
- **PDFs**: Documentos del dominio (normativas, papers, manuales)
- **TXTs**: Glosarios, especificaciones (opcional)

Ejemplo:
```
contexto_dominio/
├── RESOL-2024-2562-INSSJP-DE#INSSJP.pdf
├── normativa_prestaciones.pdf
└── glosario_terminos.txt (opcional)
```

### 3. Google API Key
**Ubicación:** `.env` (en este directorio)

Debe contener:
```bash
GOOGLE_API_KEY=tu-api-key-aqui
```

**Obtener API Key:**
1. Ir a https://aistudio.google.com/app/apikey
2. Crear nueva API key
3. Copiar y pegar en `.env`

### 4. Dependencias Python
Instalar:
```bash
pip install google-generativeai python-dotenv
```

O usando el archivo de requirements:
```bash
pip install -r requirements_ontologia.txt
```

---

## Uso

### Ejecución Básica

```bash
cd scripts
python ontologia_builder.py
```

### Flujo del Script

El script ejecuta automáticamente estos pasos:

#### PASO 1: Carga del Objetivo
Lee `../resultados/objetivo_validado.md` y extrae:
- Objetivo del usuario
- Dominio
- Entidades clave esperadas
- Preguntas de competencia
- Si requiere Rules as Tests

#### PASO 2: Escaneo de Archivos
Busca todos los PDFs y TXTs en `../contexto_dominio/`

#### PASO 3: Análisis de Documentos con Gemini Flash
Para cada PDF/TXT:
1. Sube el archivo completo a Gemini
2. Analiza conceptos, relaciones, propiedades
3. Extrae reglas de negocio y aspectos temporales
4. Consolida en un mapa conceptual único

**Ventajas de procesar PDFs completos:**
- ✅ Contexto completo (no se pierden relaciones entre secciones)
- ✅ Más rápido (1 llamada vs múltiples chunks)
- ✅ Más barato (~$0.075 por 1M tokens)
- ✅ Soporte multimodal nativo (tablas, diagramas)

#### PASO 4: Diseño del Schema
Genera automáticamente:

**Nodos:**
- Label en PascalCase (`:Normativa`, `:Prestacion`)
- Propiedades de identidad (para UNIQUE constraints)
- Propiedades descriptivas
- `schema_version: "1.0"` en todos los nodos

**Nodo :Evidencia (OBLIGATORIO):**
```cypher
(:Evidencia {
  id_evidencia: "uuid",
  documento_fuente: "archivo.pdf",
  pagina: 5,
  seccion: "Artículo 3",
  texto_extracto: "...",
  confidence: 0.95,
  fecha_extraccion: datetime(),
  schema_version: "1.0"
})
```

**Relaciones:**
- Tipo en UPPER_SNAKE_CASE (`:REGULA`, `:MODIFICA`)
- `:RESPALDA` desde cualquier nodo → `:Evidencia`

**Constraints e Índices:**
```cypher
CREATE CONSTRAINT FOR (n:Normativa) REQUIRE n.numero IS UNIQUE
CREATE INDEX FOR (n:Normativa) ON (n.fecha_vigencia)
```

**Consultas Cypher por Pregunta de Competencia:**
- `tipo_pregunta`: directa | agregacion | path_finding | temporal | comparativa
- `estrategia`: vector_local | vector_community | pure_graph | hybrid
- `flujo_razonamiento`: Pasos lógicos del razonamiento
- `cypher`: Consulta específica
- `evidencia_cypher`: Consulta para recuperar evidencia

**Rules as Tests (si activado):**
Consultas Cypher de validación para reglas de negocio

#### PASO 5: Validación Interactiva (OPCIONAL)

El script preguntará:
```
¿Deseas validar el schema con contenido real del PDF? (s/n):
```

**Recomendación:**
- **Responder 's'** si es la primera vez (detecta huecos en el schema)
- **Responder 'n'** si solo regeneras

**Si validas:**
1. Selecciona un PDF representativo
2. Selecciona una pregunta del objetivo o escribe una propia
3. El script:
   - Lee contenido real del PDF
   - Identifica entidades y relaciones reales
   - Mapea contra el schema propuesto
   - Simula datos que se extraerían
   - Genera consulta Cypher para la pregunta
   - Evalúa cobertura (0-10) y confianza (0-10)
   - Sugiere mejoras

**Ventajas de esta validación:**
- ✅ Simple (no requiere Neo4j instalado)
- ✅ Rápida (20-30 segundos)
- ✅ Usa datos reales del dominio (no sintéticos)
- ✅ Detecta nodos/relaciones faltantes

#### PASO 6: Generación de Salida

Crea `../resultados/schema_diseñado.md` con:

1. **Schema Simplificado** (Vista ejecutiva)
2. **Nodos Detallados** (propiedades, constraints, índices)
3. **Nodo :Evidencia** (provenance obligatorio)
4. **Relaciones Detalladas**
5. **Consultas de Competencia** con estrategias GraphRAG
6. **Rules as Tests** (si activado)
7. **Validación del Schema** (si se ejecutó)
8. **Archivos Fuente Analizados**
9. **Log de Versionado**

---

## Salida del Script

### Archivo Generado

**Ubicación:** `../resultados/schema_diseñado.md`

### Ejemplo de Salida en Consola

```
============================================================
ONTOLOGIA BUILDER - Diseño Automatizado de Schemas
============================================================

✓ Objetivo cargado: proyecto_20251226_142105
  Dominio: healthcare
  Entidades: 6
  Preguntas: 3

✓ Archivos encontrados:
  - RESOL-2024-2562-INSSJP-DE#INSSJP.pdf (508.0 KB)

📄 Analizando documentos con Gemini Flash...

  Procesando RESOL-2024-2562-INSSJP-DE#INSSJP.pdf...
    ✓ Archivo subido (URI: files/xyz...)
    ✓ Análisis completado

✓ Mapa conceptual consolidado:
  Conceptos: 7
  Relaciones: 12

🏗️  Diseñando schema ontológico...

✓ Schema diseñado:
  Nodos: 8
  Relaciones: 13
  Consultas: 3

============================================================
¿Deseas validar el schema con contenido real del PDF? (s/n): s
============================================================

Archivos PDF disponibles:
  1. RESOL-2024-2562-INSSJP-DE#INSSJP.pdf (508.0 KB)

Selecciona PDF para validación (número): 1

Preguntas disponibles para validar:
  1. [objetivo] ¿Qué normativa vigente contradice los requisitos de la prestación X?
  2. [objetivo] ¿Existen prestaciones que no están respaldadas por ninguna normativa activa?
  3. [objetivo] ¿Hay resoluciones que se solapan en la regulación de una misma práctica médica?
  0. Escribir pregunta propia

Selecciona pregunta (número): 1

🔍 Validando schema con 'RESOL-2024-2562-INSSJP-DE#INSSJP.pdf'...
📋 Pregunta: ¿Qué normativa vigente contradice los requisitos de la prestación X?

  ✓ PDF subido

============================================================
RESULTADOS DE LA VALIDACIÓN
============================================================

📊 Cobertura: 8/10
📊 Confianza: 9/10

🎯 Entidades encontradas: 5
  - Normativa: Resolución 2024-2562 [OK]
  - Prestacion: Consulta Médica [OK]
  - Organismo: INSSJP [OK]
  - Vigencia: 2024-08-01 [OK]
  - Articulo: Artículo 3 [OK]

🔗 Relaciones encontradas: 4
  - REGULA: La resolución 2024-2562 regula las prestaciones... [OK]
  - EMITIDA_POR: Resolución emitida por INSSJP [OK]

💡 Mejoras sugeridas:
  - Agregar propiedad 'tipo_prestacion' en Prestacion
  - Considerar nodo :Contradiccion para conflictos explícitos

🔍 Cypher propuesta:
  MATCH (n:Normativa)-[:REGULA]->(p:Prestacion)
  WHERE n.vigente = true
  RETURN n, p

📝 Generando schema_diseñado.md...

✓ Schema guardado en: ../resultados/schema_diseñado.md

============================================================
[SUCCESS] Schema ontológico generado exitosamente
============================================================

Archivo: ../resultados/schema_diseñado.md
Nodos: 8
Relaciones: 13
Consultas generadas: 3

Validación:
  Cobertura: 8/10
  Confianza: 9/10

✓ Siguiente paso: Crear base de datos vectorial
  python scripts/vectorial_builder_simple.py
```

---

## Troubleshooting

### Error: "No se encontró objetivo_validado.md"

**Causa:** No se ejecutó el script de objetivo.

**Solución:**
```bash
python objetivo_generator.py
```

---

### Error: "GOOGLE_API_KEY no configurado"

**Causa:** Falta la API key en `.env`

**Solución:**
```bash
echo "GOOGLE_API_KEY=tu-api-key-aqui" >> .env
```

---

### Error: "No se encontraron archivos en contexto_dominio"

**Causa:** No hay PDFs/TXTs en la carpeta.

**Solución:**
Copiar archivos a `../contexto_dominio/`

---

### Warning: "PDF grande (>50 MB)"

**Causa:** El PDF excede los límites de Gemini Flash.

**Solución:**
- Dividir el PDF en partes más pequeñas
- Usar solo las secciones relevantes del documento

---

### Error durante análisis: "Could not parse JSON"

**Causa:** Gemini devolvió respuesta mal formateada.

**Solución:**
- El script automáticamente reintenta
- Si persiste, revisar el prompt o reducir tamaño del PDF

---

## Principios del Schema Generado

El script aplica automáticamente estos principios ontológicos:

### 1. Principio de Identidad
- Toda entidad tiene identidad semántica (no solo UUID)
- Clave compuesta única para cada nodo

### 2. Principio de Provenance
- TODO dato extraído tiene trazabilidad
- Nodo `:Evidencia` + relación `:RESPALDA`

### 3. Principio de Versionado
- El schema evoluciona, no se destruye
- Propiedad `schema_version` en todos los nodos

### 4. Principio de Genericidad
- El schema NO hardcodea conceptos de un dominio
- Se adapta leyendo archivos de contexto

### 5. Principio de Verificabilidad
- Si Rules as Tests activado: genera consultas Cypher de validación
- Cada regla mapea a una pregunta de competencia

---

## Costos Estimados

**Gemini 1.5 Flash - Precios (enero 2025):**
- Input: $0.075 por 1M tokens
- Output: $0.30 por 1M tokens

**Ejemplo con PDF de 200 páginas (~150k tokens):**
- Análisis del PDF: ~$0.01
- Diseño del schema: ~$0.02
- Validación (opcional): ~$0.01
- **Total: ~$0.04 por ejecución**

Comparado con GPT-4 Turbo (~$10/1M tokens): **~130x más barato**

---

## Próximos Pasos

Una vez generado el schema:

1. **Revisar** `../resultados/schema_diseñado.md`
2. **Crear base de datos vectorial:**
   ```bash
   python vectorial_builder_simple.py
   ```
3. **Ingestar datos:**
   ```bash
   python ingestor_mejorado.py
   ```

---

## Recursos Adicionales

- **Documentación de Gemini:** https://ai.google.dev/gemini-api/docs
- **Neo4j Cypher Manual:** https://neo4j.com/docs/cypher-manual/current/
- **GraphRAG Strategies:** Microsoft Research

---

**Última actualización:** 2025-12-29
**Versión:** 2.2
**Autor:** Sistema Claude Code - Agente ontologia_txt

---

## Changelog

### v2.2 (2025-12-29)
- Soporte dinámico para Google Gemini y OpenAI (vía PROVEEDOR en .env)
- Análisis de archivos TXT (glosarios, especificaciones)
- Generación de consultas Cypher clasificadas por estrategia
- Validación interactiva con scoring detallado
- Documentación MD completa con todas las secciones
- Mejor manejo de errores y feedback al usuario

### v2.1 (2025-12-26)
- Procesamiento de PDFs completos con Gemini 1.5 Flash
- Validación con contenido real (sin Neo4j)
- Optimización de costos

### v2.0 (2025-12-24)
- Primera versión con arquitectura modular
- Principios ontológicos aplicados automáticamente
