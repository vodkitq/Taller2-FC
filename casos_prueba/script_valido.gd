# Script de prueba valido en Mini-GDScript
# Demuestra metadatos de clase, anotaciones, nodos Godot, funciones,
# condicionales anidados, operadores logicos y precedencia aritmetica.

extends CharacterBody2D
class_name Jugador

# Variables exportadas al Inspector
@export var salud_maxima = 100
@export var velocidad = 250.5
@export var nombre_jugador = "Heroe"

# Referencias a nodos de la escena
@onready var sprite = $Visual/Sprite2D
@onready var barra_vida = $UI/HUD/BarraVida
@onready var audio_golpe = $Audio/EfectoGolpe

# Variables normales
var salud_actual = 100
var armadura = 15
var vivo = true
var escudo_activo = false

func _ready(): {
    salud_actual = salud_maxima
    if vivo and not escudo_activo: {
        pass
    }
}

func calcular_dano(base, multiplicador, bonus): {
    # Precedencia: multiplicacion antes que suma (a + b * c)
    var dano_estandar = base + multiplicador * bonus
    # Precedencia modificada con parentesis ((a + b) * c)
    var dano_critico = (base + multiplicador) * bonus

    if dano_critico > dano_estandar and multiplicador >= 2: {
        return dano_critico
    } elif dano_estandar >= 10 or bonus > 0: {
        return dano_estandar
    } else: {
        return 0
    }
}

func recibir_dano(cantidad, es_magico): {
    if not vivo: {
        return false
    }

    var dano_final = calcular_dano(cantidad, 2, 5)

    if es_magico or armadura <= 0: {
        salud_actual = salud_actual - dano_final
    } else: {
        if dano_final > armadura: {
            salud_actual = salud_actual - (dano_final - armadura)
        } elif dano_final == armadura: {
            salud_actual = salud_actual - 1
        } else: {
            pass
        }
    }

    if salud_actual <= 0: {
        salud_actual = 0
        vivo = false
    }

    return vivo
}
