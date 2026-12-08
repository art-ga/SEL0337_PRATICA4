"""Teste do script da Raspberry Pi (Checkpoint 1) sem hardware.

Rodar na raiz do repositorio:  python3 -m unittest discover tests
Um SMBus FALSO registra os bytes escritos e imita o LED do Arduino.
"""
import builtins
import importlib.util
import io
import sys
import types
import unittest
from contextlib import redirect_stdout
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


class ArduinoFalso:
    def __init__(self, falhar=False):
        self.led, self.escritas, self.falhar = 0, [], falhar

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def write_byte(self, endereco, valor):
        if self.falhar:
            raise OSError(121, "Remote I/O error")
        assert endereco == 0x08
        self.escritas.append(valor)
        if valor in (0, 1):
            self.led = valor


def executar(entradas, bus):
    sys.modules["smbus2"] = types.SimpleNamespace(SMBus=lambda n: bus)
    spec = importlib.util.spec_from_file_location("cp1", RAIZ / "raspberry/cp1_led_i2c.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    it = iter(entradas)
    orig = builtins.input
    builtins.input = lambda *_: next(it)
    try:
        with redirect_stdout(io.StringIO()) as out:
            mod.main()
    finally:
        builtins.input = orig
    return out.getvalue()


class Checkpoint1Test(unittest.TestCase):
    def test_acende_apaga_e_sai(self):
        bus = ArduinoFalso()
        out = executar(["1", "0", "1", "sair"], bus)
        self.assertEqual(bus.escritas, [1, 0, 1])
        self.assertEqual(bus.led, 1)
        self.assertIn("Encerrando", out)

    def test_outro_valor_encerra_sem_enviar(self):
        bus = ArduinoFalso()
        executar(["5"], bus)
        self.assertEqual(bus.escritas, [])

    def test_erro_de_barramento_nao_derruba(self):
        out = executar(["1", "x"], ArduinoFalso(falhar=True))
        self.assertIn("Falha na comunicacao I2C", out)
        self.assertIn("Encerrando", out)


if __name__ == "__main__":
    unittest.main()
