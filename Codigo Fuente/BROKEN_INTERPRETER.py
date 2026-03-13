import os
import sys
import re
import importlib
import shutil

class BrokenInterpreter:
    def __init__(self):
        # Variables iniciales y detección de usuario
        self.variables = {
            "usuario": os.getlogin(),
            "version": "15.3",
            "i": 0
        }
        self.etiquetas = {}
        self.instrucciones = []
        self.pila_bucles = []
        self.comandos_plugin = {}
        self.ip = 0
        self.var_pattern = re.compile(r"%(\w+(?:\[\d+\])?)%")
        
        # Conectar con el Python del sistema para que los plugins funcionen en el .exe
        self.vincular_python_real()
        self.cargar_plugins()

    def vincular_python_real(self):
        # Busca dinámicamente dónde está instalado Python en esta PC (shutil.which)
        python_exe = shutil.which("python")
        if python_exe:
            base_dir = os.path.dirname(python_exe)
            rutas = [
                os.path.join(base_dir, "Lib"),
                os.path.join(base_dir, "Lib", "site-packages")
            ]
            for ruta in rutas:
                if os.path.exists(ruta) and ruta not in sys.path:
                    sys.path.append(ruta)

    def cargar_plugins(self):
        carpeta = "plugins"
        if not os.path.exists(carpeta):
            os.makedirs(carpeta)
        
        ruta_plugins = os.path.abspath(carpeta)
        if ruta_plugins not in sys.path:
            sys.path.insert(0, ruta_plugins)

        for archivo in os.listdir(carpeta):
            if archivo.endswith(".py"):
                nombre = archivo[:-3]
                try:
                    if nombre in sys.modules:
                        del sys.modules[nombre]
                    modulo = importlib.import_module(nombre)
                    if hasattr(modulo, "registrar"):
                        modulo.registrar(self)
                except Exception as e:
                    print(f"Error cargando plugin {nombre}: {e}")

    def procesar_texto(self, texto):
        def reemplazar(match):
            var = match.group(1)
            return str(self.variables.get(var, f"%{var}%"))
        return self.var_pattern.sub(reemplazar, str(texto))

    def evaluar_condicion(self, condicion):
        cond = self.procesar_texto(condicion)
        try:
            if " = " in cond and " == " not in cond:
                cond = cond.replace(" = ", " == ")
            return eval(cond, {}, self.variables)
        except:
            return False

    def ejecutar(self, ruta_archivo):
        try:
            if not os.path.exists(ruta_archivo):
                print(f"Error: No existe {ruta_archivo}")
                return

            with open(ruta_archivo, "r", encoding="utf-8") as f:
                lineas = f.readlines()

            # --- PASO 1: LIMPIEZA Y ESCANEO DE ETIQUETAS (ELIMINA EL BUG DEL '3') ---
            self.instrucciones = []
            self.etiquetas = {}
            
            for linea in lineas:
                l = linea.strip()
                if not l or l.startswith("//") or l.startswith("#"):
                    continue
                
                if l.startswith(":"):
                    nombre_et = l[1:].strip().lower()
                    self.etiquetas[nombre_et] = len(self.instrucciones)
                else:
                    partes = l.split(" ", 1)
                    cmd = partes[0].lower().strip()
                    args = partes[1].strip() if len(partes) > 1 else ""
                    self.instrucciones.append({"cmd": cmd, "args": args})

            # --- PASO 2: BUCLE DE EJECUCIÓN ---
            self.ip = 0
            while self.ip < len(self.instrucciones):
                inst = self.instrucciones[self.ip]
                cmd, args = inst["cmd"], inst["args"]

                if cmd in self.comandos_plugin:
                    self.comandos_plugin[cmd](args)

                elif cmd == "imprimir":
                    print(self.procesar_texto(args))

                elif cmd == "definir":
                    if "=" in args:
                        v, val = args.split("=", 1)
                        self.variables[v.strip()] = eval(self.procesar_texto(val.strip()), {}, self.variables)

                elif cmd == "calcular":
                    if "=" in args:
                        v, expr = args.split("=", 1)
                        self.variables[v.strip()] = eval(self.procesar_texto(expr.strip()), {}, self.variables)

                elif cmd == "ir_a":
                    destino = args.replace(":", "").strip().lower()
                    if destino in self.etiquetas:
                        self.ip = self.etiquetas[destino] - 1
                    else:
                        print(f"Error: Etiqueta {destino} no encontrada.")

                elif cmd == "si":
                    if not self.evaluar_condicion(args):
                        nivel = 1
                        while nivel > 0 and self.ip < len(self.instrucciones) - 1:
                            self.ip += 1
                            if self.instrucciones[self.ip]["cmd"] == "si": nivel += 1
                            if self.instrucciones[self.ip]["cmd"] == "fin_si": nivel -= 1

                elif cmd == "bucle":
                    limite = int(self.procesar_texto(args))
                    if self.variables.get("i", 0) < limite:
                        if not self.pila_bucles or self.pila_bucles[-1]["inicio"] != self.ip:
                            self.pila_bucles.append({"inicio": self.ip, "limite": limite})
                    else:
                        while self.ip < len(self.instrucciones) and self.instrucciones[self.ip]["cmd"] != "fin_bucle":
                            self.ip += 1

                elif cmd == "fin_bucle":
                    if self.pila_bucles:
                        self.variables["i"] += 1
                        if self.variables["i"] < self.pila_bucles[-1]["limite"]:
                            self.ip = self.pila_bucles[-1]["inicio"]
                        else:
                            self.pila_bucles.pop()
                            self.variables["i"] = 0

                elif cmd == "limpiar":
                    os.system("cls" if os.name == "nt" else "clear")

                elif cmd == "pausar":
                    os.system("pause")

                elif cmd == "salir":
                    sys.exit()

                self.ip += 1

        except Exception as e:
            print(f"\nCRASH .BROKEN\nError: {e}\nInstruccion: {self.ip + 1}")
            os.system("pause")

if __name__ == "__main__":
    interpreter = BrokenInterpreter()
    if len(sys.argv) > 1:
        interpreter.ejecutar(sys.argv[1])
    else:
        print("Broken Language v15.3 - Emiliano Edition")
        os.system("pause")