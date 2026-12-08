// Stub MINIMO do nucleo Arduino para compilar e simular os sketches no PC.
// NAO e usado no Arduino real: la a IDE usa o nucleo AVR verdadeiro.
#pragma once
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <string>

#define HIGH 1
#define LOW 0
#define OUTPUT 1
#define INPUT 0
#define HEX 16
#define LED_BUILTIN 13
#define A0 14
#define F(s) (s)
#define highByte(w) ((uint8_t)(((uint16_t)(w)) >> 8))
#define lowByte(w)  ((uint8_t)((w) & 0xFF))

// Estado simulado
extern int      sim_pin_state[20];
extern uint16_t sim_adc_value;
extern unsigned long sim_millis;
extern std::string sim_serial_out;

inline void pinMode(uint8_t, uint8_t) {}
inline void digitalWrite(uint8_t pin, uint8_t v) { sim_pin_state[pin] = v; }
inline int  analogRead(uint8_t) { return sim_adc_value; }
inline unsigned long millis() { return sim_millis; }
inline void noInterrupts() {}
inline void interrupts() {}

struct SerialStub {
  void begin(long) {}
  void print(const char* s) { sim_serial_out += s; }
  void print(int v, int base = 10) { char b[16]; std::snprintf(b, sizeof b, base == 16 ? "%X" : "%d", v); sim_serial_out += b; }
  void print(double v, int d) { char b[32]; std::snprintf(b, sizeof b, "%.*f", d, v); sim_serial_out += b; }
  void println(const char* s) { print(s); sim_serial_out += "\n"; }
  void println(int v, int base = 10) { print(v, base); sim_serial_out += "\n"; }
};
extern SerialStub Serial;
