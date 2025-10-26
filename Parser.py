class Parser:
    """Maneja el análisis de un archivo .vm"""
    
    def __init__(self, input_file): 
        """Abre el archivo de entrada y se prepara para analizarlo"""
        with open(input_file, 'r') as f:
            self.lines = f.readlines()
        self.current_command = ""
        self.current_line = 0
        
    def hasMoreCommands(self):
        """¿Hay más comandos en la entrada?"""
        return self.current_line < len(self.lines)
    
    def advance(self):
        """Lee el siguiente comando y lo hace el comando actual"""
        while self.hasMoreCommands():
            line = self.lines[self.current_line].strip()
            self.current_line += 1
            
            # Eliminar comentarios
            if '//' in line:
                line = line[:line.index('//')]
            line = line.strip()
            
            # Ignorar líneas vacías
            if line:
                self.current_command = line
                return
        
        self.current_command = ""
    
    def commandType(self):
        """Retorna el tipo del comando actual"""
        if not self.current_command:
            return None
            
        parts = self.current_command.split()
        cmd = parts[0]
        
        arithmetic_commands = ['add', 'sub', 'neg', 'eq', 'gt', 'lt', 'and', 'or', 'not']
        
        if cmd in arithmetic_commands:
            return "C_ARITHMETIC"
        elif cmd == "push":
            return "C_PUSH"
        elif cmd == "pop":
            return "C_POP"
        elif cmd == "label":
            return "C_LABEL"
        elif cmd == "goto":
            return "C_GOTO"
        elif cmd == "if-goto":
            return "C_IF"
        elif cmd == "function":
            return "C_FUNCTION"
        elif cmd == "call":
            return "C_CALL"
        elif cmd == "return":
            return "C_RETURN"
        
        return None
    
    def arg1(self):
        """Retorna el primer argumento del comando actual"""
        parts = self.current_command.split()
        
        if self.commandType() == "C_ARITHMETIC":
            return parts[0]
        elif self.commandType() == "C_RETURN":
            return None
        else:
            return parts[1] if len(parts) > 1 else None
    
    def arg2(self):
        """Retorna el segundo argumento del comando actual"""
        parts = self.current_command.split()
        
        cmd_type = self.commandType()
        if cmd_type in ["C_PUSH", "C_POP", "C_FUNCTION", "C_CALL"]:
            return int(parts[2]) if len(parts) > 2 else None
        
        return None