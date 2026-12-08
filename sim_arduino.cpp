// Simulacao no PC do sketch do Checkpoint 1 com stubs de Arduino/Wire.
// Compila o .ino real e imita as escritas I2C feitas pela Raspberry Pi.
//
//   g++ -std=c++17 -Iarduino_stubs sim_arduino.cpp -o sim_cp1 && ./sim_cp1
#include "Arduino.h"
#include "Wire.h"

int      sim_pin_state[20];
uint16_t sim_adc_value = 0;
unsigned long sim_millis = 0;
std::string sim_serial_out;
SerialStub Serial;
WireStub   Wire;

#include "../arduino/cp1_led_i2c/cp1_led_i2c.ino"

static int falhas = 0, ok = 0;
#define CHECK(c) do { if (c) ok++; else { falhas++; std::printf("FALHOU: %s (linha %d)\n", #c, __LINE__); } } while (0)

int main() {
  setup();
  CHECK(Wire.address == 0x08);
  CHECK(sim_pin_state[LED_BUILTIN] == LOW);          // LED comeca apagado

  Wire.simWrite({1}); loop();                         // Pi: bus.write_byte(0x08, 1)
  CHECK(sim_pin_state[LED_BUILTIN] == HIGH);
  Wire.simWrite({0}); loop();                         // Pi: bus.write_byte(0x08, 0)
  CHECK(sim_pin_state[LED_BUILTIN] == LOW);
  Wire.simWrite({1}); loop();
  CHECK(sim_pin_state[LED_BUILTIN] == HIGH);
  Wire.simWrite({7}); loop();                         // valor invalido: LED nao muda
  CHECK(sim_pin_state[LED_BUILTIN] == HIGH);
  loop();                                             // sem comando novo: nada acontece
  CHECK(sim_serial_out.find("Comando desconhecido recebido: 7") != std::string::npos);

  std::printf("Saida serial simulada:\n%s", sim_serial_out.c_str());
  std::printf("Resultado: %d verificacoes OK, %d falhas\n", ok, falhas);
  return falhas ? 1 : 0;
}
