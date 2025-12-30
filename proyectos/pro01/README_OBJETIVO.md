# Generador de Objetivos para Grafos de Conocimiento

Script interactivo para capturar, validar y refinar objetivos de grafos de conocimiento usando LLMs (Google Gemini o OpenAI).

## 📋 Descripción

Este script guía al usuario a través de un proceso iterativo para:

1. **Definir el objetivo** del grafo de conocimiento
2. **Validar con LLM** (Google Gemini o OpenAI) la calidad y especificidad
3. **Capturar parámetros técnicos** (tipo de archivo, rutas)
4. **Generar archivos de salida** con versionado automático
5. **Actualizar el estado del proyecto** con trazabilidad completa

## 🔧 Instalación

### Dependencias

```bash
pip install python-dotenv google-genai openai
```

**⚠️ IMPORTANTE**:
- Usa `google-genai` (NUEVA librería oficial de Google, diciembre 2025)
- **NO uses** `google-generativeai` (librería obsoleta)

### Configuración

Crea o edita el archivo `scripts/.env`:

```bash
# Proveedor de LLM: 'google' o 'openai'
PROVEEDOR=google

# === Configuración Google (usando NUEVA API google-genai) ===
GOOGLE_API_KEY=tu-api-key-aqui
LLM_MODEL_GOOGLE=gemini-2.0-flash-exp

# === Configuración OpenAI ===
OPENAI_API_KEY=sk-tu-api-key-aqui
LLM_MODEL=gpt-4-turbo
```

#### Modelos disponibles de Google Gemini (nueva API):
- `gemini-2.0-flash-exp` (experimental, rápido, recomendado)
- `gemini-3-flash-preview` (rápido)
- `gemini-3-pro-preview` (más potente)

## 🚀 Uso

### Ejecución Básica

```bash
python scripts/objetivo_generator.py
```

### Flujo Interactivo

El script te guiará paso a paso:

1. **Lectura de contexto** (automática):
   - Lee `datos/config/proyecto.json` si existe
   - Autocompleta nombre de proyecto, tipo de fuente
   - Evita preguntas redundantes

2. **Definición del objetivo**:
   - Ingresa el objetivo de tu grafo
   - El LLM valida especificidad y accionabilidad
   - Itera hasta obtener un objetivo válido

3. **Preguntas de competencia**:
   - El LLM sugiere preguntas que el grafo debe responder
   - Puedes agregar/modificar las preguntas

4. **Parámetros técnicos**:
   - Tipo de archivo (PDF/TXT/CSV) - autocompletado si existe config
   - Ruta a archivos fuente
   - Nombre del proyecto - autocompletado si existe config

5. **Generación de archivos**:
   - `resultados/objetivo_validado.md` - Objetivo validado
   - `datos/estado_proyecto.json` - Estado del proyecto

## 📁 Salidas

### `resultados/objetivo_validado.md`

Contiene:
- Objetivo del usuario
- Dominio inferido (healthcare, legal, commercial, etc.)
- Entidades clave identificadas
- Preguntas de competencia
- Validación del LLM

### `datos/estado_proyecto.json`

Contiene:
- Nombre del proyecto
- Tipo de proyecto
- Dominio
- Fase actual
- Historial de fases completadas
- Modelo LLM usado

## 🔄 Versionado Automático

Si ejecutas el script múltiples veces:

- **Primera ejecución**: Crea `objetivo_validado.md`
- **Ejecuciones posteriores**:
  - Preserva el objetivo anterior como `objetivo_validado_20251226_143052.md`
  - Crea un nuevo `objetivo_validado.md`
  - Mantiene historial completo de versiones

**Ejemplo de historial:**
```
resultados/
├── objetivo_validado.md                    # Versión actual
├── objetivo_validado_20251226_143052.md    # Versión anterior
└── objetivo_validado_20251225_091234.md    # Versión más antigua
```

## 🧠 Context-Aware

El script lee automáticamente `datos/config/proyecto.json` para autocompletar:

- ✅ **Nombre del proyecto**: Si existe, NO pregunta
- ✅ **Tipo de fuente**: Si existe, NO pregunta
- ✅ **Ruta sugerida**: Sugiere la ruta del config (puedes cambiarla)

### Ejemplo: Primera Ejecución (Sin Config)

```bash
$ python scripts/objetivo_generator.py

🚀 Iniciando generador de objetivos...
ℹ️  No se encontró configuración previa del proyecto

# El script pregunta TODO:
Objetivo: ...
Tipo de archivo fuente (PDF/TXT/CSV): ...
Ruta a archivos: ...
Nombre del proyecto: ...
```

### Ejemplo: Ejecución con Config Existente

```bash
$ python scripts/objetivo_generator.py

🚀 Iniciando generador de objetivos...
✅ Configuración del proyecto detectada:
   Proyecto: pro01
   Tipo: PDF

# El script solo pide:
# ✓ Objetivo (validado con LLM)
# ✓ Ruta (sugiere default, puedes aceptar o cambiar)
# ✓ Nombre y tipo: Autocompletados
```

## 🔀 Cambiar de Proveedor LLM

Para cambiar de Google a OpenAI (o viceversa):

1. Edita `scripts/.env`
2. Cambia `PROVEEDOR=google` a `PROVEEDOR=openai`
3. Asegúrate de tener la API key correspondiente configurada
4. Ejecuta el script normalmente

**No requiere cambios en el código.**

## ⚙️ Opciones de Configuración

### Variables de Entorno (scripts/.env)

| Variable | Descripción | Default |
|----------|-------------|---------|
| `PROVEEDOR` | Proveedor LLM (`google` o `openai`) | `google` |
| `GOOGLE_API_KEY` | API key de Google Gemini | - |
| `LLM_MODEL_GOOGLE` | Modelo de Gemini | `gemini-2.0-flash-exp` |
| `OPENAI_API_KEY` | API key de OpenAI | - |
| `LLM_MODEL` | Modelo de OpenAI | `gpt-4-turbo` |

## 🐛 Solución de Problemas

### Error: "No se pudo importar google.genai"

```bash
# Desinstala la librería antigua si existe
pip uninstall google-generativeai

# Instala la NUEVA librería
pip install google-genai
```

### Error: "GOOGLE_API_KEY no encontrada"

1. Verifica que existe el archivo `scripts/.env`
2. Asegúrate de que contiene `GOOGLE_API_KEY=tu-api-key`
3. La API key debe ser válida (obtener en https://ai.google.dev)

### Error: "La ruta no existe"

El script te preguntará si deseas crear la ruta automáticamente.

## 📌 Siguientes Pasos

Después de ejecutar este script:

1. **Para proyectos TEXTO (PDF/TXT)**:
   ```bash
   # Ejecutar desde Claude Code:
   @ontologia_txt
   ```

2. **Para proyectos CSV**:
   ```bash
   # Ejecutar desde Claude Code:
   @ontologia_csv
   ```

## 📄 Licencia

Generado por el Sistema de Agentes Claude Code para construcción de grafos de conocimiento.

---

**Fecha de creación**: 2025-12-26
**Versión**: 1.0
**Autor**: Agente `objetivo` del Sistema Claude Code
