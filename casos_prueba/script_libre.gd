# Script libre valido en Mini-GDScript
# Demuestra ciclos while anidados, operador modulo %, menos unario -
# y llamadas a funciones dentro de bloques anidados.

extends Node2D
class_name ControladorOleadas

@export var max_oleadas = 3
@export var enemigos_por_oleada = 5
@onready var generador = $Nivel/Spawners/PuntoPrincipal

var puntuacion = 0
var penalizacion = -25

func calcular_bono(oleada, indice): {
    var resto = indice % 2
    if resto == 0: {
        return oleada * 10 + 5
    } else: {
        return -oleada * 2
    }
}

func registrar_evento(valor_delta): {
    puntuacion = puntuacion + valor_delta
    return puntuacion
}

func ejecutar_oleadas(): {
    var oleada = 1
    while oleada <= max_oleadas: {
        var enemigo = 1
        while enemigo <= enemigos_por_oleada: {
            var es_jefe = enemigo % 5 == 0
            if es_jefe and not (oleada == 1): {
                var bono = calcular_bono(oleada, enemigo)
                registrar_evento(bono * 2)
            } elif enemigo % 2 != 0: {
                var ajuste = -(enemigo + oleada)
                registrar_evento(calcular_bono(oleada, enemigo) - ajuste)
            } else: {
                registrar_evento(10 / 2)
            }
            enemigo = enemigo + 1
        }
        oleada = oleada + 1
    }
    return puntuacion + penalizacion
}
