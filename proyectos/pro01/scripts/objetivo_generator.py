#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de Generación y Validación de Objetivos para Grafos de Conocimiento

Genera objetivos validados con LLM (Google Gemini o OpenAI) para proyectos de grafos.
Incluye validación iterativa, captura de parámetros técnicos y versionado automático.

Uso:
    python scripts/objetivo_generator.py

Requiere:
    - pip install python-dotenv google-genai openai
    - Archivo scripts/.env con configuración de API

Autor: Sistema de Agentes Claude Code
Fecha: 2025-12-26
"""

import os
import json
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

# Cargar variables de entorno desde scripts/.env
env_path = os.path.join(os.path.dirname(__file__), '.env')
load_dotenv(env_path)

# Leer configuración del proveedor
PROVEEDOR = os.getenv('PROVEEDOR', 'google').lower()  # 'google' o 'openai'

# Configurar cliente según proveedor
if PROVEEDOR == 'google':
    # IMPORTANTE: Usar la NUEVA librería google-genai (diciembre 2025)
    try:
        from google import genai
    except ImportError:
        print("❌ Error: No se pudo importar google.genai")
        print("   Instala la NUEVA librería: pip install google-genai")
        print("   NO uses google-generativeai (obsoleta)")
        exit(1)

    GOOGLE_API_KEY = os.getenv('GOOGLE_API_KEY')
    LLM_MODEL_GOOGLE = os.getenv('LLM_MODEL_GOOGLE', 'gemini-2.0-flash-exp')

    if not GOOGLE_API_KEY:
        raise ValueError("❌ GOOGLE_API_KEY no encontrada en scripts/.env")

    # Cliente de la nueva API
    client = genai.Client(api_key=GOOGLE_API_KEY)
    print(f"✓ Usando Google Gemini: {LLM_MODEL_GOOGLE}")

elif PROVEEDOR == 'openai':
    try:
        from openai import OpenAI
    except ImportError:
        print("❌ Error: No se pudo importar openai")
        print("   Instala: pip install openai")
        exit(1)

    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
    LLM_MODEL = os.getenv('LLM_MODEL', 'gpt-4-turbo')

    if not OPENAI_API_KEY:
        raise ValueError("❌ OPENAI_API_KEY no encontrada en scripts/.env")

    client = OpenAI(api_key=OPENAI_API_KEY)
    print(f"✓ Usando OpenAI: {LLM_MODEL}")

else:
    raise ValueError(f"❌ PROVEEDOR inválido: {PROVEEDOR}. Debe ser 'google' o 'openai'")


def leer_contexto_proyecto():
    """
    Lee el archivo de configuración centralizado del proyecto.
    Retorna información pre-existente para evitar preguntas redundantes.

    Returns:
        dict: Contexto del proyecto o None si no existe
    """
    # Ruta relativa desde scripts/ hacia datos/config/proyecto.json
    config_path = Path(__file__).parent.parent.parent / "datos" / "config" / "proyecto.json"

    if not config_path.exists():
        print("ℹ️  No se encontró configuración previa del proyecto")
        return None

    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)

        # Buscar el proyecto activo (el primero o el que está en fase actual)
        if 'proyectos' in config and len(config['proyectos']) > 0:
            proyecto = config['proyectos'][0]  # Tomar el primer proyecto

            # Extraer información relevante
            contexto = {
                "nombre_proyecto": proyecto.get("nombre"),
                "tipo_fuente": proyecto.get("tipo_texto", proyecto.get("tipo")),
                "ruta_fuente": None,  # Se pedirá al usuario
                "proyecto_existente": True,
                "objetivo_previo": proyecto.get("objetivo")
            }

            print("✅ Configuración del proyecto detectada:")
            print(f"   Proyecto: {contexto['nombre_proyecto']}")
            print(f"   Tipo: {contexto['tipo_fuente']}")
            if contexto.get('objetivo_previo'):
                print(f"   Objetivo previo: {contexto['objetivo_previo'][:80]}...")
            print()

            return contexto
        else:
            print("ℹ️  No se encontraron proyectos en la configuración")
            return None

    except Exception as e:
        print(f"⚠️  Error al leer configuración: {e}")
        return None


def validar_objetivo_con_llm(objetivo: str, preguntas_usuario: list = None) -> dict:
    """
    Usa el LLM configurado (Google o OpenAI) para validar la calidad del objetivo.

    Args:
        objetivo: El objetivo del grafo a validar
        preguntas_usuario: Lista opcional de preguntas que debe responder el grafo

    Returns:
        dict: {
            "es_valido": bool,
            "razon": str,
            "sugerencias": [str],
            "preguntas_esperadas": [str],
            "entidades_potenciales": [str],
            "dominio_inferido": str
        }
    """
    prompt = f"""Evalúa este objetivo para un grafo de conocimiento:

**Objetivo:** {objetivo}

{f"**Preguntas que debe responder el grafo:** {', '.join(preguntas_usuario)}" if preguntas_usuario else ""}

Evalúa según estos criterios:
1. ESPECIFICIDAD: ¿Es suficientemente específico o muy genérico?
2. ACCIONABILIDAD: ¿Permite traducirse a consultas concretas?
3. ALCANCE: ¿Define claramente el dominio y entidades?

Responde SOLO con un JSON válido (sin markdown, sin bloques de código):
{{
    "es_valido": true o false,
    "razon": "explicación de por qué es válido o no",
    "sugerencias": ["mejora 1", "mejora 2"],
    "preguntas_esperadas": ["¿pregunta 1?", "¿pregunta 2?", "¿pregunta 3?"],
    "entidades_potenciales": ["Entidad1", "Entidad2", "Entidad3"],
    "dominio_inferido": "healthcare o legal o commercial o general"
}}
"""

    try:
        # Llamar al LLM según el proveedor
        if PROVEEDOR == 'google':
            # Usar la NUEVA API de google-genai
            response = client.models.generate_content(
                model=LLM_MODEL_GOOGLE,
                contents=prompt
            )
            texto = response.text.strip()
        elif PROVEEDOR == 'openai':
            response = client.chat.completions.create(
                model=LLM_MODEL,
                messages=[
                    {"role": "system", "content": "Eres un experto en diseño de grafos de conocimiento. Respondes solo con JSON válido."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3
            )
            texto = response.choices[0].message.content.strip()

        # Parsear JSON de la respuesta
        # Remover bloques de código markdown si existen
        if "```json" in texto:
            texto = texto.split("```json")[1].split("```")[0].strip()
        elif "```" in texto:
            texto = texto.split("```")[1].split("```")[0].strip()

        return json.loads(texto)

    except json.JSONDecodeError as e:
        print(f"⚠️  Error al parsear respuesta del LLM: {e}")
        print(f"   Respuesta recibida: {texto[:200]}...")
        return {
            "es_valido": False,
            "razon": "Error al procesar la validación del LLM",
            "sugerencias": ["Intenta reformular el objetivo con más detalle"],
            "preguntas_esperadas": [],
            "entidades_potenciales": [],
            "dominio_inferido": "general"
        }
    except Exception as e:
        print(f"❌ Error al validar con LLM: {e}")
        return {
            "es_valido": False,
            "razon": f"Error de conexión con el LLM: {str(e)}",
            "sugerencias": ["Verifica tu conexión y credenciales de API"],
            "preguntas_esperadas": [],
            "entidades_potenciales": [],
            "dominio_inferido": "general"
        }


def capturar_objetivo_validado():
    """
    Interactúa con el usuario hasta obtener un objetivo válido.

    Returns:
        dict: Datos del objetivo validado o None si falló
    """
    print("=" * 70)
    print("DEFINICIÓN DE OBJETIVO PARA GRAFO DE CONOCIMIENTO")
    print("=" * 70)
    print()

    intentos = 0
    max_intentos = 5

    while intentos < max_intentos:
        print("\nDescribe el objetivo de tu grafo de conocimiento:")
        print("(Sé específico: ¿qué quieres analizar? ¿qué preguntas debe responder?)")
        print()
        objetivo = input("Objetivo: ").strip()

        if not objetivo:
            print("❌ El objetivo no puede estar vacío.")
            continue

        modelo_actual = LLM_MODEL_GOOGLE if PROVEEDOR == 'google' else LLM_MODEL
        print(f"\n🤖 Validando con {PROVEEDOR.upper()} ({modelo_actual})...")
        validacion = validar_objetivo_con_llm(objetivo)

        if validacion["es_valido"]:
            print("✅ Objetivo validado correctamente\n")

            # Mostrar preguntas sugeridas por el LLM
            print("📋 Preguntas que el grafo podría responder:")
            for i, pregunta in enumerate(validacion["preguntas_esperadas"], 1):
                print(f"   {i}. {pregunta}")
            print()

            # Permitir al usuario agregar/modificar preguntas
            print("¿Deseas agregar o modificar estas preguntas? (s/n): ", end="")
            modificar = input().strip().lower()

            preguntas_finales = validacion["preguntas_esperadas"].copy()

            if modificar == 's':
                print("\nIngresa preguntas adicionales (una por línea, línea vacía para terminar):")
                while True:
                    pregunta = input("  - ").strip()
                    if not pregunta:
                        break
                    preguntas_finales.append(pregunta)

            return {
                "objetivo": objetivo,
                "dominio": validacion["dominio_inferido"],
                "entidades": validacion["entidades_potenciales"],
                "preguntas": preguntas_finales,
                "validacion": validacion
            }
        else:
            print(f"❌ {validacion['razon']}\n")
            print("💡 Sugerencias:")
            for sug in validacion["sugerencias"]:
                print(f"   - {sug}")
            print()
            intentos += 1

    print(f"\n⚠️  Máximo de intentos alcanzado ({max_intentos}). Abortando.")
    return None


def capturar_parametros_tecnicos(contexto=None):
    """
    Captura tipo de archivo y rutas con validación.
    Si hay contexto previo, autocompleta información.

    Args:
        contexto: Diccionario con información del proyecto (opcional)

    Returns:
        dict: Parámetros técnicos capturados
    """
    print("\n" + "=" * 70)
    print("CONFIGURACIÓN TÉCNICA")
    print("=" * 70)

    # Tipo de archivo - Usar contexto si existe
    if contexto and contexto.get("tipo_fuente"):
        tipo_fuente = contexto["tipo_fuente"].upper()
        print(f"\n✓ Tipo de fuente (desde configuración): {tipo_fuente}")
    else:
        tipo_fuente = ""
        while tipo_fuente not in ["PDF", "TXT", "CSV"]:
            tipo_fuente = input("\nTipo de archivo fuente (PDF/TXT/CSV): ").strip().upper()
            if tipo_fuente not in ["PDF", "TXT", "CSV"]:
                print("❌ Tipo inválido. Debe ser PDF, TXT o CSV.")

    # Ruta de archivos - Siempre preguntar (puede haber cambiado)
    ruta_fuente = None
    while not ruta_fuente:
        ruta_default = f"./fuente/{tipo_fuente.lower()}/"
        print(f"\nRuta a archivos {tipo_fuente} (default: {ruta_default}): ", end="")
        ruta_input = input().strip()

        if not ruta_input:
            ruta_fuente = ruta_default
        else:
            ruta_fuente = ruta_input

        # Validar que la ruta existe
        if os.path.exists(ruta_fuente):
            print(f"✅ Ruta válida: {ruta_fuente}")
        else:
            print(f"⚠️  La ruta '{ruta_fuente}' no existe.")
            crear = input("¿Deseas crearla? (s/n): ").strip().lower()
            if crear == 's':
                try:
                    os.makedirs(ruta_fuente, exist_ok=True)
                    print(f"✅ Directorio creado: {ruta_fuente}")
                except Exception as e:
                    print(f"❌ Error al crear directorio: {e}")
                    ruta_fuente = None
            else:
                ruta_fuente = None

    # Nombre del proyecto - Usar contexto si existe
    if contexto and contexto.get("nombre_proyecto"):
        nombre_proyecto = contexto["nombre_proyecto"]
        print(f"\n✓ Nombre del proyecto (desde configuración): {nombre_proyecto}")
    else:
        nombre_proyecto = input("\nNombre del proyecto (opcional, Enter para omitir): ").strip()
        if not nombre_proyecto:
            nombre_proyecto = f"proyecto_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            print(f"✓ Nombre generado automáticamente: {nombre_proyecto}")

    return {
        "tipo_fuente": tipo_fuente,
        "ruta_fuente": ruta_fuente,
        "nombre_proyecto": nombre_proyecto
    }


def versionar_objetivo_anterior():
    """
    Si existe objetivo_validado.md, lo renombra con timestamp antes de crear uno nuevo.
    Esto permite modificar objetivos sin perder el historial.

    Returns:
        str: Nombre del archivo versionado o None
    """
    objetivo_actual = Path(__file__).parent.parent / "resultados" / "objetivo_validado.md"

    if objetivo_actual.exists():
        # Generar nombre con timestamp
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        objetivo_anterior = objetivo_actual.parent / f"objetivo_validado_{timestamp}.md"

        # Renombrar
        objetivo_actual.rename(objetivo_anterior)
        print(f"📦 Objetivo anterior guardado como: {objetivo_anterior.name}")

        return str(objetivo_anterior)

    return None


def generar_objetivo_validado_md(datos_objetivo, datos_tecnicos):
    """
    Genera el archivo resultados/objetivo_validado.md
    Si ya existe, versiona el anterior antes de crear el nuevo.

    Args:
        datos_objetivo: Diccionario con información del objetivo
        datos_tecnicos: Diccionario con parámetros técnicos
    """
    resultados_dir = Path(__file__).parent.parent / "resultados"
    resultados_dir.mkdir(exist_ok=True)

    # Versionar objetivo anterior si existe
    objetivo_anterior = versionar_objetivo_anterior()

    contenido = f"""# OBJETIVO TÉCNICO VALIDADO

**Fecha:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

**Proyecto:** {datos_tecnicos['nombre_proyecto']}

**Objetivo del Usuario:**
{datos_objetivo['objetivo']}

**Dominio:**
{datos_objetivo['dominio']}

**Tipo de Fuente:**
{datos_tecnicos['tipo_fuente']}

**Ruta de Archivos:**
{datos_tecnicos['ruta_fuente']}

**Entidades Clave Identificadas:**
"""

    for entidad in datos_objetivo['entidades']:
        contenido += f"- {entidad}\n"

    contenido += f"""
**Consultas Esperadas (Preguntas de Competencia):**
"""

    for i, pregunta in enumerate(datos_objetivo['preguntas'], 1):
        contenido += f"{i}. {pregunta}\n"

    modelo_usado = LLM_MODEL_GOOGLE if PROVEEDOR == 'google' else LLM_MODEL

    contenido += f"""
**Validación:**
- ✓ Específico: Objetivo validado por {PROVEEDOR.upper()} ({modelo_usado})
- ✓ Accionable: Preguntas de competencia definidas
- ✓ Alcance definido: Dominio y entidades identificadas

---
*Generado automáticamente por objetivo_generator.py*
*Proveedor: {PROVEEDOR.upper()}*
*Modelo: {modelo_usado}*
"""

    archivo_salida = resultados_dir / "objetivo_validado.md"
    with open(archivo_salida, "w", encoding="utf-8") as f:
        f.write(contenido)

    print(f"\n✅ Archivo generado: {archivo_salida}")

    if objetivo_anterior:
        print(f"ℹ️  Versión anterior preservada: {Path(objetivo_anterior).name}")


def actualizar_estado_proyecto(datos_objetivo, datos_tecnicos, objetivo_anterior=None):
    """
    Actualiza datos/estado_proyecto.json con el progreso.
    Registra si es un objetivo nuevo o una modificación.

    Args:
        datos_objetivo: Diccionario con información del objetivo
        datos_tecnicos: Diccionario con parámetros técnicos
        objetivo_anterior: Ruta del objetivo versionado (opcional)
    """
    datos_dir = Path(__file__).parent.parent / "datos"
    datos_dir.mkdir(exist_ok=True)

    # Cargar estado existente si existe
    estado_path = datos_dir / "estado_proyecto.json"
    es_modificacion = False

    if estado_path.exists():
        with open(estado_path, "r", encoding="utf-8") as f:
            estado = json.load(f)
        es_modificacion = any(f['fase'] == 'objetivo' for f in estado.get('fases_completadas', []))
    else:
        estado = {
            "fases_completadas": []
        }

    # Actualizar con nueva información
    estado.update({
        "nombre_proyecto": datos_tecnicos['nombre_proyecto'],
        "tipo_proyecto": datos_tecnicos['tipo_fuente'],
        "dominio": datos_objetivo['dominio'],
        "fase_actual": "objetivo_definido",
        "objetivo": {
            "descripcion": datos_objetivo['objetivo'],
            "entidades": datos_objetivo['entidades'],
            "preguntas": datos_objetivo['preguntas']
        },
        "ruta_fuente": datos_tecnicos['ruta_fuente'],
        "ultima_actualizacion": datetime.now().isoformat()
    })

    # Registrar la acción (nuevo o modificado)
    modelo_usado = LLM_MODEL_GOOGLE if PROVEEDOR == 'google' else LLM_MODEL

    fase_objetivo = {
        "fase": "objetivo",
        "fecha": datetime.now().isoformat(),
        "output": "resultados/objetivo_validado.md",
        "proveedor": PROVEEDOR,
        "modelo_usado": modelo_usado,
        "accion": "modificado" if es_modificacion else "creado"
    }

    if objetivo_anterior:
        fase_objetivo["version_anterior"] = objetivo_anterior

    # Agregar o actualizar la fase
    if es_modificacion:
        # Actualizar la entrada existente
        for i, fase in enumerate(estado['fases_completadas']):
            if fase['fase'] == 'objetivo':
                estado['fases_completadas'][i] = fase_objetivo
                break
    else:
        # Agregar nueva entrada
        estado['fases_completadas'].append(fase_objetivo)

    # Guardar
    with open(estado_path, "w", encoding="utf-8") as f:
        json.dump(estado, f, indent=2, ensure_ascii=False)

    if es_modificacion:
        print(f"✅ Estado del proyecto actualizado (objetivo modificado): {estado_path}")
    else:
        print(f"✅ Estado del proyecto creado: {estado_path}")


def main():
    """
    Flujo principal del script con soporte para context-aware.
    """
    print("\n🚀 Iniciando generador de objetivos para grafos de conocimiento\n")

    # FASE 0: Leer contexto del proyecto si existe
    contexto = leer_contexto_proyecto()

    # Verificar si existe un objetivo previo
    objetivo_previo_path = Path(__file__).parent.parent / "resultados" / "objetivo_validado.md"
    objetivo_previo_existe = objetivo_previo_path.exists()

    if objetivo_previo_existe:
        print("⚠️  ATENCIÓN: Ya existe un objetivo definido para este proyecto.")
        print("   Si continúas, el objetivo anterior será preservado con timestamp.\n")

    # Fase 1: Capturar y validar objetivo
    datos_objetivo = capturar_objetivo_validado()
    if not datos_objetivo:
        print("\n❌ No se pudo validar el objetivo. Saliendo.")
        return

    # Fase 2: Capturar parámetros técnicos (pasando contexto)
    datos_tecnicos = capturar_parametros_tecnicos(contexto)

    # Fase 3: Generar archivo de salida (versiona automáticamente si existe)
    generar_objetivo_validado_md(datos_objetivo, datos_tecnicos)

    # Fase 4: Actualizar estado del proyecto
    objetivo_anterior = None
    if objetivo_previo_existe:
        # El nombre del archivo versionado se generó con timestamp actual
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        objetivo_anterior = f"resultados/objetivo_validado_{timestamp}.md"

    actualizar_estado_proyecto(datos_objetivo, datos_tecnicos, objetivo_anterior)

    # Resumen final
    print("\n" + "=" * 70)
    if objetivo_previo_existe:
        print("✅ OBJETIVO MODIFICADO EXITOSAMENTE")
    else:
        print("✅ OBJETIVO DEFINIDO EXITOSAMENTE")
    print("=" * 70)
    print(f"\nProyecto: {datos_tecnicos['nombre_proyecto']}")
    print(f"Dominio: {datos_objetivo['dominio']}")
    print(f"Tipo: {datos_tecnicos['tipo_fuente']}")
    print(f"\nArchivos generados:")
    print(f"  - resultados/objetivo_validado.md")
    print(f"  - datos/estado_proyecto.json")
    print(f"\n📌 Siguiente paso: Ejecutar el agente de ontología")
    print(f"   @ontologia_txt (para proyectos PDF/TXT)")
    print(f"   @ontologia_csv (para proyectos CSV)")
    print()


if __name__ == "__main__":
    main()
