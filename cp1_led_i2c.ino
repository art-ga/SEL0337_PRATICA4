/*
 * SEL0337 - Pratica 4 - Checkpoint 1
 * Arduino Uno (ATmega328P) como dispositivo CONTROLADO (responder) I2C.
 *
 * A Raspberry Pi (controladora) envia 1 byte:
 *   1 -> acende o LED_BUILTIN (pino 13)
 *   0 -> apaga o LED_BUILTIN
 * Qualquer outro valor e apenas registrado no monitor serial.
 *
 * Ligacoes (via level-shifter 3,3 V <-> 5 V):
 *   A4 (SDA) -> HV3 | A5 (SCL) -> HV4 | 5V -> HV | GND -> GND
 *
 * Grupo: Antonio Rosa Galindo (15440868), Gustavo Breda Coelho (14746742)
 */
#include <Wire.h>

const uint8_t I2C_ENDERECO = 0x08;   // deve aparecer em "sudo i2cdetect -y 1"
const long    SERIAL_BAUD  = 9600;

// Variaveis compartilhadas entre a interrupcao I2C e o loop(): "volatile"
volatile uint8_t comandoRecebido = 0;
volatile bool    novoComando     = false;

// Chamada pela biblioteca Wire (dentro de interrupcao) quando a Pi escreve.
// Fica curta: so guarda o byte. LED e Serial sao tratados no loop().
void aoReceber(int numBytes) {
  while (Wire.available()) {
    comandoRecebido = Wire.read();   // se vierem varios bytes, vale o ultimo
    novoComando = true;
  }
}

void setup() {
  Serial.begin(SERIAL_BAUD);
  pinMode(LED_BUILTIN, OUTPUT);
  digitalWrite(LED_BUILTIN, LOW);

  Wire.begin(I2C_ENDERECO);          // entra no barramento como controlado
  Wire.onReceive(aoReceber);

  Serial.print(F("Checkpoint 1 - Arduino pronto no endereco I2C 0x"));
  Serial.println(I2C_ENDERECO, HEX);
}

void loop() {
  if (novoComando) {
    noInterrupts();                  // copia atomica do dado da interrupcao
    uint8_t cmd = comandoRecebido;
    novoComando = false;
    interrupts();

    if (cmd == 1) {
      digitalWrite(LED_BUILTIN, HIGH);
      Serial.println(F("Comando recebido: 1 -> LED ACESO"));
    } else if (cmd == 0) {
      digitalWrite(LED_BUILTIN, LOW);
      Serial.println(F("Comando recebido: 0 -> LED APAGADO"));
    } else {
      Serial.print(F("Comando desconhecido recebido: "));
      Serial.println(cmd);
    }
  }
}
