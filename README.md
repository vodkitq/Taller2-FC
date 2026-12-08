# Taller II — Analizador Sintáctico, Generador de AST e Inspector Web para Mini-GDScript

**Asignatura:** Fundamentos de la Computación — Universidad Católica del Norte (UCN)  
**Herramienta principal:** Python + PLY (`ply.lex` y `ply.yacc`)

---

## División del Trabajo

| Integrante | Rol / Módulo | Estado |
| :--- | :--- | :--- |
| **Iván Flores** | **Parte 1 (50% Código):** Lexer con operadores desglosados, estructura `ASTNode`, Parser LALR(1) en `ply.yacc` con precedencia y 0 conflictos, manejo de errores en `p_error(p)`, motor `analizar_archivo()` y casos de prueba `.gd`. | Implementado |
| **Martín Mendizábal** | **Parte 2 (50% Código):** Panel Inspector HTML desde el AST, resaltado de sintaxis HTML, renderizado visual del AST, consola de errores y generación de reportes `.html`. | Implementado |
| **Bastián Rivera** | **Informe Técnico (LaTeX):** Documentación formal de la gramática libre de contexto (BNF), tabla de precedencia, análisis de conflictos y pruebas. | En desarrollo |

---

## Estructura del Repositorio

```text
Taller2_Flores_Mendizabal_Rivera/
├── .gitignore
├── README.md
├── requirements.txt
├── Taller2_MiniGDScript.ipynb
├── inspector_web.py
└── casos_prueba/
    ├── script_valido.gd / script_valido.html
    ├── script_errores.gd / script_errores.html
    └── script_libre.gd / script_libre.html
```

---

## Cómo Ejecutar el Notebook

1. **Crear y activar un entorno virtual (recomendado):**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate   # En Windows: .venv\Scripts\activate
   ```

2. **Instalar dependencias:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Abrir Jupyter Notebook:**
   ```bash
   jupyter notebook Taller2_MiniGDScript.ipynb
   ```

4. **Ejecutar todas las celdas en orden** (`Kernel -> Restart & Run All`) para validar:
   - Generación del lexer y parser con **0 conflictos Shift/Reduce y 0 Reduce/Reduce**.
   - Construcción e impresión de los AST para `script_valido.gd` y `script_libre.gd`.
   - Captura y recuperación ante errores sintácticos para `script_errores.gd`.
   - Generación de los tres HTML en la carpeta de pruebas.

## Salida HTML

Abrir cualquiera de los archivos HTML de casos_prueba en un navegador. Cada reporte incluye estado de validación, código numerado, inspector de declaraciones de nivel superior, AST desplegable y diagnósticos con enlaces a las líneas correspondientes. El script inválido identifica el AST recuperado como parcial.

Para analizar otro archivo, ejecutar las celdas del notebook y llamar a generar_html_completo(analizar_archivo(ruta), ruta.with_suffix(".html")), con ruta como un objeto Path.
