# 🧠 NL2SQL – Capa de Inteligencia

Esta carpeta contiene la **lógica central** del sistema **NL2SQL**.  
Aquí se define cómo el sistema **entiende la base de datos** para poder traducir preguntas en lenguaje natural a consultas SQL válidas.

> ⚠️ **Nota importante**  
> Esta carpeta **NO contiene UI** ni conexión directa con Streamlit.  
> Todo lo que hay aquí está pensado para ser usado por un **modelo de lenguaje (LLM)** o por **lógica de validación automática**.

---

## 🎯 Objetivo de esta capa

Responder de forma estructurada a las siguientes preguntas:

1. ¿Qué tablas existen?
2. ¿Qué columnas tiene cada tabla y qué significan?
3. ¿Cómo se relacionan las tablas entre sí?
4. ¿Cómo se le explica todo esto a un modelo de lenguaje?

---

## 🧱 Estructura de la carpeta

```text
nl/
├── schema.py              # Inspección técnica de la base de datos
├── schema_to_text.py      # Conversión del esquema a texto semántico
├── relations.py           # Definición explícita de relaciones entre tablas
├── relations_to_text.py   # Conversión de relaciones a texto natural
└── README.md              # Documentación de esta capa
```

---

## 1️⃣ `schema.py` – Esquema técnico

### 🛠️ Qué hace

Extrae el esquema real de la base de datos usando `information_schema` y lo devuelve en una estructura Python.

### ❓ Por qué existe

Un sistema **NL2SQL no puede asumir nada** sobre la base de datos.  
Debe conocer explícitamente:

- Qué tablas existen
- Qué columnas tienen
- Qué tipos de datos usan

### 📤 Output

```python
{
  "Partidos": {
    "idPartido": "integer",
    "FechaPartido": "date",
    "GolesLocal": "integer"
  },
  ...
}
```

Este formato es:

- Fácil de serializar
- Fácil de usar en prompts
- Independiente del motor SQL

---

## 2️⃣ `schema_to_text.py` – Esquema semántico

### 🛠️ Qué hace

Convierte el esquema técnico en **texto explicativo**, entendible por un LLM.

### ❓ Por qué existe

Los modelos de lenguaje **razonan sobre texto**, no sobre diccionarios ni SQL.  
Aquí se añade **semántica humana** a columnas técnicas.

### ✍️ Ejemplo

```text
Table Partidos:
- GolesLocal (integer): number of goals scored by the home team
```

### 📝 Nota importante

Las descripciones:

- Están en **inglés** (mejor razonamiento del modelo)
- Describen el **significado real**, no la implementación técnica

---

## 3️⃣ `relations.py` – Relaciones estructuradas

### 🛠️ Qué hace

Define explícitamente cómo se conectan las tablas entre sí.

### ❓ Por qué existe

Sin relaciones explícitas, el modelo:

- Inventa `JOIN`s
- Mezcla columnas incorrectas
- Genera SQL inválido

Las relaciones se definen de forma **semántica**, no como claves foráneas SQL.

### 📄 Formato

```python
{
  "from_table": "Partidos",
  "from_column": "idEquipoLocal",
  "to_table": "Equipos",
  "to_column": "idEquipo",
  "description": "each match has one home team identified by this column"
}
```

---

## 4️⃣ `relations_to_text.py` – Relaciones en lenguaje natural

### 🛠️ Qué hace

Convierte las relaciones estructuradas en **frases completas**, listas para ser usadas en un prompt NL2SQL.

### ❓ Por qué existe

Los LLM entienden mejor:

- Frases declarativas
- Patrones repetidos
- Lenguaje explícito

### ✍️ Ejemplo

```text
Table Partidos is related to table Equipos through column Partidos.idEquipoLocal,
which references Equipos.idEquipo. This means that each match has one home team.
```

---

## 🔁 Flujo completo de información

```text
PostgreSQL
   ↓
information_schema
   ↓
schema.py
   ↓
schema_to_text.py
   ↓
relations.py
   ↓
relations_to_text.py
   ↓
PROMPT NL2SQL
```

Este flujo separa claramente:

- Datos
- Significado
- Relaciones
- Razonamiento

---

## 🚧 Qué **NO** hace esta carpeta (a propósito)

- ❌ No ejecuta SQL
- ❌ No genera consultas
- ❌ No contiene UI
- ❌ No llama a ningún LLM

Todo eso pertenece a **otras capas del sistema**.

---

## 🧠 Filosofía de diseño

- Todo conocimiento implícito se hace **explícito**
- Nada se deja a la “intuición” del modelo
- El LLM es un **razonador**, no una fuente de verdad

Este enfoque reduce **errores**, **alucinaciones** y **SQL incorrecto**.

---

## 5️⃣ `prompt_builder.py` – Construcción del prompt NL2SQL

### 🛠️ Qué hace

Construye el **prompt completo** que se envía al modelo de lenguaje para generar SQL a partir de una pregunta en lenguaje natural.

El prompt incluye:

- Rol e instrucciones del modelo
- Esquema de la base de datos en texto
- Relaciones entre tablas en texto
- Reglas explícitas de generación de SQL
- La pregunta del usuario

### ❓ Por qué existe

Un modelo de lenguaje **no conoce la base de datos** ni puede asumir nada sobre ella.  
Todo el conocimiento necesario para razonar correctamente debe estar en el prompt.

Este archivo centraliza y estandariza ese contexto.

### 🧠 Idea clave

> El modelo **no aprende la base de datos**.  
> El modelo **razona sobre la base de datos que se le describe en cada prompt**.

Esto permite:

- Cambiar de base de datos sin entrenar modelos
- Mantener trazabilidad y control
- Evitar alucinaciones estructurales

---

## 6️⃣ `sql_validator.py` – Validación estática de SQL

### 🛠️ Qué hace

Analiza una consulta SQL generada automáticamente **antes de ejecutarla**, y valida que sea:

- Segura
- Coherente con el esquema
- Coherente con las relaciones definidas

> ⚠️ **Importante**  
> Este módulo **no ejecuta SQL**, solo lo inspecciona.

---

### 🔒 Reglas de seguridad implementadas

#### 1️⃣ Solo se permite `SELECT`

Se bloquean explícitamente:

- `INSERT`
- `UPDATE`
- `DELETE`
- `DROP`
- `ALTER`
- `TRUNCATE`

Esto protege la base de datos frente a errores o alucinaciones del modelo.

---

### 🗂️ Validación de tablas

- Solo se permiten tablas existentes en el esquema
- Las tablas se extraen **únicamente de los contextos `FROM` y `JOIN`**
- Las columnas del `SELECT` **no se interpretan como tablas**

Esto evita confundir `Tabla.Columna` con nombres de tabla.

---

### 🔗 Validación de JOINs

- Se extraen las comparaciones `A.col = B.col`
- Se validan contra las relaciones definidas en `relations.py`
- Un JOIN solo es válido si existe una relación explícita entre esas tablas y columnas

Ejemplos:

- ❌ `Partidos JOIN Jugadores` (sin relación directa)
- ✅ `Partidos JOIN Equipos` (relación definida)

---

### 📐 Validación de columnas

- Todas las columnas deben existir en su tabla correspondiente
- Se validan columnas en:
  - `SELECT`
  - `WHERE`
  - `JOIN`
  - Funciones (`SUM(tabla.columna)`, etc.)
- No se permiten columnas sin prefijo (`tabla.columna` obligatorio)

Esto evita ambigüedades y errores silenciosos.

---

### 🔤 Soporte completo de aliases

El validador soporta SQL realista con aliases:

```sql
SELECT p.GolesLocal
FROM Partidos p
JOIN Equipos e ON p.idEquipoLocal = e.idEquipo;
```

Para ello:

- Se construye dinámicamente un mapa de aliases a partir del SQL
- Las referencias `alias.columna` se resuelven a `tabla_real.columna`
- La validación siempre se hace contra el esquema real

#### Reglas adicionales de aliases

- Un alias solo puede apuntar a **una tabla**
- Un alias **no puede coincidir** con el nombre de una tabla existente
- Se detectan aliases ambiguos o reutilizados

Esto evita errores típicos generados por modelos de lenguaje.

---

## 🔁 Flujo completo NL2SQL (estado actual)

```text
Pregunta en lenguaje natural
   ↓
prompt_builder.py
   ↓
LLM (genera SQL)
   ↓
sql_validator.py
   ├── Validación SELECT-only
   ├── Validación de tablas
   ├── Validación de aliases
   ├── Validación de JOINs
   └── Validación de columnas
   ↓
(SQL seguro y coherente)
```

---

## 🧠 Filosofía de esta validación

- El modelo puede equivocarse
- La base de datos **no debe pagar ese error**
- Todo SQL generado debe pasar por una **capa defensiva**

Este enfoque convierte un sistema **NL2SQL** en un sistema **robusto y reutilizable**, no en una simple demo con LLM.

---

## 7️⃣ Reglas avanzadas de SQL soportadas

Esta capa implementa un **subconjunto estricto y controlado de SQL**, diseñado específicamente para **NL2SQL seguro**.

---

### 🚫 `SELECT *` bloqueado

Se rechaza cualquier consulta que contenga `SELECT *`.

El modelo debe **especificar explícitamente las columnas**.

**Motivos:**

- Evita ambigüedad
- Facilita validación semántica
- Reduce riesgo de fugas de datos
- Obliga al modelo a razonar sobre el esquema

---

### 📊 Agregaciones soportadas

Se soportan explícitamente las siguientes funciones:

- `COUNT(*)`
- `COUNT(columna)`
- `SUM(columna)`
- `AVG(columna)`
- `MIN(columna)`
- `MAX(columna)`

Se permiten **agregaciones puras (sin `GROUP BY`)**.

Consultas válidas:

```sql
SELECT COUNT(*) FROM Partidos;
SELECT SUM(Partidos.GolesLocal) FROM Partidos;
```

**Regla aplicada:**

- Si el `SELECT` contiene **solo funciones agregadas**, `GROUP BY` **NO es obligatorio**.

---

### 📐 Reglas completas de `GROUP BY`

Se aplican las reglas SQL estándar:

- Si hay columnas **no agregadas** en el `SELECT`, **deben aparecer en `GROUP BY`**
- Si hay agregaciones + columnas libres **sin `GROUP BY`** → ❌ consulta inválida
- Si el `GROUP BY` es incompleto → ❌ consulta inválida

Ejemplo inválido:

```sql
SELECT Equipos.idEquipo, Partidos.GolesLocal, COUNT(*)
FROM Partidos
JOIN Equipos ON Partidos.idEquipoLocal = Equipos.idEquipo
GROUP BY Equipos.idEquipo;
```

---

### 🔤 Consistencia estricta de aliases

Si una tabla tiene alias en la consulta:

```sql
FROM Equipos e
```

👉 **Debe usarse el alias en TODAS las referencias** (`SELECT`, `GROUP BY`, `JOIN`, etc.).

Ejemplo inválido:

```sql
GROUP BY Equipos.idEquipo;
```

Ejemplo válido:

```sql
GROUP BY e.idEquipo;
```

**Motivos:**

- Evita ambigüedad en queries complejas
- Facilita generación consistente por parte del LLM
- Reduce errores en self-joins y múltiples joins

---

### 🚫 Subqueries bloqueadas (v1)

Se bloquea cualquier consulta que contenga `SELECT` anidados:

- `IN (SELECT …)`
- `EXISTS (SELECT …)`
- Subqueries en `FROM`
- Subqueries correladas

Ejemplo bloqueado:

```sql
SELECT *
FROM Partidos
WHERE idEquipo IN (
    SELECT idEquipo FROM Equipos
);
```

**Motivos:**

- Complejidad semántica elevada
- Difícil validación estática
- Los `JOIN`s cubren el **90% de los casos iniciales**

---

## 8️⃣ `orchestrator.py` – Orquestación del flujo NL2SQL

### 🛠️ Qué hace

Define el **flujo oficial** del sistema NL2SQL, coordinando:

- Construcción del prompt
- Llamada al modelo (placeholder)
- Validación del SQL generado

Esta función es el **punto de entrada lógico** del sistema.

---

### 🔁 Flujo interno

```text
Pregunta (lenguaje natural)
   ↓
prompt_builder.py
   ↓
LLM (placeholder)
   ↓
sql_validator.py
   ↓
SQL válido o errores estructurados
```

---

### 🧠 Principios de diseño

- No depende de UI
- No ejecuta SQL
- No depende del proveedor de LLM

Facilita:

- Testing
- Logging
- Cambios de modelo
- Evolución del sistema

---

## 🧱 Estructura final de la carpeta `nl/`

```text
nl/
├── schema.py
├── schema_to_text.py
├── relations.py
├── relations_to_text.py
├── prompt_builder.py
├── sql_validator.py
├── orchestrator.py
└── README.md
```

---

## 🔁 Flujo NL2SQL completo (pre-modelo)

```text
Usuario
   ↓
Pregunta en lenguaje natural
   ↓
orchestrator.process_question()
   ↓
Prompt NL2SQL
   ↓
LLM (mañana)
   ↓
SQL generado
   ↓
Validación semántica y estructural
   ↓
(SQL seguro)
```

---

## 🚧 Qué **NO** hace aún esta capa

- ❌ No ejecuta SQL
- ❌ No maneja resultados
- ❌ No optimiza queries
- ❌ No soporta subqueries
- ❌ No soporta `HAVING` ni `GROUP BY` posicional

Todo esto se considera **extensión futura**, no parte del core.

---

## 🧠 Filosofía final de la capa NL2SQL

- El modelo **no es una fuente de verdad**
- El modelo razona, pero el **sistema verifica**
- Toda ambigüedad se elimina **antes de ejecutar SQL**
- La base de datos **siempre está protegida**

