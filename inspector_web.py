"""Vistas HTML del resultado producido por el analizador de Mini-GDScript."""

from html import escape
from pathlib import Path


ESTILOS = """
:root {
    color-scheme: dark;
    --fondo: #10151e;
    --panel: #192231;
    --borde: #46536a;
    --texto: #e5e7eb;
    --secundario: #b8c6d8;
    --verde: #86efac;
    --rojo: #fda4af;
}
* { box-sizing: border-box; }
body { margin: 0; background: var(--fondo); color: var(--texto);
       font: 1rem/1.55 system-ui, sans-serif; }
main { max-width: 86rem; margin: auto; padding: 2.5rem 1.25rem; }
h1 { margin: .35rem 0 .75rem; font-size: clamp(1.6rem, 4vw, 2.7rem);
     overflow-wrap: anywhere; }
h2 { margin: 0 0 .75rem; font-size: 1.25rem; }
h3 { margin: 1rem 0 .4rem; font-size: 1rem; }
p { margin: .5rem 0; }
header p, .nota { color: var(--secundario); }
nav { display: flex; flex-wrap: wrap; gap: .4rem 1.25rem; margin: 1.2rem 0; }
a { color: #a5e5f9; text-underline-offset: .2em; }
:focus-visible { outline: 2px solid #67e8f9; outline-offset: 3px; }
.estado, .anotacion { display: inline-block; padding: .2rem .55rem;
                      border: 1px solid currentColor; border-radius: .4rem; }
.estado { font-weight: 700; font-size: .9rem; }
.bien { color: var(--verde); background: #173226; }
.mal { color: var(--rojo); background: #401e2b; }
.cuadricula { display: grid; grid-template-columns: minmax(0, 1.5fr) minmax(0, 1fr);
              gap: 1rem; align-items: start; }
.panel { min-width: 0; padding: 1rem; border: 1px solid var(--borde);
         border-radius: .75rem; background: var(--panel); }
.panel:not(.cuadricula .panel) { margin-top: 1rem; }
code, .visor-codigo, .numeros { font-family: Consolas, 'Courier New', monospace; }
.visor-codigo { display: grid; grid-template-columns: auto minmax(0, 1fr);
                max-height: 43rem; overflow: auto; background: var(--fondo);
                border: 1px solid var(--borde); border-radius: .45rem;
                font-size: .9rem; line-height: 1.55; }
.numeros { position: sticky; left: 0; z-index: 1; padding: .7rem .55rem;
           text-align: right; color: var(--secundario); background: #151d2a;
           border-right: 1px solid var(--borde); user-select: none; }
.numeros span { display: block; scroll-margin: 4rem; }
.numeros span:target { color: var(--fondo); background: #fda4af; font-weight: bold; }
.visor-codigo pre { margin: 0; padding: .7rem; width: max-content; min-width: 100%;
                    font: inherit; white-space: pre; tab-size: 4; }
.GODOT_NODE { color: #67e8f9; }
.GODOT_ANNOTATION { color: #f0abfc; }
.KEYWORD { color: #c4b5fd; font-weight: bold; }
.IDENTIFIER { color: #e5e7eb; }
.NUMBER { color: #fdba74; }
.STRING { color: #bef264; }
.COMMENT { color: #a3b1c6; font-style: italic; }
.OPERATOR { color: #fda4af; }
.PUNCTUATION { color: #fde68a; }
.ERROR_LEXICO { color: #ffffff; background: #a71930; font-weight: bold;
                text-decoration: underline wavy; }
dl { display: grid; grid-template-columns: auto minmax(0, 1fr); gap: .25rem .75rem;
     margin: 0; overflow-wrap: anywhere; }
dt { color: var(--secundario); }
dd { margin: 0; }
table { border-collapse: collapse; width: 100%; font-size: .9rem; }
th, td { padding: .45rem .55rem; text-align: left; vertical-align: top;
         border-bottom: 1px solid var(--borde); overflow-wrap: anywhere; }
thead th { color: var(--secundario); }
tbody tr:last-child > * { border-bottom: 0; }
.anotacion { font-size: .8rem; }
.firmas { margin: .2rem 0 0; padding-left: 1.2rem; overflow-wrap: anywhere; }
.firmas li + li { margin-top: .35rem; }
.arbol, .arbol ul { list-style: none; margin: 0; padding-left: 0; }
.arbol ul { margin-left: .55rem; padding-left: .85rem; border-left: 1px solid var(--borde); }
.arbol li { margin: .25rem 0; overflow-wrap: anywhere; }
.arbol summary { cursor: pointer; padding: .15rem 0; }
.arbol summary:hover { color: #a5e5f9; }
.arbol .tipo { color: #c4b5fd; font-weight: 600; }
.arbol .hoja { padding-left: .9rem; }
.arbol .meta { color: var(--secundario); font-size: .86rem; margin-left: .9rem; }
@media (max-width: 54rem) { .cuadricula { grid-template-columns: minmax(0, 1fr); } }
@media (max-width: 32rem) { main { padding: 1.25rem .65rem; } .panel { padding: .65rem; } }
"""


def _html(valor):
    return escape(str(valor))


def _expresion(nodo):
    """Representa un inicializador a partir de su estructura, sin evaluarlo."""
    if nodo.tipo == 'LiteralBooleano':
        return 'true' if nodo.valor else 'false'
    if nodo.tipo == 'OperacionBinaria':
        izq, der = nodo.hijos
        return f'({_expresion(izq)} {nodo.valor} {_expresion(der)})'
    if nodo.tipo == 'OperacionUnaria':
        operando = _expresion(nodo.hijos[0])
        return f'not {operando}' if nodo.valor == 'not' else f'{nodo.valor}{operando}'
    if nodo.tipo == 'LlamadaFunc':
        argumentos = ', '.join(_expresion(hijo) for hijo in nodo.hijos)
        return f'{nodo.valor}({argumentos})'
    return str(nodo.valor)


def extraer_inspector_desde_ast(ast_root):
    """Extrae las propiedades y funciones de nivel superior del script."""
    resumen = {
        'clase_base': None,
        'nombre_clase': None,
        'variables': [],
        'funciones': [],
    }
    if ast_root is None:
        return resumen

    for nodo in ast_root.hijos:
        if nodo.tipo == 'Extends':
            resumen['clase_base'] = nodo.valor
        elif nodo.tipo == 'ClassName':
            resumen['nombre_clase'] = nodo.valor
        elif nodo.tipo == 'DeclaracionVar':
            inicializador = nodo.hijos[0] if nodo.hijos else None
            resumen['variables'].append({
                'nombre': nodo.valor,
                'anotacion': nodo.metadata.get('anotacion'),
                'valor_inicial': _expresion(inicializador) if inicializador is not None else None,
                'linea': nodo.linea,
            })
        elif nodo.tipo == 'DefFuncion':
            resumen['funciones'].append({
                'nombre': nodo.valor,
                'parametros': list(nodo.metadata.get('parametros', [])),
                'linea': nodo.linea,
            })
    return resumen


def _enlace_linea(linea):
    if linea is None or linea < 1:
        return '—'
    return f'<a href="#linea-{linea}" aria-label="Ir a la línea {linea}">{linea}</a>'


def _renderizar_inspector(ast_root, valido):
    if ast_root is None:
        return '<p class="nota">El análisis no produjo un AST del que extraer propiedades.</p>'

    resumen = extraer_inspector_desde_ast(ast_root)
    base = _html(resumen['clase_base'] or '—')
    clase = _html(resumen['nombre_clase'] or '—')
    partes = [
        '<p class="nota">Datos recuperados de un AST parcial.</p>' if not valido else '',
        f'<dl><dt>Herencia</dt><dd><code>{base}</code></dd>'
        f'<dt>Nombre de clase</dt><dd><code>{clase}</code></dd></dl>',
        '<h3>Variables de nivel superior</h3>',
    ]
    if resumen['variables']:
        partes.append(
            '<table id="variables"><thead><tr><th scope="col">Variable</th>'
            '<th scope="col">Anotación</th><th scope="col">Valor inicial</th>'
            '<th scope="col">Línea</th></tr></thead><tbody>'
        )
        for variable in resumen['variables']:
            valor = variable['valor_inicial']
            valor_html = f'<code>{_html(valor)}</code>' if valor is not None else '—'
            anotacion = variable['anotacion']
            anotacion_html = (
                f'<code class="anotacion GODOT_ANNOTATION">{_html(anotacion)}</code>'
                if anotacion else '—'
            )
            partes.append(
                f'<tr><th scope="row"><code>{_html(variable["nombre"])}</code></th>'
                f'<td>{anotacion_html}</td><td>{valor_html}</td>'
                f'<td>{_enlace_linea(variable["linea"])}</td></tr>'
            )
        partes.append('</tbody></table>')
    else:
        partes.append('<p class="nota">Sin variables declaradas en este nivel.</p>')

    partes.append('<h3>Funciones</h3>')
    if resumen['funciones']:
        partes.append('<ul class="firmas" id="funciones">')
        for funcion in resumen['funciones']:
            parametros = funcion['parametros']
            firma = _html(f'{funcion["nombre"]}({", ".join(parametros)})')
            cantidad = len(parametros)
            etiqueta = 'parámetro' if cantidad == 1 else 'parámetros'
            partes.append(
                f'<li><code>{firma}</code> · {cantidad} {etiqueta}'
                f' · L{_enlace_linea(funcion["linea"])}</li>'
            )
        partes.append('</ul>')
    else:
        partes.append('<p class="nota">Sin funciones definidas en este nivel.</p>')
    return ''.join(partes)


def renderizar_codigo_coloreado(tokens_resaltado):
    """Conserva los lexemas y sitúa la numeración fuera del texto de código."""
    fragmentos, lexemas = [], []
    for categoria, lexema in tokens_resaltado:
        lexemas.append(lexema)
        texto = _html(lexema)
        if categoria == 'WHITESPACE':
            fragmentos.append(texto)
        else:
            fragmentos.append(f'<span class="{_html(categoria)}">{texto}</span>')

    codigo = ''.join(lexemas)
    cantidad_lineas = 1 + codigo.count('\n') + codigo.count('\r') - codigo.count('\r\n')
    numeros = ''.join(
        f'<span id="linea-{linea}">{linea}</span>' for linea in range(1, cantidad_lineas + 1)
    )
    return (
        '<div class="visor-codigo" role="region" aria-label="Visor de código" tabindex="0">'
        f'<div class="numeros" aria-hidden="true">{numeros}</div>'
        f'<pre><code id="codigo">{"".join(fragmentos)}</code></pre></div>'
    )


def renderizar_ast_html(nodo_ast):
    """Renderiza todos los nodos. Las ramas se despliegan con HTML nativo."""
    if nodo_ast is None:
        return '<p class="nota">No se pudo construir un AST para este script.</p>'

    def rama(nodo, nivel):
        linea = f' · L{nodo.linea}' if nodo.linea is not None else ''
        valor = f' <code>{_html(nodo.valor)}</code>' if nodo.valor is not None else ''
        rotulo = f'<span class="tipo">{_html(nodo.tipo)}</span>{valor}{linea}'
        metadatos = [
            f'{_html(clave)} = <code>{_html(dato)}</code>'
            for clave, dato in nodo.metadata.items() if dato is not None
        ]
        meta = f'<div class="meta">{" · ".join(metadatos)}</div>' if metadatos else ''
        if nodo.hijos:
            hijos = ''.join(rama(hijo, nivel + 1) for hijo in nodo.hijos)
            abierto = ' open' if nivel == 0 else ''
            contenido = f'<details{abierto}><summary>{rotulo}</summary>{meta}<ul>{hijos}</ul></details>'
        else:
            contenido = f'<div class="hoja">{rotulo}{meta}</div>'
        return f'<li data-tipo="{_html(nodo.tipo)}">{contenido}</li>'

    return f'<ul class="arbol">{rama(nodo_ast, 0)}</ul>'


def renderizar_consola_errores(errores):
    """Muestra los diagnósticos del analizador y enlaza a la línea detectada."""
    if not errores:
        return '<p class="estado bien">Sin errores</p>'

    filas = []
    for error in errores:
        clase = 'Léxico' if error['tipo_token'] == 'ERROR_LEXICO' else 'Sintáctico'
        filas.append(
            f'<tr><td>{_enlace_linea(error["linea"])}</td><td>{clase}</td>'
            f'<td><code>{_html(repr(error["token"]))}</code> '
            f'<small>({_html(error["tipo_token"])})</small></td>'
            f'<td>{_html(error["mensaje"])}</td></tr>'
        )
    return (
        '<table id="errores"><thead><tr><th scope="col">Línea</th>'
        '<th scope="col">Tipo</th><th scope="col">Token</th>'
        '<th scope="col">Mensaje</th></tr></thead>'
        f'<tbody>{"".join(filas)}</tbody></table>'
    )


def generar_html_completo(resultado, ruta_salida_html):
    """Guarda un informe HTML autónomo con las cuatro vistas de la sección 6."""
    archivo = _html(resultado['archivo'])
    ast = resultado['ast']
    errores = resultado['errores']
    valido = resultado['valido']
    if valido:
        estado = 'VÁLIDO'
    elif errores and all(e['tipo_token'] == 'ERROR_LEXICO' for e in errores):
        estado = 'ERROR LÉXICO'
    else:
        estado = 'ERROR DE SINTAXIS'
    clase_estado = 'bien' if valido else 'mal'
    titulo_ast = 'AST parcial' if not valido and ast is not None else 'Árbol de sintaxis abstracta'
    html = f'''<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{archivo} · Inspector Mini-GDScript</title>
<style>{ESTILOS}</style>
</head>
<body>
<main>
<header>
<p>Inspector Mini-GDScript</p>
<h1>{archivo}</h1>
<span id="estado" class="estado {clase_estado}">{estado}</span>
</header>
<nav aria-label="Secciones">
<a href="#fuente">Código</a>
<a href="#inspector">Inspector</a>
<a href="#ast">AST</a>
<a href="#diagnosticos">Diagnósticos</a>
</nav>
<div class="cuadricula">
<section class="panel" id="fuente">
<h2>Código fuente</h2>
{renderizar_codigo_coloreado(resultado['tokens_resaltado'])}
</section>
<section class="panel" id="inspector">
<h2>Inspector de Godot</h2>
{_renderizar_inspector(ast, valido)}
</section>
</div>
<section class="panel" id="ast">
<h2>{titulo_ast}</h2>
{renderizar_ast_html(ast)}
</section>
<section class="panel" id="diagnosticos">
<h2>Consola de diagnóstico{f' ({len(errores)})' if errores else ''}</h2>
{renderizar_consola_errores(errores)}
</section>
</main>
</body>
</html>
'''
    salida = Path(ruta_salida_html)
    salida.parent.mkdir(parents=True, exist_ok=True)
    salida.write_text(html, encoding='utf-8', newline='')
    return str(salida)
