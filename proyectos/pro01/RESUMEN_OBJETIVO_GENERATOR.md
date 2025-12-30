# Resumen: Script Objetivo Generator

## Archivos Generados

### 1. `scripts/objetivo_generator.py`
**Ubicación:** `C:\Users\u14527001\downloads\gestor_de_grafos\proyectos\pro01\scripts\objetivo_generator.py`

**Descripción:** Script Python interactivo que captura y valida objetivos de grafos de conocimiento usando LLM.

**Características principales:**
- Validación iterativa con Google Gemini o OpenAI
- Versionado automático de objetivos
- Captura de parámetros técnicos
- Actualización de estado del proyecto
- Soporte multi-proveedor (Google/OpenAI)

### 2. `README_OBJETIVO.md`
**Ubicación:** `C:\Users\u14527001\downloads\gestor_de_grafos\proyectos\pro01\README_OBJETIVO.md`

**Descripción:** Documentación completa del script con ejemplos de uso.

**Contiene:**
- Instrucciones de instalación
- Guía paso a paso
- Ejemplos de uso
- Criterios de validación
- Troubleshooting

### 3. `scripts/requirements_objetivo.txt`
**Ubicación:** `C:\Users\u14527001\downloads\gestor_de_grafos\proyectos\pro01\scripts\requirements_objetivo.txt`

**Descripción:** Lista de dependencias Python.

### 4. `scripts/instalar_dependencias.bat`
**Ubicación:** `C:\Users\u14527001\downloads\gestor_de_grafos\proyectos\pro01\scripts\instalar_dependencias.bat`

**Descripción:** Script de Windows para instalar dependencias automáticamente.

### 5. `scripts/.env` (actualizado)
**Ubicación:** `C:\Users\u14527001\downloads\gestor_de_grafos\proyectos\pro01\scripts\.env`

**Descripción:** Archivo de configuración actualizado con variables de proveedor LLM.

**Variables agregadas:**
- `PROVEEDOR=google`
- `LLM_MODEL_GOOGLE=gemini-2.0-flash-exp`

---

## Instalación Rápida

### Opción 1: Usando el script batch (Recomendado para Windows)

```bash
cd C:\Users\u14527001\downloads\gestor_de_grafos\proyectos\pro01\scripts
instalar_dependencias.bat
```

### Opción 2: Instalación manual

```bash
cd C:\Users\u14527001\downloads\gestor_de_grafos\proyectos\pro01
pip install -r scripts/requirements_objetivo.txt
```

---

## Configuración

Edita `scripts/.env` y asegúrate de tener:

```bash
# Proveedor de LLM: 'google' o 'openai'
PROVEEDOR=google

# API Key de Google (si usas Google)
GOOGLE_API_KEY=AIzaSyD-xTXVcWF1ERAyzvRP_kMdUq8pAQ_lSsc

# Modelo de Google (opcional)
LLM_MODEL_GOOGLE=gemini-2.0-flash-exp
```

**NOTA:** El archivo `.env` ya está configurado con estos valores.

---

## Ejecución

Desde el directorio del proyecto:

```bash
cd C:\Users\u14527001\downloads\gestor_de_grafos\proyectos\pro01
python scripts/objetivo_generator.py
```

---

## Flujo del Script

```
┌─────────────────────────────────────┐
│ 1. CAPTURA DE OBJETIVO              │
│    - Usuario describe el objetivo   │
│    - LLM valida especificidad       │
│    - Itera hasta ser válido         │
└──────────────┬──────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│ 2. PREGUNTAS DE COMPETENCIA         │
│    - LLM sugiere preguntas          │
│    - Usuario puede agregar más      │
└──────────────┬──────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│ 3. PARÁMETROS TÉCNICOS              │
│    - Tipo de fuente (PDF/TXT/CSV)   │
│    - Ruta de archivos               │
│    - Nombre del proyecto            │
└──────────────┬──────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│ 4. GENERACIÓN DE ARCHIVOS           │
│    - objetivo_validado.md           │
│    - estado_proyecto.json           │
│    - Versionado automático          │
└─────────────────────────────────────┘
```

---

## Salidas Generadas

Después de ejecutar el script, se crearán:

### `resultados/objetivo_validado.md`
Contiene:
- Objetivo refinado
- Dominio identificado (healthcare/legal/commercial/general)
- Tipo de fuente (PDF/TXT/CSV)
- Entidades clave
- Preguntas de competencia
- Validación del LLM

### `datos/estado_proyecto.json`
Rastrea:
- Fase actual del proyecto
- Objetivo y parámetros
- Historial de fases completadas
- Proveedor LLM usado
- Timestamps

---

## Versionado Automático

Si ya existe un objetivo previo:

1. El script detecta el archivo existente
2. Pregunta si deseas modificarlo
3. Guarda el anterior con timestamp: `objetivo_validado_YYYYMMDD_HHMMSS.md`
4. Crea el nuevo `objetivo_validado.md`

**Ejemplo de historial:**
```
resultados/
├── objetivo_validado.md                     (versión actual)
├── objetivo_validado_20251226_143000.md    (1ra modificación)
└── objetivo_validado_20251225_091234.md    (versión original)
```

---

## Criterios de Validación

El LLM valida según 3 criterios:

### ✓ ESPECIFICIDAD
¿El objetivo es claro o vago?

**Ejemplo vago:** "Arreglar problemas del producto"
**Ejemplo específico:** "Identificar causas de fallas de manufactura en reseñas"

### ✓ ACCIONABILIDAD
¿Permite consultas concretas?

**Ejemplo vago:** "Construir algo útil"
**Ejemplo accionable:** "Consultar proveedores autorizados por normativa"

### ✓ ALCANCE
¿Define dominio y entidades?

**Ejemplo vago:** "Analizar todo lo que tengo"
**Ejemplo con alcance:** "Integrar normativas PAMI, prótesis y proveedores"

---

## Próximos Pasos

Una vez ejecutado el script:

1. Verifica los archivos generados en `resultados/` y `datos/`
2. Continúa con el siguiente agente:
   - `@ontologia_txt` (para proyectos PDF/TXT)
   - `@ontologia_csv` (para proyectos CSV)

---

## Soporte para Múltiples Proveedores

### Usar Google Gemini (configuración actual)
```bash
PROVEEDOR=google
GOOGLE_API_KEY=tu-api-key
LLM_MODEL_GOOGLE=gemini-2.0-flash-exp
```

### Cambiar a OpenAI
```bash
PROVEEDOR=openai
OPENAI_API_KEY=tu-api-key
LLM_MODEL=gpt-4-turbo
```

El script detecta automáticamente el proveedor configurado.

---

## Troubleshooting

### Error: "ModuleNotFoundError: No module named 'google.generativeai'"

**Solución:**
```bash
pip install google-generativeai
```

O ejecuta:
```bash
scripts\instalar_dependencias.bat
```

### Error: "GOOGLE_API_KEY no encontrada en .env"

**Solución:**
Verifica que `scripts/.env` contenga:
```bash
GOOGLE_API_KEY=tu-api-key-aqui
```

### Error de codificación en Windows

Si ves errores de Unicode, asegúrate de ejecutar el script desde:
- PowerShell (recomendado)
- CMD con `chcp 65001` (para UTF-8)

---

## Estructura de Archivos

```
proyectos/pro01/
├── scripts/
│   ├── .env                              ← Configuración (actualizado)
│   ├── objetivo_generator.py             ← Script principal (NUEVO)
│   ├── requirements_objetivo.txt         ← Dependencias (NUEVO)
│   └── instalar_dependencias.bat         ← Instalador Windows (NUEVO)
├── resultados/
│   └── (archivos generados por el script)
├── datos/
│   └── (archivos de estado)
├── README_OBJETIVO.md                    ← Documentación completa (NUEVO)
└── RESUMEN_OBJETIVO_GENERATOR.md         ← Este archivo (NUEVO)
```

---

## Notas Finales

1. **Script listo para usar:** Ya está configurado para usar Google Gemini
2. **Versionado incluido:** No perderás objetivos anteriores
3. **Validación automática:** El LLM rechazará objetivos vagos
4. **Multi-proveedor:** Cambia entre Google y OpenAI editando solo el .env
5. **Documentado:** README completo con ejemplos y troubleshooting

---

**Generado:** 2025-12-26
**Versión:** 1.0
**Proyecto:** pro01
