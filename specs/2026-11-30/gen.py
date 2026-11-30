import json, os
D = os.path.dirname(os.path.abspath(__file__))
TAIL = "\n\nFull deep-dive: https://lowlevellabs.in\n\n"
K = lambda t: {'t': 'kicker', 'text': t}
H = lambda t, s=84: {'t': 'h', 'text': t, 'size': s}
P = lambda t, s=50, at=None: dict({'t': 'p', 'text': t, 'size': s}, **({'at': at} if at else {}))

S = []

S.append(dict(slug='dma-explained', title='DMA Explained: Moving Data Without the CPU #embedded #stm32 #shorts',
 description='What DMA does in a microcontroller: the CPU sets source, destination and length, the DMA controller moves the data, and one interrupt fires when it is done. Plus the cache trap on Cortex-M7.' + TAIL + '#embedded #dma #stm32 #firmware #microcontroller #embeddedsystems',
 beats=[
  {'say': "Your CPU is wasting its time copying bytes. DMA fixes that.", 'els': [K('Microcontrollers'), H('Stop making your CPU *copy bytes*.', 96)]},
  {'say': "Without DMA, every byte from the UART goes through the CPU. Read it, store it in RAM, repeat. Thousands of times a second.",
   'els': [K('Without DMA'), {'t': 'blocks', 'rows': [['UART'], ['CPU|load + store'], ['RAM']], 'edges': [['UART', 'CPU|load + store', 'every byte'], ['CPU|load + store', 'RAM']], 'hot': ['CPU|load + store'], 'packets': True}, P('The CPU becomes a *very expensive* memcpy.')]},
  {'say': "With DMA, a separate controller moves the data straight into memory. The CPU is free to do real work.",
   'els': [K('With DMA'), {'t': 'blocks', 'rows': [['UART', 'DMA', 'RAM'], ['CPU|free to work']], 'edges': [['UART', 'DMA', 'req'], ['DMA', 'RAM', 'write']], 'hot': ['DMA'], 'packets': True}, P('Peripheral to memory, *no CPU* in the loop.')]},
  {'say': "Setup is three things: a source address, a destination address, and how many bytes.",
   'els': [K('Setup'), {'t': 'code', 'title': 'dma.c (STM32F4)', 'size': 30, 'per': 0.4, 'lines': ['DMA1_Stream5->PAR  = (uint32_t)&USART2->DR;', 'DMA1_Stream5->M0AR = (uint32_t)rx_buf;', 'DMA1_Stream5->NDTR = 64;', 'DMA1_Stream5->CR  |= DMA_SxCR_EN;']}]},
  {'say': "When it finishes, you get one interrupt for sixty four bytes, instead of sixty four interrupts.",
   'els': [K('Done'), H('*1* interrupt, not *64*.', 100), P('Transfer-complete, half-complete and error flags tell you what happened.')]},
  {'say': "The trap: with a data cache, the CPU can read stale data the DMA already replaced. Invalidate the cache first, or use a non cacheable buffer.",
   'els': [K('The trap · Cortex-M7'), {'t': 'pair', 'left': ['Cache', 'old'], 'right': ['RAM', 'new'], 'arrow': 'stale!', 'broken': 1}, P('Invalidate before reading. Clean before sending. Or use a *non-cacheable* buffer.', at=1.6)]},
 ]))

S.append(dict(slug='uart-explained', title='UART Explained in 60 Seconds: Start Bit, Data, Stop Bit #embedded #uart #shorts',
 description='How UART sends a byte with no clock wire: idle high, a start bit, 8 data bits LSB first, optional parity and a stop bit, timed by an agreed baud rate. Why 115200 baud is about 11.5 KB per second.' + TAIL + '#embedded #uart #serial #firmware #microcontroller #arduino #embeddedsystems',
 beats=[
  {'say': "UART has no clock wire. So how does the receiver know when each bit arrives?", 'els': [K('Protocols'), H('UART has *no clock*. So how does it work?', 90)]},
  {'say': "Just two wires, crossed over. T X of one chip goes to R X of the other, plus a shared ground.",
   'els': [K('Wiring'), {'t': 'blocks', 'hgap': 260, 'rows': [['MCU|TX  RX', 'Sensor|RX  TX']], 'edges': [['MCU|TX  RX', 'Sensor|RX  TX', 'TX → RX'], ['Sensor|RX  TX', 'MCU|TX  RX', 'RX ← TX']]}, P('TX goes to RX. And always connect *GND*.', at=1.8)]},
  {'say': "The line idles high. A start bit pulls it low, and that falling edge tells the receiver to start its timer.",
   'els': [K('Frame'), {'t': 'flow', 'bh': 108, 'per': 0.4, 'hot': [1], 'items': ['Idle|line high', 'Start bit|pulled low', '8 data bits|LSB first', 'Parity|optional', 'Stop bit|back high']}]},
  {'say': "Both sides agree on a baud rate, like 115200 bits per second, and sample each bit in the middle.",
   'els': [K('Baud rate'), H('Both sides agree on *115200*.', 84), P('The receiver samples each bit in the *middle*, timed from the start edge.')]},
  {'say': "Ten bits per byte, with start and stop. So 115200 baud moves about eleven and a half kilobytes per second.",
   'els': [K('Quick math'), {'t': 'code', 'size': 36, 'lines': ['115200 / 10 bits = 11520 B/s']}, P('Start + 8 data + stop = *10 bits* per byte.')]},
  {'say': "If the two clocks drift apart by more than a few percent, bits get sampled in the wrong place, and you see garbage.",
   'els': [K('The classic bug'), {'t': 'pair', 'left': ['MCU', '115200'], 'right': ['PC', '9600'], 'arrow': 'garbage', 'broken': 1}, P('Wrong baud rate or a drifting clock = *random characters*.', at=1.6)]},
 ]))

S.append(dict(slug='spi-explained', title='SPI Explained: MOSI, MISO, SCK and Chip Select #embedded #spi #shorts',
 description='How SPI works: one controller drives the clock, data shifts out on MOSI and in on MISO at the same time, and each peripheral has its own chip-select line. Fast, full duplex, but more wires than I2C.' + TAIL + '#embedded #spi #protocols #firmware #microcontroller #stm32 #embeddedsystems',
 beats=[
  {'say': "SPI is the fastest common bus on a microcontroller. Here's how it works.", 'els': [K('Protocols'), H('*SPI* in 60 seconds.', 100)]},
  {'say': "Four wires. The controller drives the clock. MOSI carries data out, MISO carries data back, and chip select picks the device.",
   'els': [K('Four wires'), {'t': 'blocks', 'hgap': 300, 'rows': [['Controller|MCU', 'Peripheral|flash']], 'edges': [['Controller|MCU', 'Peripheral|flash', 'SCK  MOSI  CS'], ['Peripheral|flash', 'Controller|MCU', 'MISO']], 'packets': True}, P('The controller *always* drives the clock.', at=2.0)]},
  {'say': "Every clock edge shifts one bit out and one bit in, at the same time. It's like two shift registers in a loop.",
   'els': [K('Full duplex'), {'t': 'blocks', 'hgap': 260, 'rows': [['Shift reg|MCU', 'Shift reg|device']], 'edges': [['Shift reg|MCU', 'Shift reg|device', 'MOSI'], ['Shift reg|device', 'Shift reg|MCU', 'MISO']], 'packets': True}, P('To *read* a byte, you must *send* one. Usually a dummy 0xFF.', at=2.0)]},
  {'say': "More devices? Share the clock and data lines, but give each one its own chip select.",
   'els': [K('Multiple devices'), {'t': 'blocks', 'rows': [['MCU'], ['Flash|CS0', 'Display|CS1', 'Sensor|CS2']], 'edges': [['MCU', 'Flash|CS0'], ['MCU', 'Display|CS1'], ['MCU', 'Sensor|CS2']]}, P('Only the device with CS *low* listens.', at=2.2)]},
  {'say': "Four modes set the clock polarity and phase. If data looks shifted by one bit, check the mode first.",
   'els': [K('CPOL / CPHA'), H('4 modes. *Match the datasheet.*', 80), P('Wrong mode = data shifted by one bit, or *all zeros*.')]},
  {'say': "Use SPI for flash, displays and fast sensors. Tens of megahertz, but one extra wire per device.",
   'els': [K('Use SPI for'), {'t': 'bullets', 'mark': '✓', 'items': ['*Flash* and SD cards', '*Displays*', 'Fast *ADCs* and sensors']}]},
 ]))

S.append(dict(slug='i2c-explained', title='I2C Explained: Two Wires, Many Devices #embedded #i2c #shorts',
 description='How I2C talks to many devices on two wires: open-drain SDA and SCL with pull-up resistors, a start condition, a 7-bit address, ACK/NACK after every byte, and a stop condition.' + TAIL + '#embedded #i2c #protocols #firmware #microcontroller #arduino #embeddedsystems',
 beats=[
  {'say': "I 2 C connects dozens of chips, sensors, E E PROMs and clocks, with just two wires. Here's the trick.", 'els': [K('Protocols'), H('Dozens of chips. *Two wires.*', 96)]},
  {'say': "Every device shares the same two lines: S D A for data, and S C L for the clock. Each chip has its own seven bit address, so the controller simply calls out who it wants to talk to.",
   'els': [K('The bus'), {'t': 'blocks', 'rows': [['MCU|controller'], ['Temp|0x48', 'EEPROM|0x50', 'RTC|0x68']], 'edges': [['MCU|controller', 'Temp|0x48'], ['MCU|controller', 'EEPROM|0x50'], ['MCU|controller', 'RTC|0x68']]}, P('Same two wires. A *7-bit address* picks the chip.', at=2.2)]},
  {'say': "Devices never drive the line high. They only pull it low, and pull-up resistors bring it back up. That's open drain.",
   'els': [K('Open drain'), {'t': 'blocks', 'rows': [['3.3 V'], ['Pull-up|4.7 kΩ'], ['SDA line|any device pulls low']], 'edges': [['3.3 V', 'Pull-up|4.7 kΩ'], ['Pull-up|4.7 kΩ', 'SDA line|any device pulls low']], 'hot': ['Pull-up|4.7 kΩ']}, P('No pull-ups? The bus *never* goes high.', at=2.0)]},
  {'say': "A transaction starts with a start condition, then the address and a read or write bit. The device answers with an ACK.",
   'els': [K('One transaction'), {'t': 'flow', 'bh': 108, 'per': 0.4, 'hot': [2], 'items': ['START|SDA falls, SCL high', 'Address + R/W|7 bits + 1', 'ACK|device pulls SDA low', 'Data bytes|ACK after each', 'STOP|SDA rises, SCL high']}]},
  {'say': "No ACK? It's almost always one of three things: the wrong address, often a seven bit versus eight bit mix up, missing pull up resistors, or a chip that isn't powered. Check those first.",
   'els': [K('Debugging'), {'t': 'bullets', 'mark': '✗', 'items': ['Wrong *address* (7-bit vs 8-bit)', 'Missing *pull-ups*', 'Device not *powered*']}]},
 ]))

S.append(dict(slug='struct-padding', title='Why sizeof(struct) Is Bigger Than You Think #embedded #cprogramming #shorts',
 description='Struct padding in C: the compiler aligns each member to its natural boundary, so a struct with char, int, char can be 12 bytes instead of 6. Reorder members largest-first to save RAM, and be careful with packed.' + TAIL + '#embedded #cprogramming #embeddedc #firmware #memory #interviewprep',
 beats=[
  {'say': "Three fields, six bytes of data. So why does size of say twelve? The answer is padding, and it's a favourite interview question.", 'els': [K('Embedded C'), H('6 bytes of data. *sizeof = 12.*', 90)]},
  {'say': "Here's the struct. A char, a four byte int, and another char.",
   'els': [K('The struct'), {'t': 'code', 'size': 36, 'per': 0.3, 'lines': ['struct sensor {', '    char  id;      // 1', '    int   value;   // 4', '    char  flags;   // 1', '};  // sizeof = 12 (typical 32-bit)']}]},
  {'say': "The CPU wants a four byte int on a four byte boundary. So the compiler inserts three padding bytes after the first char, and three more at the end.",
   'els': [K('Padding'), {'t': 'blocks', 'bh': 110, 'rows': [['id|1 byte', 'pad|3 bytes'], ['value|4 bytes'], ['flags|1 byte', 'pad |3 bytes']], 'hot': ['pad|3 bytes', 'pad |3 bytes']}, P('*6 bytes* wasted out of 12.', at=2.2)]},
  {'say': "The fix is free. Order members from largest to smallest, so the small ones pack together at the end. Now it's eight bytes. Across an array of a thousand structs, that's four kilobytes of RAM saved.",
   'els': [K('The fix'), {'t': 'code', 'size': 36, 'good': [1], 'lines': ['struct sensor {', '    int   value;', '    char  id;', '    char  flags;', '};  // sizeof = 8']}, P('Largest first. *4 bytes* saved per struct.')]},
  {'say': "Packed structs remove all padding, but unaligned access can be slower, or even fault on a Cortex M zero.",
   'els': [K('What about packed?'), {'t': 'pair', 'left': ['packed', '6 bytes'], 'right': ['Cortex-M0', 'fault'], 'arrow': 'unaligned', 'broken': 1}, P('Use *packed* only for wire formats and file headers.', at=1.6)]},
 ]))

S.append(dict(slug='endianness', title='Little Endian vs Big Endian: The Bug in Your Byte Order #embedded #shorts',
 description='Endianness explained: little endian stores the least significant byte first (ARM Cortex-M, x86), big endian stores the most significant first (network byte order). Where it bites: networking, CAN, and binary files.' + TAIL + '#embedded #endianness #cprogramming #networking #firmware #interviewprep',
 beats=[
  {'say': "You send 0x12345678 over the network, and the other side reads 0x78563412. Welcome to endianness.", 'els': [K('Interview favourite'), H('You sent *0x12345678*. They got *0x78563412*.', 82)]},
  {'say': "Little endian stores the smallest byte first, at the lowest address. ARM Cortex M and x86 work this way.",
   'els': [K('Little endian'), {'t': 'blocks', 'bh': 110, 'hgap': 30, 'rows': [['0x78|addr+0', '0x56|addr+1', '0x34|addr+2', '0x12|addr+3']], 'hot': ['0x78|addr+0']}, P('Least significant byte *first*. ARM Cortex-M, x86.', at=1.4)]},
  {'say': "Big endian stores the biggest byte first. Network protocols use it, so it's called network byte order.",
   'els': [K('Big endian'), {'t': 'blocks', 'bh': 110, 'hgap': 30, 'rows': [['0x12|addr+0', '0x34|addr+1', '0x56|addr+2', '0x78|addr+3']], 'hot': ['0x12|addr+0']}, P('Most significant byte *first*. TCP/IP, many file formats.', at=1.4)]},
  {'say': "Check it in two lines. Store a one in a thirty two bit integer, and look at the byte at the lowest address. If it's one, you're on a little endian machine.",
   'els': [K('Detect it'), {'t': 'code', 'size': 36, 'lines': ['uint32_t x = 1;', 'bool little = *(uint8_t *)&x == 1;']}]},
  {'say': "Never cast a byte buffer straight to an int. Convert explicitly with h t o n l and n t o h l, or assemble the value with shifts. Shifts give the same result on every CPU, whatever its byte order.",
   'els': [K('The fix'), {'t': 'code', 'size': 32, 'good': [0, 1], 'lines': ['uint32_t v = (b[0] << 24) | (b[1] << 16)', '           | (b[2] << 8)  |  b[3];']}, P('Explicit shifts work on *any* CPU.')]},
 ]))

S.append(dict(slug='circular-buffer', title='The Ring Buffer Every Firmware Engineer Uses #embedded #uart #shorts',
 description='The circular (ring) buffer: a fixed array with a head index written by the UART interrupt and a tail index read by main. No malloc, no copying, and with a power-of-two size the wrap-around is a single AND.' + TAIL + '#embedded #ringbuffer #uart #firmware #datastructures #embeddedc',
 beats=[
  {'say': "Your UART interrupt receives bytes faster than main can handle them. You need a ring buffer.", 'els': [K('Data structures'), H('The *ring buffer* every firmware uses.', 88)]},
  {'say': "The interrupt writes at the head. Main reads from the tail. Neither waits for the other.",
   'els': [K('Producer and consumer'), {'t': 'blocks', 'rows': [['UART ISR|producer', 'Ring buffer', 'main()|consumer']], 'edges': [['UART ISR|producer', 'Ring buffer', 'head'], ['Ring buffer', 'main()|consumer', 'tail']], 'hot': ['Ring buffer'], 'packets': True}]},
  {'say': "When the head reaches the end of the array, it wraps around to zero. A fixed array, used forever. No malloc.",
   'els': [K('Wrap around'), {'t': 'blocks', 'bh': 100, 'rows': [['[0]', '[1]', '[2]'], ['[5]', '[4]', '[3]']], 'edges': [['[0]', '[1]'], ['[1]', '[2]'], ['[2]', '[3]'], ['[3]', '[4]'], ['[4]', '[5]'], ['[5]', '[0]']], 'hot': ['[0]']}, P('After the last slot, back to *zero*.', at=3.2)]},
  {'say': "Make the size a power of two, and the wrap is a single AND instead of a slow divide.",
   'els': [K('The fast trick'), {'t': 'code', 'size': 34, 'good': [3], 'lines': ['#define SIZE 64   // power of 2', '', 'buf[head] = byte;', 'head = (head + 1) & (SIZE - 1);']}]},
  {'say': "Empty when head equals tail. Full when head plus one equals tail. Keep one slot free, and you never confuse the two.",
   'els': [K('Empty vs full'), {'t': 'bullets', 'items': ['Empty: *head == tail*', 'Full: *head + 1 == tail*', 'One slot always left free']}]},
 ]))

S.append(dict(slug='watchdog-timer', title='The Watchdog Timer: Your Firmware\'s Last Line of Defense #embedded #shorts',
 description='How a watchdog timer works: a hardware counter that resets the chip unless firmware refreshes it in time. Why you should only kick it when the system is really healthy, and the difference between an independent and a window watchdog.' + TAIL + '#embedded #watchdog #firmware #stm32 #reliability #embeddedsystems',
 beats=[
  {'say': "Your device froze in the field, and nobody is there to press reset. That's what the watchdog is for.", 'els': [K('Reliability'), H('Frozen in the field. *Nobody* to press reset.', 88)]},
  {'say': "The watchdog is a hardware counter running on its own clock. If it reaches zero, it resets the whole chip.",
   'els': [K('How it works'), {'t': 'blocks', 'rows': [['LSI clock|own oscillator'], ['Watchdog|counting down'], ['RESET|whole chip']], 'edges': [['LSI clock|own oscillator', 'Watchdog|counting down'], ['Watchdog|counting down', 'RESET|whole chip', 'reaches 0']], 'hot': ['RESET|whole chip']}]},
  {'say': "Healthy firmware refreshes it in time. We call that kicking the dog. If the code hangs, the kicks stop, and the chip reboots.",
   'els': [K('Kick the dog'), {'t': 'blocks', 'hgap': 220, 'rows': [['main loop', 'Watchdog'], ['Hang!|no more kicks', 'Reset']], 'edges': [['main loop', 'Watchdog', 'kick'], ['Hang!|no more kicks', 'Reset', 'timeout']], 'hot': ['Reset']}]},
  {'say': "The mistake: kicking it from a timer interrupt. The interrupt keeps running while your main loop is stuck, so it never resets.",
   'els': [K('The mistake'), {'t': 'code', 'size': 34, 'bad': [1], 'lines': ['void TIM2_IRQHandler(void) {', '    IWDG->KR = 0xAAAA;  // kick', '}']}, P('The ISR stays alive while main is *stuck*.', at=1.8)]},
  {'say': "Kick it only after every important task has checked in. A window watchdog also resets you for kicking too early.",
   'els': [K('Do it right'), {'t': 'bullets', 'mark': '✓', 'items': ['Kick from *main*, after all tasks report healthy', '*Window* watchdog: too early also resets', 'Log the reset cause at boot']}]},
 ]))

S.append(dict(slug='debouncing', title='Why Your Button Press Counts 5 Times: Switch Debouncing #embedded #shorts',
 description='Mechanical switches bounce for a few milliseconds, so one press looks like many. Fix it in hardware with an RC filter, or in firmware by sampling and only accepting a state that stays stable for about 10 to 20 ms.' + TAIL + '#embedded #debounce #gpio #arduino #firmware #electronics',
 beats=[
  {'say': "You press the button once, and your counter jumps by five. The button isn't broken, and neither is your code. The contacts are bouncing.", 'els': [K('GPIO'), H('One press. Counter jumps by *5*.', 96)]},
  {'say': "Metal contacts bounce for a few milliseconds when they close. Your fast microcontroller sees every bounce as a new press.",
   'els': [K('What really happens'), {'t': 'blocks', 'rows': [['Button|metal contacts'], ['Bounce|~1-10 ms of noise'], ['GPIO|sees 5 edges']], 'edges': [['Button|metal contacts', 'Bounce|~1-10 ms of noise'], ['Bounce|~1-10 ms of noise', 'GPIO|sees 5 edges']], 'hot': ['Bounce|~1-10 ms of noise']}]},
  {'say': "Hardware fix: a resistor and capacitor smooth the edge, and a Schmitt trigger input cleans it up.",
   'els': [K('Fix 1 · hardware'), {'t': 'blocks', 'rows': [['Button', 'RC filter', 'Schmitt|input']], 'edges': [['Button', 'RC filter'], ['RC filter', 'Schmitt|input']], 'hot': ['RC filter']}, P('Smooth the edge, then *square* it up.', at=1.6)]},
  {'say': "Firmware fix: sample the pin every millisecond, and only accept a new state once it's been stable for about twenty samples.",
   'els': [K('Fix 2 · firmware'), {'t': 'code', 'size': 32, 'per': 0.3, 'lines': ['// called every 1 ms', 'if (pin != last) { count = 0; last = pin; }', 'else if (++count == 20) state = pin;']}]},
  {'say': "Avoid putting a delay inside the button interrupt. It blocks everything else, and counting raw edges still gets fooled. Sample the pin on a regular timer tick instead. It's cheap, predictable, and works for every button.",
   'els': [K('Avoid'), {'t': 'bullets', 'mark': '✗', 'items': ['*delay()* inside the button handler', 'Counting raw *edge interrupts*']}, P('Sample on a *timer tick*. Cheap and reliable.')]},
 ]))

S.append(dict(slug='interview-memory-sections', title='Text, Data, BSS, Heap, Stack: Where Your Variables Live #embedded #shorts',
 description='The memory layout of a C program on a microcontroller: code and constants in flash (.text, .rodata), initialised globals in .data, zeroed globals in .bss, then the heap growing up and the stack growing down in RAM.' + TAIL + '#embedded #cprogramming #memory #firmware #interviewprep #embeddedc',
 beats=[
  {'say': "Interview question: where does each variable in your program actually live?", 'els': [K('Interview favourite'), H('Where does each variable *live*?', 92)]},
  {'say': "Code and constants live in flash, in the text and read only data sections. They never change.",
   'els': [K('Flash'), {'t': 'blocks', 'rows': [['.text|code'], ['.rodata|const tables, strings']], 'hot': ['.text|code']}, P('Read-only. Survives power off.', at=1.2)]},
  {'say': "In RAM: data holds initialized globals, B S S holds globals that start at zero. Then the heap grows up, and the stack grows down.",
   'els': [K('RAM'), {'t': 'blocks', 'bh': 100, 'vgap': 70, 'rows': [['.data|int x = 5;'], ['.bss|static int y;'], ['heap|grows up ↑'], ['stack|grows down ↓']], 'hot': ['stack|grows down ↓']}]},
  {'say': "Local variables go on the stack. Malloc goes on the heap. Static locals go in data or B S S, not the stack.",
   'els': [K('Quick quiz'), {'t': 'code', 'size': 32, 'per': 0.35, 'lines': ['const int k = 3;     // .rodata', 'int g = 7;           // .data', 'static int s;        // .bss', 'void f(void) {', '    int local;       // stack', '    p = malloc(8);   // heap', '}']}]},
  {'say': "If the stack and heap grow into each other, you corrupt memory silently. Size your stack, and avoid malloc where you can.",
   'els': [K('The danger'), {'t': 'pair', 'left': ['heap', '↑'], 'right': ['stack', '↓'], 'arrow': 'collision', 'broken': 1}, P('No MMU to stop it. Memory gets *silently* corrupted.', at=1.6)]},
 ]))


# ---- extra explanation beats (inserted before the last content beat end) ----
X = {
 'dma-explained': (4, {'say': "Most DMA controllers also support circular mode. When the buffer fills, it wraps to the start automatically, perfect for continuous ADC sampling or a UART receive stream that never stops.",
   'els': [K('Circular mode'), {'t': 'blocks', 'rows': [['ADC', 'DMA|circular', 'Buffer|wraps']], 'edges': [['ADC', 'DMA|circular'], ['DMA|circular', 'Buffer|wraps']], 'hot': ['DMA|circular'], 'packets': True}, P('Half-complete interrupt: process one half while DMA fills the *other*.', at=1.8)]}),
 'uart-explained': (5, {'say': "On a microcontroller, the UART hardware does all of this for you. You write a byte to the data register, and a shift register clocks it out, bit by bit, at the baud rate.",
   'els': [K('Inside the MCU'), {'t': 'blocks', 'rows': [['Your code|writes DR', 'Shift reg|TX', 'TX pin']], 'edges': [['Your code|writes DR', 'Shift reg|TX'], ['Shift reg|TX', 'TX pin', 'bits']], 'hot': ['Shift reg|TX'], 'packets': True}]}),
 'spi-explained': (5, {'say': "Compared to I 2 C, SPI is faster and simpler, with no addresses and no acknowledgements. The cost is more wires, and no built in way to know if the device even heard you.",
   'els': [K('SPI vs I2C'), {'t': 'bullets', 'items': ['SPI: *faster*, full duplex, no addressing', 'I2C: *2 wires*, many devices, ACK per byte', 'SPI has no ACK: verify with a *read-back*']}]}),
 'i2c-explained': (4, {'say': "Because the lines are open drain, any device can hold the clock low to say wait, I'm not ready. That's called clock stretching, and some controllers don't support it.",
   'els': [K('Clock stretching'), {'t': 'blocks', 'hgap': 220, 'rows': [['Controller|drives SCL', 'Slow sensor|holds SCL low']], 'edges': [['Slow sensor|holds SCL low', 'Controller|drives SCL', 'wait!']], 'hot': ['Slow sensor|holds SCL low']}, P('The controller *waits* until SCL is released.', at=1.8)]}),
 'struct-padding': (4, {'say': "Why does the CPU care? An aligned four byte load is one bus access. A misaligned one can take two accesses, or trap. Padding trades a few bytes of RAM for speed and safety.",
   'els': [K('Why align?'), {'t': 'blocks', 'rows': [['Aligned|1 bus access'], ['Misaligned|2 accesses or a fault']], 'hot': ['Misaligned|2 accesses or a fault']}, P('Padding = a little RAM for *speed and safety*.', at=1.4)]}),
 'endianness': (3, {'say': "Where it bites: network packets, CAN frames, sensor registers, and binary files. Any time bytes leave your CPU, the other side might not agree on the order.",
   'els': [K('Where it bites'), {'t': 'blocks', 'rows': [['MCU|little endian'], ['Network|big endian', 'File|spec decides']], 'edges': [['MCU|little endian', 'Network|big endian', 'swap'], ['MCU|little endian', 'File|spec decides']], 'hot': ['Network|big endian']}]}),
 'circular-buffer': (4, {'say': "Why is it safe without a lock? With one producer and one consumer, the interrupt only writes the head, and main only writes the tail. Mark both indexes volatile, and keep them a single word, so updates are atomic.",
   'els': [K('Lock-free'), {'t': 'blocks', 'hgap': 200, 'rows': [['ISR|writes head', 'main()|writes tail']], 'hot': ['ISR|writes head', 'main()|writes tail']}, P('One writer per index. *volatile*, word-sized, no lock needed.', at=1.4)]}),
 'watchdog-timer': (4, {'say': "After a watchdog reset, read the reset flags at boot. Knowing it was the watchdog, and how often, is your best clue to a hang you could never reproduce on your desk.",
   'els': [K('After the reset'), {'t': 'code', 'size': 34, 'lines': ['if (RCC->CSR & RCC_CSR_IWDGRSTF) {', '    log_event(WDG_RESET);', '}', 'RCC->CSR |= RCC_CSR_RMVF; // clear']}]}),
 'debouncing': (4, {'say': "A common software approach: shift the pin reading into a byte every millisecond. When the byte becomes all ones, or all zeros, the button has truly settled.",
   'els': [K('Shift-register debounce'), {'t': 'code', 'size': 34, 'lines': ['hist = (hist << 1) | pin;', 'if (hist == 0xFF) pressed  = true;', 'if (hist == 0x00) pressed  = false;']}, P('8 identical samples in a row = *stable*.')]}),
 'interview-memory-sections': (4, {'say': "And the start up code is what fills these sections. It copies data from flash into RAM, and zeroes B S S, before main is ever called.",
   'els': [K('Who sets it up?'), {'t': 'blocks', 'rows': [['FLASH|.data init values', 'RAM|.data']], 'edges': [['FLASH|.data init values', 'RAM|.data', 'copy']], 'hot': ['RAM|.data']}, P('Startup code: copy *.data*, zero *.bss*, then call main().', at=1.6)]}),
}
for s in S:
    i, b = X[s['slug']]; s['beats'].insert(i, b)

for s in S:
    json.dump(s, open(os.path.join(D, s['slug'] + '.json'), 'w'), indent=1, ensure_ascii=False)
    words = sum(len(b['say'].split()) for b in s['beats'])
    print(f"{s['slug']:28} beats={len(s['beats'])} words={words} title={len(s['title'])}")
