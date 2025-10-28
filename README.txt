# Explicación Completa del Traductor de VM a Hack Assembly
## Proyecto 8 - Nand2Tetris

---

## 📋 ¿Qué hace este proyecto?

Este proyecto implementa un **traductor** que convierte código de **Máquina Virtual (VM)** a **código Assembly de Hack**. Específicamente, traduce un programa que calcula la suma de una serie matemática usando funciones anidadas.

### La serie que calcula:
```
Σ(i² + 1) desde i=0 hasta n
```

Por ejemplo, si n=5:
- i=0: 0² + 1 = 1
- i=1: 1² + 1 = 2
- i=2: 2² + 1 = 5
- i=3: 3² + 1 = 10
- i=4: 4² + 1 = 17
- i=5: 5² + 1 = 26
- **Suma total = 61** ✅

---

## 🗂️ Estructura del Proyecto

```
Parcial/
│
├── Parser.py              # Analiza comandos VM
├── CodeWriter.py          # Genera código Assembly
├── VMTranslator.py        # Programa principal
│
└── NestedSum/
    ├── Main.vm            # Funciones principales
    ├── Sys.vm             # Función de inicialización
    └── NestedSum.asm      # Código generado (salida)
```

---

## 🔧 Componentes del Traductor

### 1. **Parser.py** - El Analizador

**¿Qué hace?**
- Lee archivos `.vm` línea por línea
- Identifica el tipo de cada comando VM
- Extrae los argumentos de cada comando

**Métodos principales:**
- `hasMoreCommands()`: ¿Quedan más comandos por leer?
- `advance()`: Lee el siguiente comando
- `commandType()`: Identifica el tipo (C_PUSH, C_POP, C_FUNCTION, C_CALL, etc.)
- `arg1()`: Retorna el primer argumento
- `arg2()`: Retorna el segundo argumento

**Ejemplo:**
```
Comando VM: push constant 5

Parser identifica:
- Tipo: C_PUSH
- arg1: "constant"
- arg2: 5
```

---

### 2. **CodeWriter.py** - El Generador

**¿Qué hace?**
- Traduce cada comando VM a instrucciones Assembly de Hack
- Genera código para operaciones aritméticas, manejo de stack, funciones, etc.

**Métodos principales:**

#### Operaciones Aritméticas
- `writeArithmetic(command)`: Traduce add, sub, neg, eq, gt, lt, and, or, not

**Ejemplo:**
```
VM: add

Assembly generado:
@SP
AM=M-1      // SP--, A apunta al segundo operando
D=M         // D = segundo operando
A=A-1       // A apunta al primer operando
M=D+M       // primer_operando = primer_operando + segundo_operando
```

#### Push/Pop
- `writePushPop(command, segment, index)`: Maneja push/pop para todos los segmentos

**Ejemplo:**
```
VM: push constant 5

Assembly generado:
@5
D=A         // D = 5
@SP
A=M         // A apunta a la cima del stack
M=D         // *SP = 5
@SP
M=M+1       // SP++
```

#### Control de Flujo
- `writeLabel(label)`: Crea etiquetas
- `writeGoto(label)`: Salto incondicional
- `writeIf(label)`: Salto condicional

#### Funciones (Lo nuevo del Proyecto 8)
- `writeFunction(name, numLocals)`: Define una función
- `writeCall(name, numArgs)`: Llama a una función
- `writeReturn()`: Retorna de una función

**Ejemplo de llamada a función:**
```
VM: call Main.square 1

Assembly generado:
1. Push dirección de retorno
2. Push LCL, ARG, THIS, THAT (guardar contexto)
3. ARG = SP - numArgs - 5
4. LCL = SP
5. goto Main.square
6. (etiqueta de retorno)
```

---

### 3. **VMTranslator.py** - El Coordinador

**¿Qué hace?**
- Lee todos los archivos `.vm` de un directorio
- Usa Parser para analizar cada comando
- Usa CodeWriter para generar el Assembly correspondiente
- Genera el código bootstrap que inicializa el programa

**Flujo de ejecución:**
1. Recibe la ruta del directorio (NestedSum)
2. Encuentra todos los archivos .vm
3. Crea el archivo de salida .asm
4. Escribe el código bootstrap
5. Traduce cada archivo .vm secuencialmente
6. Cierra el archivo de salida

---

## 📝 Los Archivos VM

### **Main.vm** - Las funciones principales

#### **Main.computeSum**
- **Entrada**: n (argumento)
- **Variables locales**: suma (local 0), contador i (local 1)
- **Lógica**:
  1. Inicializa suma = 0, i = 0
  2. Mientras i ≤ n:
     - Calcula i² llamando a Main.square
     - Suma 1 llamando a Main.addOne
     - Acumula en suma
     - Incrementa i
  3. Retorna suma

#### **Main.square**
- **Entrada**: x (argumento)
- **Variables locales**: resultado (local 0), contador (local 1)
- **Lógica**: Calcula x² mediante suma repetida (x + x + x... x veces)
- **Retorna**: x²

#### **Main.addOne**
- **Entrada**: x (argumento)
- **Lógica**: Suma 1 usando operación aritmética básica
- **Retorna**: x + 1

---

### **Sys.vm** - Inicialización

#### **Sys.init**
- Primera función que se ejecuta (llamada por bootstrap)
- Inicializa n = 5
- Llama a Main.computeSum
- Entra en loop infinito (estándar en Nand2Tetris)

---

## 🚀 Cómo Usar el Traductor

### Paso 1: Preparar archivos
```
Coloca Parser.py, CodeWriter.py, VMTranslator.py en una carpeta
Crea subcarpeta NestedSum/ con Main.vm y Sys.vm
```

### Paso 2: Ejecutar traductor
```bash
python VMTranslator.py NestedSum
```

### Paso 3: Verificar salida
```
Se genera: NestedSum/NestedSum.asm
```

### Paso 4: Probar en CPU Emulator
```
1. Abrir CPU Emulator de Nand2Tetris
2. Cargar NestedSum.asm
3. Ejecutar (Run)
4. Verificar resultado = 61 en el stack
```

---

## 🧠 Conceptos Clave

### **Stack (Pila)**
- Estructura de datos LIFO (Last In, First Out)
- Crece desde la dirección 256
- SP (Stack Pointer) apunta a la siguiente posición libre

### **Segmentos de Memoria**
- **local**: Variables locales de la función actual
- **argument**: Argumentos pasados a la función
- **constant**: Valores constantes
- **temp**: Almacenamiento temporal (direcciones 5-12)
- **pointer**: Acceso a THIS y THAT
- **static**: Variables globales del archivo

### **Frame de Función**
Cuando se llama a una función, se crea un "frame" en el stack:
```
[argumentos]
[dirección de retorno]
[LCL anterior]
[ARG anterior]
[THIS anterior]
[THAT anterior]
[variables locales]
```

### **Bootstrap Code**
Código que se ejecuta al inicio del programa:
- Inicializa SP = 256
- Llama a Sys.init
- Establece el punto de entrada del programa

---

## 🎯 Por qué funciona

1. **Parser** lee y entiende cada comando VM
2. **CodeWriter** traduce a Assembly manteniendo la semántica
3. **VMTranslator** coordina todo el proceso
4. El código Assembly generado ejecuta la misma lógica que el código VM original

### Equivalencia VM ↔ Assembly

**VM (alto nivel):**
```
push constant 5
push constant 3
add
```

**Assembly (bajo nivel):**
```
@5
D=A
@SP
A=M
M=D
@SP
M=M+1
@3
D=A
@SP
A=M
M=D
@SP
M=M+1
@SP
AM=M-1
D=M
A=A-1
M=D+M
```

Ambos hacen lo mismo: 5 + 3 = 8

---

## ✅ Verificación de Funcionamiento

### Indicadores de que funciona correctamente:

1. **El traductor ejecuta sin errores**
   ```
   Traduciendo NestedSum\Main.vm...
   Traduciendo NestedSum\Sys.vm...
   Traducción completada: NestedSum\NestedSum.asm
   ```

2. **El archivo .asm contiene:**
   - Código bootstrap
   - Labels de funciones: (Sys.init), (Main.computeSum), etc.
   - Código Assembly para cada comando VM
   - Comentarios indicando comandos VM originales

3. **En CPU Emulator:**
   - SP inicia en 256
   - El programa ejecuta sin errores
   - El resultado final es 61 (para n=5)
   - La mayoría de la RAM queda en 0 (normal)

---

## 🐛 Solución de Problemas Comunes

### Error: "No module named Parser"
- **Causa**: Los archivos .py no están en el mismo directorio
- **Solución**: Coloca Parser.py, CodeWriter.py, VMTranslator.py juntos

### Error: "No se encontraron archivos .vm"
- **Causa**: El directorio NestedSum no existe o está vacío
- **Solución**: Crea NestedSum/ y agrega Main.vm y Sys.vm

### Resultado incorrecto (no da 61)
- **Causa**: Math.multiply no está disponible
- **Solución**: Ya está resuelto - Main.square usa suma repetida

### El programa no se detiene en CPU Emulator
- **Causa**: Sys.init tiene un loop infinito al final (es correcto)
- **Solución**: Dale "Stop". El resultado ya está calculado antes del loop

---

##  Referencias

- **Nand2Tetris Capítulo 7**: VM I (Push/Pop, Aritmética)
- **Nand2Tetris Capítulo 8**: VM II (Funciones, Control de flujo)
- **Hack Assembly Language**: Lenguaje ensamblador de la computadora Hack

---

##  Conclusión

Este proyecto demuestra:
-  Comprensión de arquitectura de VM
-  Traducción de alto nivel a bajo nivel
-  Manejo de funciones y llamadas
-  Gestión de stack y memoria
-  Implementación de un compilador básico

**El resultado: Un traductor funcional que convierte código VM legible en código Assembly ejecutable en la plataforma Hack.** 🚀

---

*Proyecto desarrollado para Nand2Tetris - Proyecto 8*
*Fecha: Octubre 2025*
