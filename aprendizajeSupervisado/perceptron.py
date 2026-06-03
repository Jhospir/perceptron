import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
from fastapi import FastAPI
app = FastAPI()
@app.get("/")
class PerceptronApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Entrenamiento de Perceptrón")
        self.root.geometry("900x650")
        
        # Estilos
        style = ttk.Style()
        style.configure("TFrame", background="#f0f0f0")
        style.configure("TLabelFrame", background="#f0f0f0", font=("Helvetica", 10, "bold"))
        style.configure("TLabel", background="#f0f0f0", font=("Helvetica", 10))
        style.configure("TButton", font=("Helvetica", 10, "bold"))
        style.configure("TRadiobutton", background="#f0f0f0", font=("Helvetica", 10))

        main_frame = ttk.Frame(root, padding="10")
        main_frame.pack(fill="both", expand=True)
        
        top_frame = ttk.Frame(main_frame)
        top_frame.pack(fill="x", padx=5, pady=5)

        # Marco para parámetros de entrada
        input_frame = ttk.LabelFrame(top_frame, text="Parámetros de Entrada", padding="15")
        input_frame.pack(side="left", fill="both", expand=True)

        # Columna 1: Pesos
        ttk.Label(input_frame, text="Peso W0:").grid(row=0, column=0, sticky="w", pady=5)
        self.w0_var = tk.StringVar(value="0")
        ttk.Entry(input_frame, textvariable=self.w0_var, width=12).grid(row=0, column=1, padx=9, pady=5)

        ttk.Label(input_frame, text="Peso W1:").grid(row=1, column=0, sticky="w", pady=5)
        self.w1_var = tk.StringVar(value="0")
        ttk.Entry(input_frame, textvariable=self.w1_var, width=12).grid(row=1, column=1, padx=9, pady=5)

        ttk.Label(input_frame, text="Peso W2:").grid(row=2, column=0, sticky="w", pady=5)
        self.w2_var = tk.StringVar(value="0")
        ttk.Entry(input_frame, textvariable=self.w2_var, width=12).grid(row=2, column=1, padx=10, pady=5)

        # Columna 2: Factor y Sesgo
        ttk.Label(input_frame, text="Factor de Aprendizaje (Alpha):").grid(row=0, column=2, sticky="w", padx=(30, 5), pady=5)
        self.alpha_var = tk.StringVar(value="0.5")
        ttk.Entry(input_frame, textvariable=self.alpha_var, width=12).grid(row=0, column=3, padx=5, pady=5)

        ttk.Label(input_frame, text="Entrada de Sesgo:").grid(row=1, column=2, sticky="w", padx=(30, 5), pady=5)
        self.bias_input_var = tk.IntVar(value=1)
        ttk.Radiobutton(input_frame, text="+1 (Positivo)", variable=self.bias_input_var, value=1, command=self.update_table_view).grid(row=1, column=3, sticky="w")
        ttk.Radiobutton(input_frame, text="-1 (Negativo)", variable=self.bias_input_var, value=-1, command=self.update_table_view).grid(row=2, column=3, sticky="w")

        # Columna 3: Tabla
        ttk.Label(input_frame, text="Tabla de Verdad:").grid(row=0, column=4, sticky="w", padx=(30, 5), pady=5)
        self.table_var = tk.StringVar(value="AND")
        tabla_cb = ttk.Combobox(input_frame, textvariable=self.table_var, values=["AND", "OR"], state="readonly", width=10)
        tabla_cb.grid(row=0, column=5, padx=5, pady=5)
        tabla_cb.bind("<<ComboboxSelected>>", self.update_table_view)

        ttk.Label(input_frame, text="Representación:").grid(row=1, column=4, sticky="w", padx=(30, 5), pady=5)
        self.data_type_var = tk.StringVar(value="Bipolar (-1, 1)")
        tipo_cb = ttk.Combobox(input_frame, textvariable=self.data_type_var, values=["Bipolar (-1, 1)", "Binario (0, 1)"], state="readonly", width=15)
        tipo_cb.grid(row=1, column=5, padx=5, pady=5)
        tipo_cb.bind("<<ComboboxSelected>>", self.update_table_view)

        # Columna 4: Pesos Finales
        ttk.Label(input_frame, text="Resultados:").grid(row=0, column=6, sticky="w", padx=(30, 5), pady=5)
        self.fw_status_var = tk.StringVar(value="No entrenado")
        self.fw_weights_var = tk.StringVar(value="")
        
        status_label = ttk.Label(input_frame, textvariable=self.fw_status_var, font=("Helvetica", 10, "bold"), foreground="#0055aa")
        status_label.grid(row=0, column=7, sticky="w", pady=5)
        
        weights_label = ttk.Label(input_frame, textvariable=self.fw_weights_var, font=("Helvetica", 10, "bold"), foreground="#00aa00")
        weights_label.grid(row=1, column=7, rowspan=2, sticky="nw", pady=5)

        # Marco para mostrar la tabla visual
        table_frame = ttk.LabelFrame(top_frame, text="Tabla Seleccionada", padding="20")
        table_frame.pack(side="right", fill="both", padx=(9, 0))
        
        self.table_display_label = tk.Label(table_frame, text="", font=("Consolas", 10), justify="left", bg="#f0f0f0")
        self.table_display_label.pack(fill="both", expand=True)

        # Botón Entrenar
        self.train_btn = ttk.Button(main_frame, text="Iniciar Entrenamiento", command=self.train)
        self.train_btn.pack(pady=10)

        # Área de resultados
        result_frame = ttk.LabelFrame(main_frame, text="Resultados Paso a Paso", padding="10")
        result_frame.pack(fill="both", expand=True, padx=5, pady=5)

        import tkinter.scrolledtext as st
        self.log_area = st.ScrolledText(result_frame, wrap=tk.WORD, font=("Consolas", 10), bg="#1e1e1e", fg="#d4d4d4")
        self.log_area.pack(fill="both", expand=True)
        
        self.update_table_view()

    def update_table_view(self, event=None):
        table_type = self.table_var.get()
        data_type = self.data_type_var.get()
        is_bipolar = "Bipolar" in data_type
        
        b_val = self.bias_input_var.get()
        b_str = f" {b_val}" if b_val > 0 else f"{b_val}"
        n = "-1" if is_bipolar else " 0"
        
        if table_type == "AND":
            text = (
                f" TABLA AND ({'Bipolar' if is_bipolar else 'Binaria'})\n"
                f"--------------------------\n"
                f"  x0 | x1 | x2 | Yd \n"
                f"--------------------------\n"
                f" {b_str} |  1 |  1 |  1 \n"
                f" {b_str} |  1 | {n} | {n} \n"
                f" {b_str} | {n} |  1 | {n} \n"
                f" {b_str} | {n} | {n} | {n} "
            )
        else:
            text = (
                f" TABLA OR  ({'Bipolar' if is_bipolar else 'Binaria'})\n"
                f"--------------------------\n"
                f"  x0 | x1 | x2 | Yd \n"
                f"--------------------------\n"
                f" {b_str} |  1 |  1 |  1 \n"
                f" {b_str} |  1 | {n} |  1 \n"
                f" {b_str} | {n} |  1 |  1 \n"
                f" {b_str} | {n} | {n} | {n} "
            )
        self.table_display_label.config(text=text)

    def log(self, message):
        self.log_area.insert(tk.END, message + "\n")
        self.log_area.see(tk.END)


    def train(self):
        self.log_area.delete(1.0, tk.END)
        try:
            w0 = float(self.w0_var.get().replace(',', '.'))
            w1 = float(self.w1_var.get().replace(',', '.'))
            w2 = float(self.w2_var.get().replace(',', '.'))
            alpha = float(self.alpha_var.get().replace(',', '.'))
            bias_val = float(self.bias_input_var.get())
            table_type = self.table_var.get()
            data_type = self.data_type_var.get()
        except ValueError:
            messagebox.showerror("Error de Entrada", "Por favor ingresa valores numéricos válidos en los campos.")
            return

        self.log("ENTRENAMIENTO DEL PERCEPTRÓN")
        self.log("=====================================================================================\n")
        self.log("Regla de entrenamiento aplicada:")
        self.log("Si un patrón genera error diferente de 0, se actualizan los pesos y se vuelve nuevamente al patrón 1.")
        self.log("El entrenamiento termina cuando todos los patrones tienen error 0 de forma consecutiva.\n")
        
        self.fw_status_var.set("Entrenando...")
        self.fw_weights_var.set("")
        
        self.log("Pesos iniciales:")
        self.log(f"w0 = {w0:.3f}")
        self.log(f"w1 = {w1:.3f}")
        self.log(f"w2 = {w2:.3f}\n")
        self.log(f"Tasa de aprendizaje α = {alpha}")
        self.log("Iteraciones máximas como límite de seguridad = 100\n\n")

        is_bipolar = "Bipolar" in data_type
        n = -1.0 if is_bipolar else 0.0

        # Datos (x1, x2, objetivo)
        if table_type == "AND":
            data = [
                (1.0, 1.0, 1.0),
                (1.0, n, n),
                (n, 1.0, n),
                (n, n, n)
            ]
        else: # OR
            data = [
                (1.0, 1.0, 1.0),
                (1.0, n, 1.0),
                (n, 1.0, 1.0),
                (n, n, n)
            ]

        max_epochs = 100
        epoch = 1
        learned = False

        while epoch <= max_epochs and not learned:
            self.log(f"ITERACIÓN {epoch}")
            self.log("-" * 85 + "\n")
            
            error_found = False
            
            for idx, (x1, x2, t) in enumerate(data):
                self.log(f"Patrón {idx+1}")
                self.log(f"Entradas: x0={bias_val:.1f} x1={x1:.1f} x2={x2:.1f} ")
                self.log(f"Salida deseada Yd = {t:.1f}")
                
                # Calcular la suma ponderada (Net)
                net = (w0 * bias_val) + (w1 * x1) + (w2 * x2)
                self.log(f"y_in = ({w0:.4f}*{bias_val:.1f}) + ({w1:.4f}*{x1:.1f}) + ({w2:.4f}*{x2:.1f})")
                self.log(f"y_in = {net:.4f}")
                
                # Función de activación
                y = 1.0 if net >= 0 else n
                
                self.log("Función de activación:")
                self.log("Si y_in >= 0 entonces y = 1.0")
                self.log(f"Si y_in < 0 entonces y = {n}")
                self.log(f"Salida obtenida y = {y}")
                
                # Calcular el error
                error = t - y
                self.log(f"Error = Yd - y = {t:.1f} - {y} = {error:.1f}")
                
                if error != 0:
                    self.log("\nComo el error es diferente de 0, se actualizan los pesos:")
                    w0_new = w0 + alpha * error * bias_val
                    w1_new = w1 + alpha * error * x1
                    w2_new = w2 + alpha * error * x2
                    
                    self.log(f"w0 = {w0:.4f} + ({alpha} * {error:.1f} * {bias_val:.1f}) = {w0_new:.4f}")
                    self.log(f"w1 = {w1:.4f} + ({alpha} * {error:.1f} * {x1:.1f}) = {w1_new:.4f}")
                    self.log(f"w2 = {w2:.4f} + ({alpha} * {error:.1f} * {x2:.1f}) = {w2_new:.4f}\n")
                    
                    w0, w1, w2 = w0_new, w1_new, w2_new
                    
                    self.log(f"Pesos actualizados: w0={w0:.4f} w1={w1:.4f} w2={w2:.4f} \n")
                    self.log("Como hubo error, se regresa nuevamente al patrón 1.\n\n")
                    error_found = True
                    break # Restart inner loop
                else:
                    self.log("Error = 0, los pesos no cambian y se pasa al siguiente patrón.\n")
            
            if not error_found:
                learned = True
                
            epoch += 1
            
        self.log("=====================================================================================")
        if learned:
            self.log("RESULTADO FINAL")
            self.log("El perceptrón aprendió correctamente.")
            self.log(f"Cantidad de iteraciones: {epoch - 1}")
            self.log(f"Tabla utilizada: {table_type} ({'Bipolar' if is_bipolar else 'Binaria'})")
            self.log("Todos los patrones fueron evaluados consecutivamente con error 0.\n\n")
            
            self.log("PESOS FINALES")
            self.log("-" * 85)
            self.log(f"w0 = {w0:.4f}")
            self.log(f"w1 = {w1:.4f}")
            self.log(f"w2 = {w2:.4f}\n")
            
            self.fw_status_var.set("Entrenamiento de\n perceptrón Exitoso")
            self.fw_weights_var.set(f"w0 = {w0:.4f}\nw1 = {w1:.4f}\nw2 = {w2:.4f}\nIteraciones: {epoch - 1}\nTabla: {table_type}")
            
            self.log("PRUEBA FINAL CON LOS PESOS OBTENIDOS")
            self.log("-" * 85)
            for idx, (x1, x2, t) in enumerate(data):
                net = (w0 * bias_val) + (w1 * x1) + (w2 * x2)
                y = 1.0 if net >= 0 else n
                error = t - y
                self.log(f"Patrón {idx+1}: x0={bias_val:.1f} x1={x1:.1f} x2={x2:.1f}  =>  y_in={net:.4f},\t\t verificado={y}, \t\terror={error:.1f}")
            self.log("\nConclusión:")
            self.log("Todos los patrones fueron clasificados correctamente.")
        else:
            self.log(f"Entrenamiento detenido: No convergió después de {max_epochs} iteraciones.")
            self.log(f"Esto puede suceder si los datos no son linealmente separables o el factor de aprendizaje no es el adecuado.")
            self.fw_status_var.set("No convergió")
            self.fw_weights_var.set("")

if __name__ == "__main__":
    root = tk.Tk()
    app = PerceptronApp(root)
    root.mainloop()
