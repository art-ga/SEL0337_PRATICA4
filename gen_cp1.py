#!/usr/bin/env python3
"""Esquematico do Checkpoint 1: Raspberry Pi <-> level-shifter <-> Arduino Uno (LED_BUILTIN).

Uso: python3 gen_cp1.py   (gera cp1_i2c.kicad_sch/.kicad_pro e netlist_cp1_i2c.md)
"""
from pathlib import Path

import kicad_gen as k

SYM = k.base_symbols()
SYM["RPi3B+_I2C"] = k.box("RPi3B+_I2C", left=[], right=[
    ("1", "3V3 (pino 1)"), ("3", "GPIO2 / SDA1 (pino 3)"), ("5", "GPIO3 / SCL1 (pino 5)"), ("39", "GND (pino 39)")])
SYM["LevelShifter_4ch"] = k.box("LevelShifter_4ch", left=[
    ("LV", "LV"), ("LV1", "LV1"), ("LV2", "LV2"), ("GL", "GND"), ("LV3", "LV3"), ("LV4", "LV4")],
    right=[("HV", "HV"), ("HV1", "HV1"), ("HV2", "HV2"), ("GH", "GND"), ("HV3", "HV3"), ("HV4", "HV4")])
SYM["Arduino_Uno"] = k.box("Arduino_Uno", left=[
    ("A4", "A4 / SDA"), ("A5", "A5 / SCL"), ("5V", "5V"), ("GND", "GND")],
    right=[("D13", "D13 / LED_BUILTIN")])

PARTS = [
    ("U1", "RPi3B+_I2C", "Raspberry Pi 3B+ (controladora I2C)", 50.8, 72.39),
    ("U2", "LevelShifter_4ch", "Conversor de nivel 3,3 V <-> 5 V", 148.59, 72.39),
    ("U3", "Arduino_Uno", "Arduino Uno - ATmega328P (controlado, 0x08)", 243.84, 72.39),
]
NETS = {
    "U1": {"1": "+3V3_PI", "3": "SDA_3V3", "5": "SCL_3V3", "39": "GND"},
    "U2": {"LV": "+3V3_PI", "GL": "GND", "LV3": "SDA_3V3", "LV4": "SCL_3V3",
           "HV": "+5V_ARD", "GH": "GND", "HV3": "SDA_5V", "HV4": "SCL_5V"},
    "U3": {"A4": "SDA_5V", "A5": "SCL_5V", "5V": "+5V_ARD", "GND": "GND"},
}
NOTES = [
    (15.24, 147.32, "NOTAS"),
    (15.24, 152.4, "1) Pi = 3,3 V e Arduino = 5 V: o barramento I2C passa OBRIGATORIAMENTE pelo conversor de nivel (LV = lado da Pi, HV = lado do Arduino)."),
    (15.24, 157.48, "2) SDA com SDA e SCL com SCL: GPIO2 -> LV3 -> HV3 -> A4 ; GPIO3 -> LV4 -> HV4 -> A5 (os canais 1/2 tambem servem)."),
    (15.24, 162.56, "3) GND comum entre Pi, conversor e Arduino. Nunca ligar o 5V do Arduino em pino da Pi."),
    (15.24, 167.64, "4) LED_BUILTIN (D13) ja esta na placa do Arduino: sem fios. Pull-ups I2C: os da propria Pi (1,8 k) e os do modulo conversor."),
]

if __name__ == "__main__":
    k.write_project(Path(__file__).parent, "cp1_i2c", "Pratica 4 - Checkpoint 1 - I2C Raspberry Pi / Arduino (LED)",
                    ["Antonio Rosa Galindo (15440868) - Gustavo Breda Coelho (14746742)"],
                    SYM, PARTS, NETS, NOTES)
