[English](README.md) | [한국어](README.ko.md) | [中文](README.zh.md) | [日本語](README.ja.md) | Español

# vibe-sunsang (바선생)

<p align="center">
  <img src="assets/vibe-sunsang-hero-01.png" alt="vibe-sunsang" width="320">
</p>

> **Un agente mentor de IA que convierte tu historial de conversaciones de Claude Code en un motor de crecimiento.**

vibe-sunsang recopila, convierte y analiza automáticamente cada conversación que tienes con Claude Code, para que con el tiempo te conviertas en un colaborador de IA más eficaz.

[Inicio rápido](#inicio-rápido) • [¿Por qué vibe-sunsang?](#por-qué-vibe-sunsang) • [Cómo funciona](#cómo-funciona) • [Modos](#modos) • [Niveles de uso](#niveles-de-uso) • [Requisitos](#requisitos)

---

## Inicio rápido

### 1. Instalación

```
/plugin marketplace add https://github.com/fivetaku/gptaku_plugins.git
/plugin install vibe-sunsang
```

Después, **reinicia Claude Code**.

### 2. Ejecuta el onboarding

En cualquier proyecto:

```
/vibe-sunsang 시작
```

El onboarding hará lo siguiente:

1. Crear el espacio de trabajo `~/vibe-sunsang/` (con `CLAUDE.md`, `.gitignore` y `git init`)
2. Escanear tu historial de conversaciones de Claude Code en `~/.claude/projects/`
3. Dejarte asignar nombres legibles a cada proyecto detectado
4. Clasificar cada proyecto por tipo de espacio de trabajo (Builder / Explorer / Designer / Operator)
5. Convertir todos los registros JSONL a Markdown por primera vez
6. Preguntarte si quieres pasar directamente a la mentoría o a un informe de crecimiento

### 3. Úsalo cada semana

```
/vibe-sunsang 변환      ← convert this week's conversations
/vibe-sunsang 멘토링    ← get coaching on your AI usage patterns
/vibe-sunsang 성장      ← generate a growth report
/vibe-sunsang 지식      ← explore the usage levels and concepts
```

---

## ¿Por qué vibe-sunsang?

- **Tus conversaciones ya contienen los datos** —Claude Code guarda cada sesión como JSONL. vibe-sunsang lee esos archivos, así que no hay que registrar nada nuevo
- **No solo "qué construí", sino "cómo lo construí"** —no mira cuánto produces, sino cómo trabajas con Claude y qué le delegas
- **Cinco niveles según lo que delegas** —desde pedir una vez y quedarte con lo que salga hasta dejar que el trabajo repetitivo funcione solo. No hay puntuación total ni clasificación
- **Un nivel más alto no siempre es la respuesta correcta** —pedir de forma sencilla algo sencillo es hacerlo bien. Si usaste un método pesado para una tarea pequeña, te propone uno más simple
- **Al día con Claude Code** —el coaching refleja la forma de trabajar que Claude Code recomienda ahora, y cada informe de crecimiento comprueba si hay novedades
- **Consciente del tipo de espacio de trabajo** —los niveles son iguales para todos. Lo que haces (programar, investigar, planificar o automatizar) solo decide qué antipatrones y conceptos se explican
- **Seguimiento longitudinal** —cada informe de crecimiento actualiza `TIMELINE.md`, así ves tu progreso a lo largo de meses, no solo de una sesión
- **Apto para no desarrolladores** —coaching en lenguaje llano con analogías, sin muros de jerga técnica

---

## Cómo funciona

```
Claude Code conversation logs (~/.claude/projects/)
                    |
                    | /vibe-sunsang 변환
                    v
     Readable Markdown files (~/vibe-sunsang/conversations/)
                    |
                    | group conversations into pieces of work,
                    | find what you handed over in your own words
                    v
     Mentoring session  ←→  Growth report  ←→  Concept learning
                    |
                    | a script checks the quotes are really yours
                    | and works out the level
                    v
     Usage level: 1 – 5
                    |
                    v
     TIMELINE.md (longitudinal growth tracking)
```

Los datos de conversación y el código del plugin viven en directorios separados, así que las actualizaciones del plugin nunca tocan tus datos.

---

## Modos

### Onboarding (`시작`)

Configura el espacio de trabajo `~/vibe-sunsang/`, mapea los nombres de proyecto, clasifica los tipos de espacio de trabajo y ejecuta la primera conversión completa.

---

### Conversión (`변환`)

Convierte los registros JSONL de Claude Code en archivos Markdown legibles, organizados por proyecto.

| Comando | Comportamiento |
|---------|----------------|
| `/vibe-sunsang 변환` | Incremental —solo las sesiones nuevas |
| `/vibe-sunsang 변환 force` | Reconversión completa |
| `/vibe-sunsang 변환 <project name>` | Solo un proyecto |

Cada archivo convertido incluye frontmatter con metadatos: fecha, recuento de tokens, modelo usado y herramientas invocadas. Un `INDEX.md` te da la visión completa de un vistazo.

---

### Mentoría (`멘토링`)

Cuatro modos de coaching:

| Modo | Disparador | Qué hace |
|------|-----------|----------|
| **A — Coaching de peticiones** | "요청 코칭해줘" | Revisa tus peticiones y te muestra formas más claras de decirlas |
| **B — Revisión de hábitos** | "뭘 잘못하고 있는지" | Encuentra en lo que dijiste hábitos que conviene cambiar y te muestra qué hacer en su lugar |
| **C — Aprendizaje de conceptos** | "이게 뭐야" | Explica en lenguaje llano los conceptos de tus sesiones recientes |
| **D — Coaching completo** (por defecto) | "멘토링해줘" | Mira tu trabajo reciente en conjunto: tu nivel de uso, lo que hiciste bien y qué probar después |

El modo D termina con un plan de acción en tres pasos: una cosa para hacer ahora mismo, una esta semana y una en el plazo de un mes. Si tu forma de trabajar ya encaja con la tarea, te dice que sigas así.

Los resultados del coaching pueden guardarse en `~/vibe-sunsang/exports/mentor-YYYY-MM-DD.md`.

---

### Informe de crecimiento (`성장`)

Delega el análisis en un subagente dedicado `growth-analyst` para mantener ligero el contexto principal. El agente lee tus archivos de sesión, busca en tus propias palabras qué delegaste en Claude y redacta el informe. Un script comprueba que cada cita sea realmente algo que dijiste y después calcula el nivel.

**Opciones de rango temporal:**

| Rango | Cobertura |
|-------|-----------|
| Esta semana | Últimos 7 días |
| Últimas 2 semanas (recomendado) | Últimos 14 días |
| Este mes | Últimos 30 días |
| Proyecto concreto | Historial completo del proyecto |

**El informe incluye:**

1. Tu nivel de uso y los puntos extra —marcado como provisional cuando todavía hay poco trabajo que mirar
2. Hasta tres cosas para probar después —lo que dijiste, junto a cómo podrías decirlo
3. Buenas decisiones —incluidas las tareas sencillas pedidas de forma sencilla
4. Qué delegaste en cada trabajo, con tus propias palabras como prueba
5. Comparación con informes anteriores hechos con los mismos criterios
6. Novedades de Claude Code relacionadas con tu trabajo, si las hay
7. Lo que los registros no pueden mostrar —por ejemplo, los resultados que comprobaste a simple vista
8. Actualización automática de `TIMELINE.md`

---

### Conocimiento (`지식`)

Responde preguntas sobre el propio framework de vibe-sunsang:

| Tema | Descripción |
|------|-------------|
| Niveles de uso | Los cinco niveles y qué significa cada uno |
| Recomendaciones actuales | Cómo recomienda trabajar Claude Code ahora y cuándo no hace falta un método |
| Tipos de espacio de trabajo | Qué significan Builder / Explorer / Designer / Operator y qué antipatrones y conceptos corresponden a cada uno |
| Antipatrones | Malos hábitos que vigilar, calibrados a tu tipo de espacio de trabajo |
| Calidad de las peticiones | Cómo escribir mejores prompts |

---

## Niveles de uso

Los niveles parten de una sola pregunta: **¿cuánto trabajo puedes delegar en Claude?**

**1** Pedir (시키기) · **2** Revisar y corregir (보고 고치기) · **3** Delegar también la comprobación (확인까지 맡기기) · **4** Delegar hasta el final (끝까지 맡기기) · **5** Dejar que funcione solo (알아서 돌게 하기)

Los nombres entre paréntesis son los que verás en tu informe. Solo cuenta como prueba lo que dijiste tú. Los criterios completos están en [levels.md](skills/vibe-sunsang-knowledge/references/common/levels.md) (en coreano).

### Un nivel más alto no siempre es la respuesta correcta

- El nivel muestra la amplitud de lo que puedes hacer. No significa que todas las tareas deban hacerse en el nivel 5
- Pedir de forma sencilla algo sencillo es hacerlo bien, y no baja tu nivel
- Usar una función como `/goal` o `/loop` no sube tu nivel por sí solo
- Los objetivos, las repeticiones y programaciones, y varios agentes dan puntos extra cuando encajan con la tarea, y aparecen junto a tu nivel (hasta +3). No usarlos no te resta nada

### Sigue las recomendaciones actuales de Claude Code

El coaching refleja la forma de trabajar que Claude Code recomienda ahora. Esas recomendaciones están reunidas en [feature-map.md](skills/vibe-sunsang-knowledge/references/common/feature-map.md) (en coreano), junto con la fecha en que se comprobaron por última vez. Cada informe de crecimiento comprueba si ha habido novedades desde entonces y te cuenta solo las relacionadas con tu trabajo. Si no puede comprobarlo, el informe indica de qué fecha son las recomendaciones.

### Tipos de espacio de trabajo

Builder (programación), Explorer (investigación y aprendizaje), Designer (planificación) y Operator (automatización) no cambian tu nivel. Solo deciden qué antipatrones y conceptos se explican.

### Límites

- Estos criterios son para el coaching. Todavía no hay ningún experimento que haya confirmado directamente su efecto en personas que no programan, así que no los uses para evaluar ni comparar a nadie
- Los informes hechos con la antigua escala de 7 niveles se conservan tal cual, pero sus niveles no se comparan con los nuevos

---

## Rutina sugerida

**Cada viernes (15 min)**

```
1. /vibe-sunsang 변환      ← convert this week's sessions
2. 멘토링해줘               ← weekly review
3. Pick one thing to try next week
```

**Cada mes (30 min)**

```
1. /vibe-sunsang 변환 force  ← full re-convert
2. 성장 리포트 만들어줘        ← monthly growth report
3. Compare with previous reports — trends are shown automatically
```

---

## Estructura de archivos

Todos los datos del usuario viven en `~/vibe-sunsang/`. El código del plugin vive aparte.

```
~/vibe-sunsang/
├── CLAUDE.md                 ← workspace description (created by onboarding)
├── .gitignore
├── config/                   ← project name map, workspace type classifications
├── conversations/            ← converted Markdown sessions
│   └── INDEX.md              ← full project index
├── exports/                  ← growth reports, mentor session saves
└── growth-log/
    ├── TIMELINE.md           ← usage level history across all reports
    └── weekly/               ← weekly retrospective notes
```

---

## Requisitos

- CLI de [Claude Code](https://docs.anthropic.com/en/docs/claude-code)
- Python 3.8+

### Ruta de origen de las conversaciones

Por defecto, vibe-sunsang lee las sesiones desde `~/.claude/projects/`. El orden de resolución:

1. Parámetro `--projects-dir <path>` (pasado a `convert_sessions.py`)
2. `$CLAUDE_CONFIG_DIR/projects` si la variable de entorno `CLAUDE_CONFIG_DIR` está definida
3. `~/.claude/projects/` (por defecto)
4. Alternativa para WSL: `/mnt/c/Users/$USER/.claude/projects` (solo si 1–3 no resuelven)

Usa `--projects-dir` cuando trabajes entre entornos (p. ej., WSL ↔ Windows) o cuando tu configuración de Claude esté fuera de `~/.claude/`:

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/scripts/convert_sessions.py \
  --projects-dir /custom/path/.claude/projects \
  --output-dir "$HOME/vibe-sunsang/conversations"
```

---

## Licencia

MIT

---

<div align="center">

**Deja de adivinar cómo mejorar. Deja que tus propias conversaciones te lo muestren.**

</div>
