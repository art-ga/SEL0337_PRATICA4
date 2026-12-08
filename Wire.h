// Stub MINIMO da biblioteca Wire (lado controlado/slave) para simulacao no PC.
#pragma once
#include "Arduino.h"
#include <vector>

struct WireStub {
  uint8_t address = 0;
  void (*onReceiveCb)(int) = nullptr;
  void (*onRequestCb)() = nullptr;
  std::vector<uint8_t> rx;   size_t rxPos = 0;   // bytes vindos do controlador
  std::vector<uint8_t> tx;                       // bytes enviados ao controlador

  void begin(uint8_t addr) { address = addr; }
  void onReceive(void (*cb)(int)) { onReceiveCb = cb; }
  void onRequest(void (*cb)()) { onRequestCb = cb; }
  int  available() { return (int)(rx.size() - rxPos); }
  int  read() { return rxPos < rx.size() ? rx[rxPos++] : -1; }
  size_t write(uint8_t b) { tx.push_back(b); return 1; }
  size_t write(const uint8_t* d, size_t n) { tx.insert(tx.end(), d, d + n); return n; }

  // --- usados pelo simulador para imitar a Raspberry Pi ---
  void simWrite(std::vector<uint8_t> bytes) {      // equivale a write_byte / escrita do registrador
    rx = bytes; rxPos = 0; if (onReceiveCb) onReceiveCb((int)bytes.size());
  }
  std::vector<uint8_t> simRead() {                  // equivale a fase de leitura do read_i2c_block_data
    tx.clear(); if (onRequestCb) onRequestCb(); return tx;
  }
};
extern WireStub Wire;
