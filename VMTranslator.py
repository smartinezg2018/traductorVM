import sys
import os
from pathlib import Path

# Importar las clases Parser y CodeWriter
# (Asume que están en el mismo directorio)
from Parser import Parser
from CodeWriter import CodeWriter


def translate_file(vm_file, code_writer):
    """Traduce un archivo VM individual"""
    parser = Parser(vm_file)
    code_writer.setFileName(os.path.basename(vm_file))
    
    while parser.hasMoreCommands():
        parser.advance()
        
        if not parser.current_command:
            continue
        
        cmd_type = parser.commandType()
        
        if cmd_type == "C_ARITHMETIC":
            code_writer.writeArithmetic(parser.arg1())
        
        elif cmd_type in ["C_PUSH", "C_POP"]:
            code_writer.writePushPop(cmd_type, parser.arg1(), parser.arg2())
        
        elif cmd_type == "C_LABEL":
            code_writer.writeLabel(parser.arg1())
        
        elif cmd_type == "C_GOTO":
            code_writer.writeGoto(parser.arg1())
        
        elif cmd_type == "C_IF":
            code_writer.writeIf(parser.arg1())
        
        elif cmd_type == "C_FUNCTION":
            code_writer.writeFunction(parser.arg1(), parser.arg2())
        
        elif cmd_type == "C_CALL":
            code_writer.writeCall(parser.arg1(), parser.arg2())
        
        elif cmd_type == "C_RETURN":
            code_writer.writeReturn()


def main():
    if len(sys.argv) != 2:
        print("Uso: python VMTranslator.py <archivo.vm o directorio>")
        sys.exit(1)
    
    input_path = sys.argv[1]
    
    # Determinar si es un archivo o directorio
    if os.path.isfile(input_path):
        # Un solo archivo
        if not input_path.endswith('.vm'):
            print("Error: El archivo debe tener extensión .vm")
            sys.exit(1)
        
        output_file = input_path.replace('.vm', '.asm')
        vm_files = [input_path]
        
    elif os.path.isdir(input_path):
        # Directorio con múltiples archivos
        dir_name = os.path.basename(input_path.rstrip('/\\'))
        output_file = os.path.join(input_path, dir_name + '.asm')
        
        # Buscar todos los archivos .vm en el directorio
        vm_files = [os.path.join(input_path, f) for f in os.listdir(input_path) 
                    if f.endswith('.vm')]
        
        if not vm_files:
            print(f"Error: No se encontraron archivos .vm en {input_path}")
            sys.exit(1)
        
        # Ordenar para que Sys.vm sea traducido primero si existe
        vm_files.sort(key=lambda x: (not x.endswith('Sys.vm'), x))
    
    else:
        print(f"Error: {input_path} no existe")
        sys.exit(1)
    
    # Crear el CodeWriter
    code_writer = CodeWriter(output_file)
    
    # Si hay múltiples archivos, escribir el bootstrap
    if len(vm_files) > 1 or any('Sys.vm' in f for f in vm_files):
        code_writer.writeBootstrap()
    
    # Traducir cada archivo
    for vm_file in vm_files:
        print(f"Traduciendo {vm_file}...")
        translate_file(vm_file, code_writer)
    
    # Cerrar el archivo de salida
    code_writer.close()
    
    print(f"Traducción completada: {output_file}")


if __name__ == "__main__":
    main()