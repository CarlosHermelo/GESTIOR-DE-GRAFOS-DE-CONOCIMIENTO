#!/usr/bin/env python3
"""
ontologia_builder.py - Diseñador Evolutivo de Schemas para Grafos de Conocimiento

Versión: 2.2 (Métricas de Tokens + Visualización Mermaid)
Lógica: 
1. Carga Masiva de Contexto (Google Gemini 1.5)
2. Diseño Orientado a Objetivos
3. Validación por Estrés Interactiva
4. Refactorización Consolidada
"""

import os
import sys
import json
import re
import time
import warnings
from pathlib import Path
from typing import Dict, List, Optional, Any
from dotenv import load_dotenv

# Suprimir advertencias de deprecación de Google Generative AI
warnings.filterwarnings("ignore", category=FutureWarning)
warnings.filterwarnings("ignore", category=UserWarning)

# Configuración de paths
SCRIPT_DIR = Path(__file__).parent.resolve()
PROJECT_ROOT = SCRIPT_DIR.parent
RESULTADOS_DIR = PROJECT_ROOT / "resultados"
CONTEXTO_DIR = PROJECT_ROOT / "contexto_dominio"

# Cargar variables de entorno
load_dotenv(SCRIPT_DIR / ".env")

class OntologiaBuilder:
    def __init__(self):
        """Inicializa el builder con configuración estricta para Google."""
        self.proveedor = os.getenv("PROVEEDOR", "").lower()
        
        # Validación Estricta de Proveedor
        if self.proveedor != "google":
            print(f"⚠️  ADVERTENCIA: PROVEEDOR es '{self.proveedor}'.")
            print("   Para la funcionalidad de Contexto Masivo, este script REQUIERE 'google'.")
            print("   Se forzará el uso de Google si está disponible la API Key.")
        
        import google.generativeai as genai
        self.api_key = os.getenv("GOOGLE_API_KEY")
        if not self.api_key:
            raise ValueError("❌ ERROR CRÍTICO: Falta GOOGLE_API_KEY en .env. Es obligatoria.")
        
        # Selección Estricta de Modelo
        self.model_name = os.getenv("LLM_MODEL_GOOGLE")
        if not self.model_name:
            raise ValueError("❌ ERROR CRÍTICO: Falta LLM_MODEL_GOOGLE en .env. No se permite hardcoding.")
            
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel(self.model_name)
        self.sdk = genai
        
        # Estado
        self.objetivo = {}
        self.archivos_pdf = []
        self.archivos_txt = []
        self.mapa_conceptual = {}
        self.schema = {}
        self.reporte_fallos = []
        
        # Métricas
        self.total_tokens = 0
        self.last_tokens = 0

    def explicar_cerebro(self):
        """Imprime la explicación didáctica de la lógica del agente."""
        print("\n" + "="*80)
        print("🧠  CEREBRO DEL AGENTE: Lógica de Construcción y Validación")
        print("="*80)
        print("1. INPUT:      Lee 'resultados/objetivo_validado.md' para obtener el OBJETIVO y las")
        print("               PREGUNTAS DE COMPETENCIA.")
        print("2. ALCANCE:    Define qué debe responder el modelo basándose estrictamente en esas preguntas.")
        print(f"3. FUENTE:     Lee TODOS los archivos y los carga masivamente en Google (Modelo: {self.model_name}).")
        print("4. DISEÑO:     Cruza (Objetivo + Preguntas + Documentos) para extraer Nodos, Relaciones")
        print("               y Propiedades esenciales.")
        print("5. SIMULACIÓN: Carga en el LLM: [PDF Real + Schema Diseñado + Pregunta].")
        print("               Le pide 'imaginar' que tiene la BD Neo4j y validar si puede responder.")
        print("6. VEREDICTO:  El LLM evalúa si falta información (ej. 'Falta relación entre A y B').")
        print("7. AJUSTE:     Si detecta fallos, el agente REFACTORIZA el schema automáticamente.")
        print("="*80 + "\n")
        time.sleep(3)

    def cargar_objetivo(self):
        objetivo_path = RESULTADOS_DIR / "objetivo_validado.md"
        if not objetivo_path.exists():
            raise FileNotFoundError(f"No se encontró {objetivo_path}")

        with open(objetivo_path, 'r', encoding='utf-8') as f:
            contenido = f.read()

        self.objetivo = {
            'proyecto': self._extraer_campo(contenido, r'\*\*Proyecto:\*\* (.+)'),
            'dominio': self._extraer_campo(contenido, r'\*\*Dominio:\*\*\s+(\w+)'),
            'objetivo_usuario': self._extraer_campo(contenido, r'\*\*Objetivo del Usuario:\*\*\s+(.+?)(?:\n\n|\*\*)', True),
            'preguntas_competencia': self._extraer_lista(contenido, r'\*\*Consultas Esperadas \(Preguntas de Competencia\):\*\*\s+((?:\d+\..+\n?)+)', True),
            'entidades_clave': self._extraer_lista(contenido, r'\*\*Entidades Clave Identificadas:\*\*\s+((?:- .+\n?)+)')
        }
        print(f"✓ Objetivo cargado: {self.objetivo['proyecto']}")
        print(f"  - {len(self.objetivo['preguntas_competencia'])} preguntas de competencia detectadas.")

    def _extraer_campo(self, texto, patron, multiline=False):
        match = re.search(patron, texto, re.DOTALL if multiline else 0)
        return match.group(1).strip() if match else "No encontrado"

    def _extraer_lista(self, texto, patron, numbered=False):
        match = re.search(patron, texto)
        if not match: return []
        items = re.findall(r'\d+\.\s*(.+)' if numbered else r'-\s*(.+)', match.group(1))
        return [i.strip() for i in items]

    def escanear_archivos(self):
        self.archivos_pdf = list(CONTEXTO_DIR.glob("*.pdf"))
        self.archivos_txt = list(CONTEXTO_DIR.glob("*.txt"))
        total = len(self.archivos_pdf) + len(self.archivos_txt)
        if total == 0:
            raise FileNotFoundError(f"No hay archivos en {CONTEXTO_DIR}")
        print(f"✓ Archivos encontrados: {len(self.archivos_pdf)} PDFs, {len(self.archivos_txt)} TXTs")

    def _llamar_llm(self, prompt: str, archivo_path: Optional[Path] = None) -> str:
        """Maneja la llamada al LLM soportando PDFs y TXTs y contando tokens."""
        try:
            response = None
            if archivo_path:
                print(f"    📤 Subiendo contexto: {archivo_path.name}...")
                
                if archivo_path.suffix.lower() == '.pdf':
                    uploaded = self.sdk.upload_file(path=str(archivo_path))
                    response = self.model.generate_content([prompt, uploaded])
                    uploaded.delete()
                
                elif archivo_path.suffix.lower() == '.txt':
                    with open(archivo_path, 'r', encoding='utf-8') as f:
                        contenido_txt = f.read()
                    full_prompt = f"{prompt}\n\nCONTEXTO DEL ARCHIVO {archivo_path.name}:\n{contenido_txt}"
                    response = self.model.generate_content(full_prompt)
            else:
                response = self.model.generate_content(prompt)
            
            # Captura de tokens
            if response and hasattr(response, 'usage_metadata'):
                self.last_tokens = response.usage_metadata.total_token_count
                self.total_tokens += self.last_tokens
            else:
                self.last_tokens = 0
                
            return response.text if response else "{}"
            
        except Exception as e:
            print(f"    ❌ Error LLM: {e}")
            return "{}"

    def analizar_documentos(self):
        print("\n📄 Analizando documentos (Extracción de Conceptos)...")
        prompt_base = f"""
        ACTÚA COMO: Ingeniero de Conocimiento Experto.
        OBJETIVO: {self.objetivo['objetivo_usuario']}
        ENTIDADES CLAVE: {', '.join(self.objetivo['entidades_clave'])}
        
        TAREA: Analiza el documento completo y extrae una ontología conceptual.
        1. Identifica conceptos que sean relevantes para el objetivo.
        2. Identifica relaciones semánticas entre ellos.
        
        RESPONDE SOLO JSON con este formato:
        {{
            "conceptos": [{{"nombre": "Concepto", "descripcion": "..."}}],
            "relaciones": [{{"origen": "ConceptoA", "relacion": "VERBO", "destino": "ConceptoB"}}]
        }}
        """
        
        todos_archivos = self.archivos_pdf + self.archivos_txt
        
        for archivo in todos_archivos:
            print(f"  👉 Procesando {archivo.name}...")
            resp = self._llamar_llm(prompt_base, archivo)
            self._procesar_respuesta_json(resp, archivo.name)

    def _procesar_respuesta_json(self, texto_resp, fuente):
        try:
            json_match = re.search(r'\{.*\}', texto_resp, re.DOTALL)
            if json_match:
                data = json.loads(json_match.group(0))
                self._consolidar(data, fuente)
            else:
                print("    ⚠️ No se encontró JSON válido en la respuesta.")
        except json.JSONDecodeError:
            print("    ⚠️ Error decodificando JSON.")

    def _consolidar(self, analisis, fuente):
        if not self.mapa_conceptual: 
            self.mapa_conceptual = {'conceptos': [], 'relaciones': [], 'fuentes': []}
        
        nombres_existentes = {c['nombre'].lower() for c in self.mapa_conceptual['conceptos'] if isinstance(c, dict) and 'nombre' in c}
        
        for c in analisis.get('conceptos', []):
            if not isinstance(c, dict) or 'nombre' not in c: continue
            if c['nombre'].lower() not in nombres_existentes:
                c['fuente_origen'] = fuente
                self.mapa_conceptual['conceptos'].append(c)
                nombres_existentes.add(c['nombre'].lower())
        
        for r in analisis.get('relaciones', []):
            if not isinstance(r, dict): continue
            r['fuente_origen'] = fuente
            self.mapa_conceptual['relaciones'].append(r)
            
        if fuente not in self.mapa_conceptual['fuentes']: 
            self.mapa_conceptual['fuentes'].append(fuente)

    def disenar_schema(self):
        print("\n🏗️  Diseñando Schema Neo4j Profesional...")
        prompt = f"""
        ACTÚA COMO: Arquitecto de Grafos Neo4j Senior.
        INPUT: Mapa Conceptual consolidado: {json.dumps(self.mapa_conceptual)}
        OBJETIVO: {self.objetivo['objetivo_usuario']}
        
        TAREA: Diseña un Schema de Grafo completo y profesional.
        
        REQUISITOS DE SALIDA (JSON):
        Responde SOLO un JSON con esta estructura exacta:
        {{
            "resumen_ejecutivo": {{
                "nodos_core": ["Nombre - Descripción breve"],
                "relaciones_core": ["TIPO: (Origen) -> (Destino) - Descripción"]
            }},
            "diagrama_ascii": "String con diagrama visual ASCII complejo (cajas y flechas)",
            "nodos_detallados": [
                {{
                    "label": "NombreNodo",
                    "descripcion": "Descripción semántica",
                    "regla_identidad": "Explicación clave compuesta",
                    "propiedades_identidad": [{{"nombre": "p", "tipo": "String", "obligatoria": true, "ejemplo": "v"}}],
                    "propiedades_descriptivas": [{{"nombre": "p", "tipo": "String", "obligatoria": false, "indexada": true, "ejemplo": "v"}}],
                    "propiedades_sistema": [{{"nombre": "schema_version", "tipo": "String"}}],
                    "ejemplo_instancia_json": {{...}},
                    "constraints_cypher": "CREATE CONSTRAINT ...",
                    "indices_cypher": "CREATE INDEX ..."
                }}
            ],
            "relaciones_detalladas": [
                {{
                    "tipo": "RELACION",
                    "origen": "NodoA",
                    "destino": "NodoB",
                    "descripcion": "...",
                    "propiedades": [{{"nombre": "p", "tipo": "String"}}],
                    "ejemplo_cypher": "(:NodoA)-[:REL]->(:NodoB)"
                }}
            ],
            "reglas_validacion": ["Regla 1", "Regla 2"],
            "patrones_consulta": [
                {{"titulo": "¿Pregunta?", "cypher": "MATCH ..."}}
            ]
        }}
        
        REGLAS DE DISEÑO:
        1. Genericidad: Usa nombres en Español.
        2. Trazabilidad: INCLUYE OBLIGATORIAMENTE nodo ':Evidencia' y relación ':RESPALDA'.
        3. Identidad: Define claves compuestas robustas.
        """
        resp = self._llamar_llm(prompt)
        json_match = re.search(r'\{.*\}', resp, re.DOTALL)
        if json_match:
            self.schema = json.loads(json_match.group(0))
            print("✓ Schema profesional generado.")
        else:
            print("❌ Error generando schema inicial.")

    def validar_bucle_estres(self):
        print("\n" + "="*60)
        print("⚡ BUCLE DE ESTRÉS INTERACTIVO")
        print("="*60)
        
        if input("¿Deseas iniciar la validación interactiva? (s/n): ").lower() != 's':
            print("⏩ Saltando validación. Se guardará el schema actual.")
            return

        if not self.archivos_pdf:
            print("⚠️ Se requiere al menos un PDF para la validación. Saltando.")
            return

        pdf_ref = self.archivos_pdf[0]
        print(f"📄 Documento de Referencia: {pdf_ref.name}")
        
        preguntas = self.objetivo['preguntas_competencia']
        self.reporte_fallos = []
        
        import textwrap
        while True:
            print("\n" + "-"*60)
            print("MENU DE VALIDACIÓN:")
            for i, p in enumerate(preguntas):
                wrapped_text = textwrap.fill(p, width=80, initial_indent=f"  {i+1}. ", subsequent_indent="     ")
                print(wrapped_text)
            print("  N. ✍️  Escribir PREGUNTA NUEVA")
            print("  F. 🏁 FINALIZAR y Refactorizar")
            print("-" * 60)
            
            opcion = input("Selecciona una opción: ").strip().upper()
            
            if opcion == 'F':
                break
            
            pregunta_seleccionada = ""
            if opcion == 'N':
                pregunta_seleccionada = input("Escribe tu pregunta: ").strip()
            elif opcion.isdigit():
                idx = int(opcion) - 1
                if 0 <= idx < len(preguntas):
                    pregunta_seleccionada = preguntas[idx]
                else:
                    print("❌ Opción inválida.")
                    continue
            else:
                print("❌ Opción inválida.")
                continue
                
            if not pregunta_seleccionada: continue

            print(f"\n🔍 Validando: '{pregunta_seleccionada}'")
            self._ejecutar_validacion_puntual(pregunta_seleccionada, pdf_ref)

    def _ejecutar_validacion_puntual(self, pregunta, pdf_ref):
        prompt_val = f"""
        ACTÚA COMO: QA Tester de Grafos.
        CONTEXTO: Tienes el documento adjunto.
        SCHEMA PROPUESTO: {json.dumps(self.schema)}
        PREGUNTA A RESPONDER: "{pregunta}"
        
        TAREA: Simula si es posible responder esta pregunta usando SOLO datos estructurados bajo ese Schema.
        
        RESPONDE SOLO JSON:
        {{
            "cobertura": (0-10),
            "fallos_detectados": ["Falta la propiedad X", "Falta relación Y"],
            "razonamiento": "Explicación breve"
        }}
        """
        
        try:
            resp = self._llamar_llm(prompt_val, pdf_ref)
            val = json.loads(re.search(r'\{.*\}', resp, re.DOTALL).group(0))
            score = val.get('cobertura', 0)
            
            bar = "█" * score + "░" * (10 - score)
            print(f"   [{bar}] Cobertura: {score}/10")
            print(f"   🎫 Tokens usados: {self.last_tokens}")
            
            if score < 9 or val.get('fallos_detectados'):
                print(f"   ⚠️ Fallos: {', '.join(val.get('fallos_detectados', []))}")
                self.reporte_fallos.append({
                    "pregunta": pregunta,
                    "fallos": val.get('fallos_detectados', []),
                    "score": score
                })
            else:
                print("   ✅ OK")
        except Exception as e:
            print(f"   ❌ Error validando: {e}")

    def refactorizacion_consolidada(self):
        if not self.reporte_fallos:
            print("\n✨ El schema pasó todas las pruebas con éxito. No se requiere refactorización.")
            return

        print("\n" + "-"*60)
        print(f"🛠️  REFACTORIZACIÓN CONSOLIDADA REQUERIDA")
        print(f"    Se detectaron problemas en {len(self.reporte_fallos)} preguntas.")
        print("-"*60)
        
        if input("¿Deseas aplicar una REFACTORIZACIÓN CONSOLIDADA ahora? (s/n): ").lower() != 's':
            return

        print("\n🧠 Generando Schema v2.0 (Corrigiendo todos los fallos)...")
        
        fallos_txt = json.dumps(self.reporte_fallos, indent=2)
        prompt_refactor = f"""
        ACTÚA COMO: Arquitecto de Datos Senior.
        TAREA: Refactorizar el Schema de Neo4j para resolver TODOS los fallos detectados.
        
        SCHEMA ACTUAL: {json.dumps(self.schema)}
        
        LISTA DE FALLOS A CORREGIR:
        {fallos_txt}
        
        INSTRUCCIONES:
        1. Mantén la estructura JSON completa y detallada (resumen, diagrama, nodos ricos, etc.).
        2. Agrega/Modifica lo necesario para cubrir los huecos.
        
        RESPONDE SOLO EL JSON DEL SCHEMA COMPLETO ACTUALIZADO.
        """
        
        resp = self._llamar_llm(prompt_refactor)
        try:
            nuevo_schema = json.loads(re.search(r'\{.*\}', resp, re.DOTALL).group(0))
            self.schema = nuevo_schema
            print("✅ Schema actualizado y robustecido exitosamente.")
        except Exception as e:
            print(f"❌ Error en refactorización: {e}")

    def guardar_resultados(self):
        print("\n💾 Guardando resultados...")
        
        path_json = RESULTADOS_DIR / "schema_ontologia_validado.json"
        with open(path_json, 'w', encoding='utf-8') as f:
            json.dump(self.schema, f, indent=2, ensure_ascii=False)
        
        path_md = RESULTADOS_DIR / "schema_diseñado.md"
        with open(path_md, 'w', encoding='utf-8') as f:
            # Encabezado
            f.write(f"# SCHEMA DE GRAFO DE CONOCIMIENTO\n\n")
            f.write(f"**Fecha:** {time.strftime('%Y-%m-%d')}\n")
            f.write(f"**Dominio:** {self.objetivo.get('dominio')}\n")
            f.write("**Versión del Schema:** 1.0\n\n")
            f.write("---\n\n")
            
            # 1. Schema Simplificado
            f.write("## 1. SCHEMA SIMPLIFICADO (Vista Ejecutiva)\n\n")
            
            f.write("### Nodos Core:\n")
            for n in self.schema.get('resumen_ejecutivo', {}).get('nodos_core', []):
                f.write(f"- {n}\n")
            f.write("\n")
            
            f.write("### Relaciones Core:\n")
            for r in self.schema.get('resumen_ejecutivo', {}).get('relaciones_core', []):
                f.write(f"- {r}\n")
            f.write("\n")
            
            f.write("### Diagrama Visual:\n")
            f.write("```\n")
            f.write(self.schema.get('diagrama_ascii', 'No disponible.'))
            f.write("\n```\n\n")
            f.write("---\n\n")
            
            # 2. Nodos Detallados
            f.write("## 2. NODOS DETALLADOS\n\n")
            for n in self.schema.get('nodos_detallados', []):
                label = n.get('label', 'SinLabel')
                f.write(f"### Nodo: (:{label})\n")
                f.write(f"**Descripción:** {n.get('descripcion')}\n\n")
                
                f.write(f"**Regla de Identidad (Clave Compuesta):**\n")
                f.write(f"- {n.get('regla_identidad')}\n\n")
                
                f.write("**Propiedades:**\n\n")
                
                if n.get('propiedades_identidad'):
                    f.write("*Propiedades de Identidad:*\n")
                    for p in n['propiedades_identidad']:
                        self._escribir_prop_rica(f, p)
                
                if n.get('propiedades_descriptivas'):
                    f.write("\n*Propiedades Descriptivas:*\n")
                    for p in n['propiedades_descriptivas']:
                        self._escribir_prop_rica(f, p)
                        
                if n.get('propiedades_sistema'):
                    f.write("\n*Propiedades de Sistema:*\n")
                    for p in n['propiedades_sistema']:
                        f.write(f"- `{p['nombre']}`: {p['tipo']}\n")

                f.write(f"\n**Ejemplo de Instancia:**\n")
                f.write("```json\n")
                f.write(json.dumps(n.get('ejemplo_instancia_json', {}), indent=2, ensure_ascii=False))
                f.write("\n```\n\n")
                
                if n.get('constraints_cypher'):
                    f.write("**Constraints:**\n```cypher\n")
                    f.write(n['constraints_cypher'])
                    f.write("\n```\n\n")
                    
                if n.get('indices_cypher'):
                    f.write("**Índices:**\n```cypher\n")
                    f.write(n['indices_cypher'])
                    f.write("\n```\n\n")
                    
                f.write("---\n\n")
            
            # 3. Relaciones Detalladas
            f.write("## 3. RELACIONES DETALLADAS\n\n")
            for r in self.schema.get('relaciones_detalladas', []):
                f.write(f"### Relación: [:{r.get('tipo')}]\n")
                f.write(f"**Conecta:** (:{r.get('origen')}) → (:{r.get('destino')})\n")
                f.write(f"**Descripción:** {r.get('descripcion')}\n\n")
                
                if r.get('propiedades'):
                    f.write("**Propiedades de la Relación:**\n")
                    for p in r['propiedades']:
                        f.write(f"- `{p['nombre']}`: {p['tipo']}\n")
                    f.write("\n")
                
                f.write("**Ejemplo:**\n```cypher\n")
                f.write(r.get('ejemplo_cypher', ''))
                f.write("\n```\n\n")
                f.write("---\n\n")

            # 4. Reglas y Consultas
            f.write("## 4. REGLAS Y CONSULTAS\n\n")
            f.write("**Reglas de Validación:**\n")
            for regla in self.schema.get('reglas_validacion', []):
                f.write(f"- {regla}\n")
            f.write("\n")
            
            f.write("**Patrones de Consulta:**\n\n")
            for q in self.schema.get('patrones_consulta', []):
                f.write(f"**{q.get('titulo')}**\n")
                f.write("```cypher\n")
                f.write(q.get('cypher'))
                f.write("\n```\n\n")

            # 5. Historial
            if self.reporte_fallos:
                f.write("## 5. HISTORIAL DE REFACTORIZACIÓN\n")
                for fallo in self.reporte_fallos:
                    f.write(f"- **Pregunta:** {fallo['pregunta']}\n")
                    f.write(f"  - Fallos: {', '.join(fallo['fallos'])}\n")

        print(f"✓ Archivo generado: {path_md.resolve()}")
        print(f"📊 Tokens Totales Usados: {self.total_tokens}")

    def _escribir_prop_rica(self, f, p):
        nombre = p.get('nombre', 'unnamed')
        f.write(f"- `{nombre}`\n")
        f.write(f"  - Tipo: {p.get('tipo', 'String')}\n")
        if 'parte_identidad' in p:
            f.write(f"  - Parte de identidad: {'SÍ' if p.get('parte_identidad') else 'NO'}\n")
        if 'obligatoria' in p:
            f.write(f"  - Obligatoria: {'SÍ' if p.get('obligatoria') else 'NO'}\n")
        if 'indexada' in p:
            f.write(f"  - Indexada: {'SÍ' if p.get('indexada') else 'NO'}\n")
        if p.get('ejemplo'):
            f.write(f"  - Ejemplo: \"{p['ejemplo']}\"\n")
        if p.get('valores_permitidos'):
            f.write(f"  - Valores permitidos: {json.dumps(p['valores_permitidos'], ensure_ascii=False)}\n")

    def detectar_trabajo_previo(self) -> bool:
        path_json = RESULTADOS_DIR / "schema_ontologia_validado.json"
        if path_json.exists():
            print("\n" + "!"*60)
            print(f"⚠️  SE ENCONTRÓ UN SCHEMA PREVIO: {path_json.name}")
            print("!"*60)
            if input("¿Deseas RETOMAR este schema y saltar al Bucle de Estrés? (s/n): ").lower() == 's':
                try:
                    with open(path_json, 'r', encoding='utf-8') as f:
                        self.schema = json.load(f)
                    print("✅ Schema previo cargado en memoria.")
                    return True
                except Exception as e:
                    print(f"❌ Error cargando schema previo: {e}. Se iniciará desde cero.")
        return False

    def run(self):
        try:
            self.explicar_cerebro()
            self.cargar_objetivo()
            self.escanear_archivos()
            
            # Lógica de Retoma
            saltar_diseno = self.detectar_trabajo_previo()
            
            if not saltar_diseno:
                self.analizar_documentos()
                self.disenar_schema()
            else:
                print("\n⏩ Saltando fases de Análisis y Diseño Inicial...")
            
            self.validar_bucle_estres()
            self.refactorizacion_consolidada()
            self.guardar_resultados()
            print("\n[SUCCESS] Proceso completado exitosamente.")
        except Exception as e:
            print(f"\n[ERROR] {e}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    OntologiaBuilder().run()
