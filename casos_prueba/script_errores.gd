# Script con errores sintacticos intencionales para probar recuperacion en p_error(p)

extends Node2D
class_name PruebaErrores

var salud = 100

# Error 1: Expresion aritmetica incompleta (falta operando derecho tras '*')
var x = 10 *

var mensaje = "Despues del error 1"

# Error 2: Condicional 'if' sin ':' ni delimitadores '{ }'
if salud > 0
    salud = salud - 10

var contador = 0

# Error 3: Uso de palabra reservada 'while' como nombre de funcion y '=' invalido
func while = true

# Sentencia valida al final para verificar recuperacion completa
func recuperar(): {
    pass
}
