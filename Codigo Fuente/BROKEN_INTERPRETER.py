import ComicScript  # Importación obligatoria para los scripts de Emiliano [cite: 2026-05-01]
import os
import sys
import re
import importlib
import time
import math
import random
import json
import threading
from datetime import datetime

# Intentamos importar Rich para los errores estéticos; si no está, usamos texto plano con estilo
try:
    from rich.console import Console
    from rich.panel import Panel
    from rich.text import Text
    console = Console()
    RICH_DISPONIBLE = True
except ImportError:
    RICH_DISPONIBLE = False

# --- ENVOLTORIO DINÁMICO PARA TRADUCIR INSTANCIAS DE TKINTER ---
class TkinterEspañol:
    def __init__(self, *args, **kwargs):
        import tkinter as tk
        self.root = tk.Tk(*args, **kwargs)
        self.root.geometry("400x300")

    def titulo(self, texto):
        self.root.title(texto)

    def tamaño(self, ancho_alto):
        self.root.geometry(ancho_alto)

    def boton(self, texto, comando):
        import tkinter as tk
        btn = tk.Button(self.root, text=texto, command=comando)
        btn.pack(pady=10)
        return btn

    def etiqueta(self, texto):
        import tkinter as tk
        lbl = tk.Label(self.root, text=texto)
        lbl.pack(pady=5)
        return lbl

    def mostrar(self):
        self.root.mainloop()


# --- EL INTÉRPRETE SUPREMO DE BROKEN ---
class BrokenInterpreter:
    def __init__(self):
        self.variables = {
            "usuario": os.getlogin(),
            "version": "21.0_GhostBuster",
            "falso": False,
            "verdadero": True,
            "PI": math.pi,
            "E": math.e
        }
        self.funciones = {}       
        self.instrucciones = []
        self.pila_bucles = []
        self.comandos_plugin = {}
        self.modulos_cargados = {} 
        self.aliases = {} 
        
        self.librerias_especiales = {
            "tkinter": TkinterEspañol
        }
        
        self.ip = 0
        self.var_pattern = re.compile(r"%(\w+(?:\[\d+\])?)%")
        
        # Regex quirúrgico para detectar caracteres invisibles/de control (excepto tabs y saltos normales)
        # Esto elimina \ufeff (BOM), caracteres nulos, y basura oculta de codificación
        self.caracteres_invisibles_pattern = re.compile(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f\ufeff]')
        
        self.diccionario_funciones = {
            "raiz(": "math.sqrt(",
            "absoluto(": "abs(",
            "potencia(": "pow(",
            "redondear(": "round(",
            "piso(": "math.floor(",
            "techo(": "math.ceil(",
            "seno(": "math.sin(",
            "coseno(": "math.cos(",
            "tangente(": "math.tan(",
            "aleatorio_entero(": "random.randint(",
            "aleatorio_decimal(": "random.uniform(",
            "elegir_azar(": "random.choice(",
            "tiempo_actual(": "time.time(",
            "fecha_hoy(": "datetime.now().strftime(",
            "ruta_existe(": "os.path.exists(",
            "obtener_cwd(": "os.getcwd(",
            "listar_directorio(": "os.listdir(",
            "longitud(": "len(",
            "texto(": "str(",
            "entero(": "int(",
            "decimal(": "float(",
            "tipo_de(": "type("
        }
        
        self.vincular_python_del_sistema()
        self.cargar_plugins()

    def vincular_python_del_sistema(self):
        import site
        paths_reales = site.getsitepackages()
        if hasattr(site, 'getusersitepackages'):
            paths_reales.append(site.getusersitepackages())
            
        for ruta in paths_reales:
            if os.path.exists(ruta) and ruta not in sys.path:
                sys.path.insert(0, ruta)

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
                    modulo = importlib.import_module(nombre)
                    if hasattr(modulo, "registrar"):
                        modulo.registrar(self)
                except:
                    pass

    def procesar_texto(self, texto):
        def reemplazar(match):
            var = match.group(1)
            return str(self.variables.get(var, f"%{var}%"))
        return self.var_pattern.sub(reemplazar, str(texto))

    def calcular_identacion(self, linea):
        linea_limpia = linea.replace("\t", "    ").replace("\r", "")
        return len(linea_limpia) - len(linea_limpia.lstrip(' '))

    def aplicar_aliases(self, cadena):
        resultado = cadena
        for alias, componente_real in self.aliases.items():
            resultado = re.sub(r'\b' + re.escape(alias) + r'\b', componente_real, resultado)
        return resultado

    def traducir_expresion(self, expresion):
        exp = self.procesar_texto(expresion)
        exp = self.aplicar_aliases(exp)  
        for espanol, python_native in self.diccionario_funciones.items():
            exp = exp.replace(espanol, python_native)
        exp = exp.replace(" y ", " and ").replace(" o ", " or ")
        if " no " in exp:
            exp = exp.replace(" no ", " and not ")
        return exp

    def evaluar_condicion(self, condicion):
        cond = self.traducir_expresion(condicion)
        try:
            if " = " in cond and " == " not in cond:
                cond = cond.replace(" = ", " == ")
            contexto_global = {"math": math, "random": random, "datetime": datetime, "time": time, "os": os, "sys": sys, "json": json}
            contexto_global.update(self.modulos_cargados)
            return eval(cond, {}, {**contexto_global, **self.variables})
        except Exception as e:
            raise e

    def obtener_fin_bloque(self, idx_inicio):
        identacion_base = self.instrucciones[idx_inicio]["indent"]
        for scan_ip in range(idx_inicio + 1, len(self.instrucciones)):
            if self.instrucciones[scan_ip]["indent"] <= identacion_base:
                return scan_ip
        return len(self.instrucciones)

    def ejecutar_bloque_interno(self, inicio, fin_idx):
        ip_antigua = self.ip
        self.ip = inicio
        while self.ip < fin_idx:
            inst = self.instrucciones[self.ip]
            if inst["cmd"] != "funcion":
                comando_final = self.aplicar_aliases(inst["cmd"]).lower()
                argumentos_final = self.aplicar_aliases(inst["args"])
                self.procesar_instruccion(comando_final, argumentos_final, self.ip)
            self.ip += 1
        self.ip = ip_antigua

    def ejecutar(self, ruta_archivo):
        try:
            if not os.path.exists(ruta_archivo):
                print(f"Error: No existe {ruta_archivo}")
                return

            with open(ruta_archivo, "r", encoding="utf-8") as f:
                lineas = f.readlines()

            self.instrucciones = []
            self.funciones = {}
            self.aliases = {}
            
            for n_linea, linea in enumerate(lineas, start=1):
                # --- FASE DE COMPILACIÓN ANULADORA DE FANTASMAS ---
                # Desintegramos de golpe cualquier carácter invisible o de control de la línea
                linea_purificada = self.caracteres_invisibles_pattern.sub('', linea)
                linea_procesada = linea_purificada.replace("\r", "")
                
                l_strip = linea_procesada.strip()
                
                if not l_strip or l_strip.startswith("#") or l_strip.startswith("//"):
                    continue
                
                indentacion = self.calcular_identacion(linea_procesada)
                if l_strip.endswith(":"):
                    l_strip = l_strip[:-1].strip()

                if l_strip.startswith("de ") and " cargar " in l_strip:
                    cmd = "de"
                    args = l_strip[3:].strip()
                elif "=" in l_strip and not any(l_strip.startswith(k) for k in ["si ", "sino_si ", "mientras ", "imprimir ", "cargar ", "en_error ", "funcion ", "para ", "escribir "]) and "(" not in l_strip.split("=")[0]:
                    cmd = "asignar_directo"
                    args = l_strip
                else:
                    partes = l_strip.split(" ", 1)
                    cmd = partes[0].strip()
                    args = partes[1].strip() if len(partes) > 1 else ""
                
                if cmd:
                    self.instrucciones.append({"cmd": cmd, "args": args, "indent": indentacion, "linea_real": n_linea})

            # --- PRE-ESCANEO DE FUNCIONES ---
            for idx, inst in enumerate(self.instrucciones):
                cmd_limpio = self.aplicar_aliases(inst["cmd"]).lower()
                if cmd_limpio == "funcion":
                    args_limpios = self.aplicar_aliases(inst["args"])
                    match = re.match(r"(\w+)\((.*)\)", args_limpios)
                    if match:
                        nom_func = match.group(1).lower().strip()
                        self.funciones[nom_func] = {"declaracion_idx": idx}

            # --- MOTOR DE EJECUCIÓN PRINCIPAL ---
            self.ip = 0
            self.ultimo_si_ejecutado = False

            while self.ip < len(self.instrucciones):
                inst = self.instrucciones[self.ip]
                comando_final = self.aplicar_aliases(inst["cmd"]).lower()
                
                if comando_final == "funcion":
                    self.ip = self.obtener_fin_bloque(self.ip) - 1
                else:
                    argumentos_final = self.aplicar_aliases(inst["args"])
                    self.procesar_instruccion(comando_final, argumentos_final, self.ip)
                self.ip += 1

        except Exception as e:
            linea_falla = self.instrucciones[self.ip]["linea_real"] if self.ip < len(self.instrucciones) else self.ip + 1
            
            if RICH_DISPONIBLE:
                mensaje_error = Text()
                mensaje_error.append("🚨 ¡SISTEMA CRASHEADO! 🚨\n\n", style="bold red")
                mensaje_error.append(f"Detalle del Error: ", style="bold yellow")
                mensaje_error.append(f"{e}\n", style="white")
                mensaje_error.append(f"Línea de código afectada: ", style="bold yellow")
                mensaje_error.append(f"{linea_falla}\n", style="cyan bold")
                
                if self.ip < len(self.instrucciones):
                    mensaje_error.append(f"Comando roto: ", style="bold magenta")
                    mensaje_error.append(f"{self.instrucciones[self.ip]['cmd']} {self.instrucciones[self.ip]['args']}", style="italic white")

                panel = Panel(mensaje_error, title="[bold red]BROKEN LANGUAGE CORE CRASH[/bold red]", border_style="red", expand=False)
                console.print("\n")
                console.print(panel)
            else:
                print(f"\n[CRASH GENERAL .BROKEN]\nError: {e}\nLínea real en el archivo: {linea_falla}")
            
            os.system("pause")

    def procesar_instruccion(self, cmd, args, idx_actual):
        if cmd in self.comandos_plugin:
            try: self.comandos_plugin[cmd](args)
            except: pass

        elif cmd == "de":
            try:
                modulo_origen, resto = args.split(" cargar ", 1)
                modulo_origen = modulo_origen.strip()
                if " como " in resto:
                    componente, alias_nombre = resto.split(" como ", 1)
                    componente = componente.strip()
                    alias_nombre = alias_nombre.strip()
                else:
                    componente = resto.strip()
                    alias_nombre = componente

                if componente == "Thread": self.aliases[alias_nombre] = "hilo" 
                else: self.aliases[alias_nombre] = componente

                modulo_real = importlib.import_module(modulo_origen)
                self.modulos_cargados[alias_nombre] = getattr(modulo_real, componente)
            except Exception as fe:
                print(f"Error de Carga: de {args} -> {fe}")

        elif cmd == "cargar":
            linea_carga = args
            if " como " in linea_carga:
                modulo_nombre, alias_nombre = linea_carga.split(" como ", 1)
                modulo_nombre = modulo_nombre.strip()
                alias_nombre = alias_nombre.strip()
            else:
                modulo_nombre = linea_carga.strip()
                alias_nombre = modulo_nombre

            if modulo_nombre in self.librerias_especiales:
                self.modulos_cargados[alias_nombre] = self.librerias_especiales[modulo_nombre]
            else:
                try: self.modulos_cargados[alias_nombre] = importlib.import_module(modulo_nombre)
                except Exception as ie: print(f"Error de Carga: {modulo_nombre} -> {ie}")

        elif cmd == "pasar":
            pass

        elif cmd == "romper":
            if self.pila_bucles:
                fin_bucle = self.pila_bucles.pop()
                self.ip = fin_bucle - 1

        elif cmd == "escribir":
            try:
                ruta_arch_raw, contenido = args.split(" con ", 1)
                # Procesamos el texto para cambiar %variables% por su valor real
                ruta_final = self.procesar_texto(ruta_arch_raw.strip()).strip('"\'')
                
                # Traducimos y evaluamos el contenido para que resuelva sumas o variables internas
                contenido_eval = eval(self.traducir_expresion(contenido.strip()), {}, self.variables)
                
                with open(ruta_final, "w", encoding="utf-8") as file:
                    file.write(str(contenido_eval))
            except Exception as ee:
                raise Exception(f"Fallo al escribir archivo: {ee}")

        elif cmd == "leer":
            try:
                ruta_arch_raw, var_destino = args.split(" en ", 1)
                # Procesamos el texto para cambiar %variables% por su valor real
                ruta_final = self.procesar_texto(ruta_arch_raw.strip()).strip('"\'')
                var_destino = var_destino.strip()
                
                with open(ruta_final, "r", encoding="utf-8") as file:
                    self.variables[var_destino] = file.read()
            except Exception as le:
                raise Exception(f"Fallo al leer archivo: {le}")

        elif cmd == "consola_color":
            color_mapeo = {"verde": "0a", "rojo": "0c", "azul": "09", "amarillo": "0e", "blanco": "0f", "cyberpunk": "0b"}
            color_solicitado = eval(self.traducir_expresion(args), {}, self.variables).lower().strip()
            codigo_win = color_mapeo.get(color_solicitado, "0f")
            os.system(f"color {codigo_win}")

        elif cmd == "consola_titulo":
            titulo_limpio = eval(self.traducir_expresion(args), {}, self.variables)
            os.system(f"title {titulo_limpio}")

        elif cmd == "para":
            match = re.search(r"(\w+)\s+en_rango\((.*)\)", args)
            if match:
                var_control = match.group(1).strip()
                rango_args = match.group(2).split(",")
                inicio_rango = int(eval(self.traducir_expresion(rango_args[0].strip()), {}, self.variables))
                fin_rango = int(eval(self.traducir_expresion(rango_args[1].strip()), {}, self.variables))
                
                fin_para = self.obtener_fin_bloque(idx_actual)
                self.pila_bucles.append(fin_para)
                
                for x in range(inicio_rango, fin_para_val := fin_rango + 1):
                    self.variables[var_control] = x
                    self.ejecutar_bloque_interno(idx_actual + 1, fin_para)
                    if fin_para not in self.pila_bucles:
                        break
                if fin_para in self.pila_bucles:
                    self.pila_bucles.remove(fin_para)
                self.ip = fin_para - 1

        elif cmd == "hilo":
            match = re.search(r"\(objetivo=(\w+),\s*servidor=(\w+)\)\s+iniciar", args)
            if match:
                target_func = match.group(1).lower().strip()
                es_daemon = match.group(2).strip() == "verdadero"

                if target_func in self.funciones:
                    info_f = self.funciones[target_func]
                    idx_decl = info_f["declaracion_idx"]
                    fin_f = self.obtener_fin_bloque(idx_decl)

                    import threading as python_thread
                    def tarea_hilo():
                        interprete_secundario = BrokenInterpreter()
                        interprete_secundario.instrucciones = self.instrucciones
                        interprete_secundario.funciones = self.funciones
                        interprete_secundario.variables = self.variables.copy()
                        interprete_secundario.modulos_cargados = self.modulos_cargados.copy()
                        interprete_secundario.aliases = self.aliases.copy()
                        interprete_secundario.ejecutar_bloque_interno(idx_decl + 1, fin_f)

                    nuevo_hilo = python_thread.Thread(target=tarea_hilo, daemon=es_daemon)
                    nuevo_hilo.start()

        elif cmd == "intentar":
            fin_bloque_try = self.obtener_fin_bloque(idx_actual)
            idx_error = fin_bloque_try
            if idx_error < len(self.instrucciones) and self.instrucciones[idx_error]["cmd"].startswith("en_error"):
                args_error = self.instrucciones[idx_error]["args"]
                fin_bloque_error = self.obtener_fin_bloque(idx_error)
                try:
                    self.ejecutar_bloque_interno(idx_actual + 1, idx_error)
                    self.ip = fin_bloque_error - 1
                except Exception as e_capturado:
                    if " en " in args_error:
                        _, var_error = args_error.split(" en ", 1)
                        # Forzamos un strip limpio para que no herede espacios invisibles
                        self.variables[var_error.strip()] = str(e_capturado)
                    self.ejecutar_bloque_interno(idx_error + 1, fin_bloque_error)
                    self.ip = fin_bloque_error - 1
            else:
                try:
                    self.ejecutar_bloque_interno(idx_actual + 1, fin_bloque_try)
                    self.ip = fin_bloque_try - 1
                except:
                    self.ip = fin_bloque_try - 1

        elif cmd == "asignar_directo":
            v, val = args.split("=", 1)
            expr_traducida = self.traducir_expresion(val.strip())
            contexto_global = {"math": math, "random": random, "datetime": datetime, "time": time, "os": os, "sys": sys, "json": json}
            contexto_global.update(self.modulos_cargados)
            self.variables[v.strip()] = eval(expr_traducida, contexto_global, self.variables)

        elif cmd == "imprimir":
            procesado = self.traducir_expresion(args)
            try:
                contexto_global = {"math": math, "random": random, "datetime": datetime, "time": time, "os": os, "sys": sys, "json": json}
                contexto_global.update(self.modulos_cargados)
                print(eval(procesado, contexto_global, self.variables))
            except:
                # Si falla eval (por ejemplo, con texto plano o variables raras), procesamos las variables directamente
                print(self.procesar_texto(args))

        elif cmd == "si":
            fin_si = self.obtener_fin_bloque(idx_actual)
            if self.evaluar_condicion(args):
                self.ultimo_si_ejecutado = True
                self.ejecutar_bloque_interno(idx_actual + 1, fin_si)
            else:
                self.ultimo_si_ejecutado = False
            self.ip = fin_si - 1

        elif cmd == "sino_si":
            fin_sino_si = self.obtener_fin_bloque(idx_actual)
            if not self.ultimo_si_ejecutado and self.evaluar_condicion(args):
                self.ultimo_si_ejecutado = True
                self.ejecutar_bloque_interno(idx_actual + 1, fin_sino_si)
            self.ip = fin_sino_si - 1

        elif cmd == "sino":
            fin_sino = self.obtener_fin_bloque(idx_actual)
            if not self.ultimo_si_ejecutado:
                self.ejecutar_bloque_interno(idx_actual + 1, fin_sino)
            self.ip = fin_sino - 1

        elif cmd == "mientras":
            fin_mientras = self.obtener_fin_bloque(idx_actual)
            self.pila_bucles.append(fin_mientras)
            while self.evaluar_condicion(args):
                self.ejecutar_bloque_interno(idx_actual + 1, fin_mientras)
                if fin_mientras not in self.pila_bucles: break
            if fin_mientras in self.pila_bucles: self.pila_bucles.remove(fin_mientras)
            self.ip = fin_mientras - 1

        elif cmd == "esperar":
            try: time.sleep(float(self.procesar_texto(args)))
            except: pass

        elif cmd == "pausar": os.system("pause")
        elif cmd == "limpiar": os.system("cls" if os.name == "nt" else "clear")
        elif cmd == "salir": sys.exit()

        else:
            if "(" in cmd and cmd.endswith(")"):
                nom_func = cmd.split("(")[0].strip().lower()
                
                # ¡MEJORA! Si tiene un punto, es un método de objeto (ej: ventana.tamaño), no una función pura de Broken
                if "." in nom_func:
                    try:
                        exp_directa = self.traducir_expresion(cmd + " " + args)
                        contexto_global = {"math": math, "random": random, "datetime": datetime, "time": time, "os": os, "sys": sys, "json": json}
                        contexto_global.update(self.modulos_cargados)
                        
                        # --- PUENTE MÁGICO PARA TKINTER Y FUNCIONES DE BROKEN ---
                        # Mapeamos dinámicamente las funciones de Broken para que Python las reconozca al ejecutar métodos
                        for nombre_f in list(self.funciones.keys()):
                            def crear_funcion_puente(n_f=nombre_f):
                                info_f = self.funciones[n_f]
                                idx_decl = info_f["declaracion_idx"]
                                fin_f = self.obtener_fin_bloque(idx_decl)
                                # Cuando el botón llame a la función, el intérprete ejecutará su bloque interno
                                self.ejecutar_bloque_interno(idx_decl + 1, fin_f)
                            
                            contexto_global[nombre_f] = crear_funcion_puente
                        # --------------------------------------------------------

                        eval(exp_directa, contexto_global, self.variables)
                    except Exception as e_obj:
                        raise Exception(f"Error al ejecutar metodo del objeto '{nom_func}': {e_obj}")

if __name__ == "__main__":
    interpreter = BrokenInterpreter()
    if len(sys.argv) > 1:
        interpreter.ejecutar(sys.argv[1])
    else:
        print("Broken Language v17.0")
        os.system("pause")