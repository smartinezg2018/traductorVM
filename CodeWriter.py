class CodeWriter:
    """Traduce comandos VM a código Hack Assembly"""
    
    def __init__(self, output_file):
        """Abre el archivo de salida y se prepara para escribir"""
        self.output = open(output_file, 'w')
        self.current_file = ""
        self.label_counter = 0
        self.current_function = ""
        
    def setFileName(self, filename):
        """Informa al CodeWriter que la traducción de un nuevo archivo VM ha comenzado"""
        self.current_file = filename.replace('.vm', '')
    
    def writeArithmetic(self, command):
        """Escribe el código Assembly para un comando aritmético"""
        asm_code = []
        
        if command in ['add', 'sub', 'and', 'or']:
            asm_code.append('// ' + command)
            asm_code.append('@SP')
            asm_code.append('AM=M-1')  # SP--, A apunta al segundo operando
            asm_code.append('D=M')      # D = segundo operando
            asm_code.append('A=A-1')    # A apunta al primer operando
            
            if command == 'add':
                asm_code.append('M=D+M')
            elif command == 'sub':
                asm_code.append('M=M-D')
            elif command == 'and':
                asm_code.append('M=D&M')
            elif command == 'or':
                asm_code.append('M=D|M')
        
        elif command in ['neg', 'not']:
            asm_code.append('// ' + command)
            asm_code.append('@SP')
            asm_code.append('A=M-1')
            
            if command == 'neg':
                asm_code.append('M=-M')
            elif command == 'not':
                asm_code.append('M=!M')
        
        elif command in ['eq', 'gt', 'lt']:
            label_true = f"TRUE_{self.label_counter}"
            label_end = f"END_{self.label_counter}"
            self.label_counter += 1
            
            asm_code.append('// ' + command)
            asm_code.append('@SP')
            asm_code.append('AM=M-1')
            asm_code.append('D=M')
            asm_code.append('A=A-1')
            asm_code.append('D=M-D')
            asm_code.append('@' + label_true)
            
            if command == 'eq':
                asm_code.append('D;JEQ')
            elif command == 'gt':
                asm_code.append('D;JGT')
            elif command == 'lt':
                asm_code.append('D;JLT')
            
            asm_code.append('@SP')
            asm_code.append('A=M-1')
            asm_code.append('M=0')
            asm_code.append('@' + label_end)
            asm_code.append('0;JMP')
            asm_code.append('(' + label_true + ')')
            asm_code.append('@SP')
            asm_code.append('A=M-1')
            asm_code.append('M=-1')
            asm_code.append('(' + label_end + ')')
        
        self.output.write('\n'.join(asm_code) + '\n')
    
    def writePushPop(self, command, segment, index):
        """Escribe el código Assembly para comandos push/pop"""
        asm_code = []
        asm_code.append(f'// {command} {segment} {index}')
        
        if command == "C_PUSH":
            # Cargar el valor en D
            if segment == "constant":
                asm_code.append(f'@{index}')
                asm_code.append('D=A')
            elif segment in ["local", "argument", "this", "that"]:
                seg_map = {"local": "LCL", "argument": "ARG", "this": "THIS", "that": "THAT"}
                asm_code.append(f'@{seg_map[segment]}')
                asm_code.append('D=M')
                asm_code.append(f'@{index}')
                asm_code.append('A=D+A')
                asm_code.append('D=M')
            elif segment == "temp":
                asm_code.append(f'@{5 + index}')
                asm_code.append('D=M')
            elif segment == "pointer":
                addr = "THIS" if index == 0 else "THAT"
                asm_code.append(f'@{addr}')
                asm_code.append('D=M')
            elif segment == "static":
                asm_code.append(f'@{self.current_file}.{index}')
                asm_code.append('D=M')
            
            # Push D al stack
            asm_code.append('@SP')
            asm_code.append('A=M')
            asm_code.append('M=D')
            asm_code.append('@SP')
            asm_code.append('M=M+1')
        
        elif command == "C_POP":
            if segment in ["local", "argument", "this", "that"]:
                seg_map = {"local": "LCL", "argument": "ARG", "this": "THIS", "that": "THAT"}
                # Calcular dirección de destino
                asm_code.append(f'@{seg_map[segment]}')
                asm_code.append('D=M')
                asm_code.append(f'@{index}')
                asm_code.append('D=D+A')
                asm_code.append('@R13')  # Usar R13 como temporal
                asm_code.append('M=D')
                # Pop el valor
                asm_code.append('@SP')
                asm_code.append('AM=M-1')
                asm_code.append('D=M')
                # Guardar en destino
                asm_code.append('@R13')
                asm_code.append('A=M')
                asm_code.append('M=D')
            elif segment == "temp":
                asm_code.append('@SP')
                asm_code.append('AM=M-1')
                asm_code.append('D=M')
                asm_code.append(f'@{5 + index}')
                asm_code.append('M=D')
            elif segment == "pointer":
                addr = "THIS" if index == 0 else "THAT"
                asm_code.append('@SP')
                asm_code.append('AM=M-1')
                asm_code.append('D=M')
                asm_code.append(f'@{addr}')
                asm_code.append('M=D')
            elif segment == "static":
                asm_code.append('@SP')
                asm_code.append('AM=M-1')
                asm_code.append('D=M')
                asm_code.append(f'@{self.current_file}.{index}')
                asm_code.append('M=D')
        
        self.output.write('\n'.join(asm_code) + '\n')
    
    def writeLabel(self, label):
        """Escribe un label"""
        self.output.write(f'({self.current_function}${label})\n')
    
    def writeGoto(self, label):
        """Escribe un goto incondicional"""
        self.output.write(f'// goto {label}\n')
        self.output.write(f'@{self.current_function}${label}\n')
        self.output.write('0;JMP\n')
    
    def writeIf(self, label):
        """Escribe un if-goto condicional"""
        self.output.write(f'// if-goto {label}\n')
        self.output.write('@SP\n')
        self.output.write('AM=M-1\n')
        self.output.write('D=M\n')
        self.output.write(f'@{self.current_function}${label}\n')
        self.output.write('D;JNE\n')
    
    def writeFunction(self, function_name, num_locals):
        """Escribe una declaración de función"""
        self.current_function = function_name
        self.output.write(f'// function {function_name} {num_locals}\n')
        self.output.write(f'({function_name})\n')
        
        # Inicializar variables locales a 0
        for i in range(num_locals):
            self.output.write('@SP\n')
            self.output.write('A=M\n')
            self.output.write('M=0\n')
            self.output.write('@SP\n')
            self.output.write('M=M+1\n')
    
    def writeCall(self, function_name, num_args):
        """Escribe una llamada a función"""
        return_label = f"{self.current_function}$ret.{self.label_counter}"
        self.label_counter += 1
        
        self.output.write(f'// call {function_name} {num_args}\n')
        
        # Push return address
        self.output.write(f'@{return_label}\n')
        self.output.write('D=A\n')
        self.output.write('@SP\n')
        self.output.write('A=M\n')
        self.output.write('M=D\n')
        self.output.write('@SP\n')
        self.output.write('M=M+1\n')
        
        # Push LCL, ARG, THIS, THAT
        for segment in ['LCL', 'ARG', 'THIS', 'THAT']:
            self.output.write(f'@{segment}\n')
            self.output.write('D=M\n')
            self.output.write('@SP\n')
            self.output.write('A=M\n')
            self.output.write('M=D\n')
            self.output.write('@SP\n')
            self.output.write('M=M+1\n')
        
        # ARG = SP - num_args - 5
        self.output.write('@SP\n')
        self.output.write('D=M\n')
        self.output.write(f'@{num_args + 5}\n')
        self.output.write('D=D-A\n')
        self.output.write('@ARG\n')
        self.output.write('M=D\n')
        
        # LCL = SP
        self.output.write('@SP\n')
        self.output.write('D=M\n')
        self.output.write('@LCL\n')
        self.output.write('M=D\n')
        
        # goto function
        self.output.write(f'@{function_name}\n')
        self.output.write('0;JMP\n')
        
        # return label
        self.output.write(f'({return_label})\n')
    
    def writeReturn(self):
        """Escribe un return"""
        self.output.write('// return\n')
        
        # FRAME = LCL (R13)
        self.output.write('@LCL\n')
        self.output.write('D=M\n')
        self.output.write('@R13\n')
        self.output.write('M=D\n')
        
        # RET = *(FRAME - 5) (R14)
        self.output.write('@5\n')
        self.output.write('A=D-A\n')
        self.output.write('D=M\n')
        self.output.write('@R14\n')
        self.output.write('M=D\n')
        
        # *ARG = pop()
        self.output.write('@SP\n')
        self.output.write('AM=M-1\n')
        self.output.write('D=M\n')
        self.output.write('@ARG\n')
        self.output.write('A=M\n')
        self.output.write('M=D\n')
        
        # SP = ARG + 1
        self.output.write('@ARG\n')
        self.output.write('D=M+1\n')
        self.output.write('@SP\n')
        self.output.write('M=D\n')
        
        # Restaurar THAT, THIS, ARG, LCL
        segments = ['THAT', 'THIS', 'ARG', 'LCL']
        for i, segment in enumerate(segments, 1):
            self.output.write('@R13\n')
            self.output.write('D=M\n')
            self.output.write(f'@{i}\n')
            self.output.write('A=D-A\n')
            self.output.write('D=M\n')
            self.output.write(f'@{segment}\n')
            self.output.write('M=D\n')
        
        # goto RET
        self.output.write('@R14\n')
        self.output.write('A=M\n')
        self.output.write('0;JMP\n')
    
    def writeBootstrap(self):
        """Escribe el código bootstrap que inicializa el programa"""
        self.output.write('// Bootstrap code\n')
        self.output.write('@256\n')
        self.output.write('D=A\n')
        self.output.write('@SP\n')
        self.output.write('M=D\n')
        self.writeCall('Sys.init', 0)
    
    def close(self):
        """Cierra el archivo de salida"""
        self.output.close()