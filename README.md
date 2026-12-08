# Prática 4 – Checkpoint 1: comunicação I²C entre Raspberry Pi e Arduino

**SEL0337 – Projetos em Sistemas Embarcados · EESC/USP**

| Integrante | Nº USP |
|---|---|
| Antonio Rosa Galindo | 15440868 |
| Gustavo Breda Coelho | 14746742 |

A Raspberry Pi 3B+ (Linux embarcado), como **controladora** I²C, envia comandos digitados pelo usuário a um Arduino Uno (ATmega328P), que é o dispositivo **controlado**. O Arduino acende ou apaga o seu LED interno (`LED_BUILTIN`) e informa o comando recebido no monitor serial.

| Entrada na Pi | Resultado |
|---|---|
| `1` | LED do Arduino acende |
| `0` | LED do Arduino apaga |
| qualquer outro valor | o programa é encerrado |

> **Situação desta entrega:** o circuito **não foi montado**. O repositório documenta o código e o esquemático e traz uma **validação em software** (Seção 6). As evidências práticas (`i2cdetect`, LED funcionando) ficam pendentes da montagem.

---

## 1. Estrutura do repositório

```
├── arduino/cp1_led_i2c/cp1_led_i2c.ino   ← programa em C (biblioteca Wire)
├── raspberry/cp1_led_i2c.py              ← programa em Python (módulo SMBus)
├── hardware/kicad/                        ← esquemático KiCad, netlist e scripts geradores
├── docs/img/esquematico_cp1.png           ← pré-visualização do esquemático
├── tests/                                 ← validação em software (C++ e Python)
└── requirements.txt
```

---

## 2. Conceitos

- **I²C:** barramento serial **síncrono** de dois fios. Pela **SDA** passam os dados, nos dois sentidos, e pela **SCL** passa o *clock*, gerado pelo controlador (a Pi). Cada dispositivo controlado tem um endereço de 7 bits. O Arduino usa **0x08**. As linhas são de dreno aberto, e resistores de *pull-up* definem o nível alto.
- **Níveis lógicos:** os GPIOs da Raspberry Pi trabalham com **3,3 V e não toleram 5 V**, e o Arduino Uno trabalha com 5 V. Uma saída de 5 V do Arduino ligada diretamente à Pi pode danificá-la. Por isso o barramento passa por um **conversor de nível bidirecional** (*level-shifter*): o lado **LV** (3,3 V) fica com a Pi, e o lado **HV** (5 V) fica com o Arduino.
- **Divisão de funções:** a Pi cuida da interface com o usuário (terminal Linux). O microcontrolador cuida do acionamento físico, com resposta imediata e determinística.

---

## 3. Ligações

| Raspberry Pi (pino físico) | Level-shifter | Arduino Uno |
|---|---|---|
| 3V3 (pino 1) | LV ─ HV | 5V |
| GPIO2 / SDA1 (pino 3) | LV3 ─ HV3 | A4 / SDA |
| GPIO3 / SCL1 (pino 5) | LV4 ─ HV4 | A5 / SCL |
| GND (pino 39) | GND ─ GND | GND |

- Segue a tabela do roteiro. Os canais 1 e 2 do conversor também servem, desde que SDA continue com SDA e SCL com SCL.
- O **LED_BUILTIN** (D13) já está na placa do Arduino, então não há LED externo.
- Faça as ligações com as duas placas desligadas e confira antes de energizar.

---

## 4. Programa do Arduino (`cp1_led_i2c.ino`)

1. `Wire.begin(0x08)` coloca o Arduino no barramento como dispositivo controlado no endereço 0x08.
2. `Wire.onReceive(aoReceber)` registra a função chamada quando a Pi escreve no barramento.
3. **`aoReceber()` roda dentro da interrupção** do periférico I²C (TWI). Por isso ela é curta: só guarda o byte numa variável `volatile` e sinaliza que chegou um comando novo.
4. O **`loop()`** copia o comando com as interrupções desligadas (`noInterrupts()`/`interrupts()`, cópia atômica). Em seguida:
   - `1` → `digitalWrite(LED_BUILTIN, HIGH)` e mensagem `Comando recebido: 1 -> LED ACESO`;
   - `0` → `digitalWrite(LED_BUILTIN, LOW)` e mensagem `Comando recebido: 0 -> LED APAGADO`;
   - outro valor → `Comando desconhecido recebido: N`, sem mudar o LED.

`Serial.print` fica fora da interrupção de propósito: a transmissão serial é lenta e depende de outra interrupção, a da UART. Chamá-la dentro do *callback* do I²C pode travar ou atrasar o barramento.

## 5. Programa da Raspberry Pi (`cp1_led_i2c.py`)

1. Abre o barramento `/dev/i2c-1` com `SMBus(1)`: GPIO2 = SDA e GPIO3 = SCL.
2. Em laço, pede um valor ao usuário:
   - `1` ou `0` → `bus.write_byte(0x08, valor)` envia **1 byte** ao Arduino;
   - qualquer outro valor → encerra o programa.
3. Se o Arduino não responder (ex.: `OSError [Errno 121] Remote I/O error`), o erro é informado e o programa continua, sem travar.

Usa a biblioteca `smbus2` e, se ela não estiver instalada, cai automaticamente no módulo `smbus` do sistema.

---

## 6. Como executar

**Arduino** (num PC do laboratório): abra `arduino/cp1_led_i2c/cp1_led_i2c.ino` na Arduino IDE, selecione *Arduino Uno* e a porta e clique em *Carregar*. Abra o monitor serial a **9600 bit/s**.

**Raspberry Pi:**

```bash
sudo raspi-config                 # Interface Options -> I2C -> Enable
sudo i2cdetect -y 1               # deve aparecer "08" na linha 00, coluna 8
pip3 install smbus2               # ou: sudo apt install python3-smbus
python3 raspberry/cp1_led_i2c.py
```

**Saída esperada:**

```
Raspberry Pi                                        Arduino (monitor serial)
Digite 1 (acender), 0 (apagar) ou outro valor para sair: 1
Enviado: 1 -> LED ACESO                             Comando recebido: 1 -> LED ACESO
Digite 1 (acender), 0 (apagar) ou outro valor para sair: 0
Enviado: 0 -> LED APAGADO                           Comando recebido: 0 -> LED APAGADO
Digite 1 (acender), 0 (apagar) ou outro valor para sair: q
Encerrando o programa.
```

---

## 7. Validação em software (sem o circuito)

| Teste | Como | Resultado |
|---|---|---|
| Programa do Arduino | O `.ino` real é compilado com g++ no PC usando versões simuladas de `Arduino.h` e `Wire.h`. A "Pi" simulada escreve 1, 0, 1 e 7 | LED começa apagado → aceso → apagado → aceso; o valor 7 não altera o LED e gera "Comando desconhecido". **7/7 verificações OK** |
| Programa da Pi | `unittest` com um SMBus falso que registra os bytes escritos | Sequência 1/0/1/sair envia exatamente `[1, 0, 1]`; valor inválido encerra sem enviar nada; erro de barramento é tratado sem derrubar o programa. **3/3 testes OK** |

```bash
cd tests && g++ -std=c++17 -Iarduino_stubs sim_arduino.cpp -o sim_cp1 && ./sim_cp1
cd .. && python3 -m unittest discover tests
```

**Limites desta validação:** ela confirma a lógica dos dois programas. **Não** exercita o barramento físico, o conversor de nível nem a detecção pelo `i2cdetect`. Isso só se verifica com o hardware.

---

## 8. Esquemático

Os arquivos KiCad (versão 8 ou mais recente) estão em `hardware/kicad/cp1_i2c.kicad_pro`. Para gerar o PDF, use *Arquivo → Plotar → PDF*. A lista de redes está em `hardware/kicad/netlist_cp1_i2c.md`. O esquemático e a netlist são gerados por `gen_cp1.py` a partir de uma única tabela de ligações.

![Esquemático do Checkpoint 1](docs/img/esquematico_cp1.png)

*Pré-visualização gerada da mesma netlist. O desenho oficial é o do KiCad.*

---

## 9. Critérios de validação do roteiro

| Critério | Situação |
|---|---|
| Arduino identificado pela Pi com `i2cdetect` (endereço 0x08) | Pendente (requer montagem) |
| Pi envia comandos por I²C | Implementado e validado em software |
| Arduino recebe corretamente os valores | Implementado e validado em software |
| LED_BUILTIN acende ao receber 1 | Implementado e validado em software |
| LED_BUILTIN apaga ao receber 0 | Implementado e validado em software |

---

## Referências

1. Arduino, "Wire library." https://docs.arduino.cc/language-reference/en/functions/communication/wire/
2. smbus2 – documentação. https://smbus2.readthedocs.io/
3. Raspberry Pi pinout. https://pinout.xyz/
4. NXP Semiconductors, *UM10204 – I²C-bus specification and user manual*.
5. SEL0337 – Roteiro da Prática 4, Checkpoint 1, EESC/USP.
