# SCHEMA FINAL - pro01

## 1. Visualización del Modelo (Mermaid)
```mermaid
graph TD
    Normativa((:Normativa))
    Estructura((:Estructura))
    UnidadOrganizativa((:UnidadOrganizativa))
    Responsabilidad((:Responsabilidad))
    Accion((:Accion))
    Prestacion((:Prestacion))
    Requisito((:Requisito))
    Afiliado((:Afiliado))
    Prestador((:Prestador))
    Vigencia((:Vigencia))
    Carencia((:Carencia))
    Evidencia((:Evidencia))
    Parametro((:Parametro))
    ContenidoClausula((:ContenidoClausula))
    Normativa -- APRUEBA --> Estructura
    Normativa -- DEROGA --> Normativa
    Normativa -- SE_BASA_EN --> Normativa
    Normativa -- CITA_A --> Normativa
    Normativa -- REGULA --> Prestacion
    Normativa -- MODIFICA --> Prestacion
    Normativa -- ESTABLECE --> Requisito
    Normativa -- SUJETA_A --> Vigencia
    Normativa -- EMITIDA_POR --> UnidadOrganizativa
    Normativa -- DEFINE_ACCION --> Accion
    Normativa -- CONTIENE --> ContenidoClausula
    Normativa -- CONFLICTO_CON --> Normativa
    Estructura -- DEFINE --> Responsabilidad
    UnidadOrganizativa -- ASIGNADA_A --> Responsabilidad
    UnidadOrganizativa -- SUPERVISA --> UnidadOrganizativa
    UnidadOrganizativa -- EJECUTA --> Accion
    UnidadOrganizativa -- GESTIONA --> Prestacion
    UnidadOrganizativa -- ATIENDE --> Afiliado
    Accion -- VALIDA --> Requisito
    Prestacion -- ESTABLECE --> Carencia
    Prestacion -- SUJETA_A --> Vigencia
    Prestacion -- TIENE_PARAMETRO --> Parametro
    Prestador -- SUMINISTRA --> Prestacion
    Requisito -- APLICA_A --> Prestacion
    Evidencia -- RESPALDA --> Normativa
    Evidencia -- RESPALDA --> Prestacion
    ContenidoClausula -- ESPECIFICA --> Parametro
    ContenidoClausula -- REFIERE_A --> Prestacion
    ContenidoClausula -- CONFLICTO_CON --> ContenidoClausula
```

## 2. Resumen Ejecutivo
- **Dominio:** healthcare
- **Nodos:** 14
- **Relaciones:** 29

## 3. Definición de Nodos
### `:Normativa`
- **Clave:** `id_normativa`
- **Propiedades:** `id_normativa` (String), `nombre` (String), `tipo_norma` (String), `descripcion` (String), `fecha_emision` (Date), `estado` (String), `area_tematica` (String), `ambito` (String), `es_principal` (Boolean)

### `:Estructura`
- **Clave:** `id_estructura`
- **Propiedades:** `id_estructura` (String), `nombre` (String)

### `:UnidadOrganizativa`
- **Clave:** `nombre`
- **Propiedades:** `nombre` (String), `nivel` (String), `tipo` (String)

### `:Responsabilidad`
- **Clave:** `descripcion`
- **Propiedades:** `descripcion` (String)

### `:Accion`
- **Clave:** `descripcion`
- **Propiedades:** `descripcion` (String), `categoria` (String)

### `:Prestacion`
- **Clave:** `codigo_prestacion`
- **Propiedades:** `codigo_prestacion` (String), `nombre` (String), `tipo` (String), `version` (String)

### `:Requisito`
- **Clave:** `descripcion`
- **Propiedades:** `descripcion` (String)

### `:Afiliado`
- **Clave:** `categoria`
- **Propiedades:** `categoria` (String)

### `:Prestador`
- **Clave:** `cuit`
- **Propiedades:** `nombre_fantasia` (String), `cuit` (String)

### `:Vigencia`
- **Clave:** `fecha_inicio`
- **Propiedades:** `fecha_inicio` (Date), `fecha_fin` (Date)

### `:Carencia`
- **Clave:** `tipo`
- **Propiedades:** `tipo` (String), `dias` (Integer)

### `:Evidencia`
- **Clave:** `hash_documento`
- **Propiedades:** `archivo_fuente` (String), `hash_documento` (String), `pagina` (Integer)

### `:Parametro`
- **Clave:** `nombre`
- **Propiedades:** `nombre` (String), `valor` (String), `unidad_medida` (String)

### `:ContenidoClausula`
- **Clave:** `id_clausula`
- **Propiedades:** `id_clausula` (String), `texto_original` (String), `orden` (Integer), `estado_legal` (String)

## 4. Definición de Relaciones
- `(:Normativa) -[:APRUEBA]-> (:Estructura)`
- `(:Normativa) -[:DEROGA]-> (:Normativa)`
- `(:Normativa) -[:SE_BASA_EN]-> (:Normativa)`
- `(:Normativa) -[:CITA_A]-> (:Normativa)`
- `(:Normativa) -[:REGULA]-> (:Prestacion)`
- `(:Normativa) -[:MODIFICA]-> (:Prestacion)`
- `(:Normativa) -[:ESTABLECE]-> (:Requisito)`
- `(:Normativa) -[:SUJETA_A]-> (:Vigencia)`
- `(:Normativa) -[:EMITIDA_POR]-> (:UnidadOrganizativa)`
- `(:Normativa) -[:DEFINE_ACCION]-> (:Accion)`
- `(:Normativa) -[:CONTIENE]-> (:ContenidoClausula)`
- `(:Normativa) -[:CONFLICTO_CON]-> (:Normativa)`
- `(:Estructura) -[:DEFINE]-> (:Responsabilidad)`
- `(:UnidadOrganizativa) -[:ASIGNADA_A]-> (:Responsabilidad)`
- `(:UnidadOrganizativa) -[:SUPERVISA]-> (:UnidadOrganizativa)`
- `(:UnidadOrganizativa) -[:EJECUTA]-> (:Accion)`
- `(:UnidadOrganizativa) -[:GESTIONA]-> (:Prestacion)`
- `(:UnidadOrganizativa) -[:ATIENDE]-> (:Afiliado)`
- `(:Accion) -[:VALIDA]-> (:Requisito)`
- `(:Prestacion) -[:ESTABLECE]-> (:Carencia)`
- `(:Prestacion) -[:SUJETA_A]-> (:Vigencia)`
- `(:Prestacion) -[:TIENE_PARAMETRO]-> (:Parametro)`
- `(:Prestador) -[:SUMINISTRA]-> (:Prestacion)`
- `(:Requisito) -[:APLICA_A]-> (:Prestacion)`
- `(:Evidencia) -[:RESPALDA]-> (:Normativa)`
- `(:Evidencia) -[:RESPALDA]-> (:Prestacion)`
- `(:ContenidoClausula) -[:ESPECIFICA]-> (:Parametro)`
- `(:ContenidoClausula) -[:REFIERE_A]-> (:Prestacion)`
- `(:ContenidoClausula) -[:CONFLICTO_CON]-> (:ContenidoClausula)`

## 5. Historial de Refactorización
- **Pregunta:** Que articulos entran en conflicto con las resoluciones principales
  - Fallos: Falta una relación de tipo 'CONFLICTO_CON' o 'INCOMPATIBLE_CON' entre nodos de Normativa o ContenidoClausula, Falta una propiedad en el nodo 'Normativa' para identificar jerarquía o importancia (ej. 'es_principal: Boolean'), La relación 'DEROGA' indica una resolución de conflicto previa, no permite detectar conflictos activos o contradicciones no resueltas, No existe una propiedad de 'estado_legal' en 'ContenidoClausula' para marcar artículos observados o en disputa
