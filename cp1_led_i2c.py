#!/usr/bin/env python3
"""SEL0337 - Pratica 4 - Checkpoint 1 (Raspberry Pi, controladora I2C).

Le um valor do teclado e envia ao Arduino por I2C:
    1 -> Arduino acende o LED_BUILTIN
    0 -> Arduino apaga o LED_BUILTIN
    outro valor -> encerra o programa

Uso:  python3 cp1_led_i2c.py
Pre-requisitos: I2C habilitado (sudo raspi-config -> Interface Options -> I2C)
                e o Arduino visivel em "sudo i2cdetect -y 1" no endereco 0x08.

Grupo: Antonio Rosa Galindo (15440868), Gustavo Breda Coelho (14746742)
"""
try:
    from smbus2 import SMBus          # pip install smbus2
except ImportError:                   # alternativa: sudo apt install python3-smbus
    from smbus import SMBus

I2C_BARRAMENTO = 1      # /dev/i2c-1 -> GPIO2 (SDA, pino 3) e GPIO3 (SCL, pino 5)
ARDUINO_ENDERECO = 0x08  # o mesmo definido no programa do Arduino


def main() -> None:
    with SMBus(I2C_BARRAMENTO) as bus:
        print(f"Checkpoint 1 - controlando o LED do Arduino (0x{ARDUINO_ENDERECO:02X})")
        while True:
            entrada = input("Digite 1 (acender), 0 (apagar) ou outro valor para sair: ").strip()
            if entrada not in ("0", "1"):
                print("Encerrando o programa.")
                break
            comando = int(entrada)
            try:
                bus.write_byte(ARDUINO_ENDERECO, comando)   # envia 1 byte
            except OSError as erro:                        # ex.: [Errno 121] Remote I/O error
                print(f"Falha na comunicacao I2C: {erro}. Verifique as ligacoes e o endereco.")
                continue
            print(f"Enviado: {comando} -> LED {'ACESO' if comando else 'APAGADO'}")


if __name__ == "__main__":
    main()
