# OBJETIVO TÉCNICO VALIDADO

**Fecha:** 2025-12-26

**Objetivo del Usuario:**
Construir un grafo de conocimiento que integre normativas y prestaciones de PAMI, permitiendo identificar qué normativas regulan cada tipo de prestación, detectar normativas contradictorias que regulan la misma prestación, e identificar prestaciones que carecen de normativa vigente.

**Dominio:**
healthcare

**Entidades Clave Identificadas:**
- Normativa: Resoluciones, disposiciones y otras normas PAMI que regulan prestaciones
- Prestación: Servicios, prótesis, medicamentos y otros beneficios cubiertos por PAMI
- Vigencia: Períodos temporales de validez de las normativas

**Consultas Esperadas (Ejemplos):**
1. ¿Qué prestaciones tienen normativas inconsistentes?
2. ¿Qué normativas regulan la prestación X?
3. ¿Hay normativas contradictorias sobre la prestación Y?
4. ¿Qué prestaciones no tienen normativa vigente actualmente?

**Validación:**
- ✓ Específico: Define claramente el dominio (PAMI), las entidades clave (normativas y prestaciones) y el problema específico a resolver (detección de inconsistencias normativas)
- ✓ Accionable: Permite traducirse a consultas Cypher concretas para detectar conflictos entre normativas, prestaciones sin regulación y normativas contradictorias
- ✓ Alcance definido: Se limita al contexto de normativas PAMI y sus prestaciones, con foco en análisis de inconsistencias y conflictos normativos

**Rules as Tests:**
Desactivado

---
*Este archivo será utilizado como entrada por el siguiente agente: Agente de Diseño de Schema*
