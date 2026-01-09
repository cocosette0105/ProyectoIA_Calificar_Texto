"""
GUI Mejorada - Responsive y con scroll en resultados
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.prediction import ClasificadorTextosClasicos


class AplicacionClasificacion:
    
    def __init__(self, root):
        self.root = root
        self.root.title("Clasificador de Textos Clásicos")
        self.root.geometry("950x800")
        self.root.minsize(800, 700)  # Tamaño mínimo
        
        self.clasificador = None
        self.crear_interfaz()
        
        # Cargar modelo después de crear interfaz
        self.root.after(100, self.cargar_modelo)
    
    def crear_interfaz(self):
        # Frame principal con fondo
        self.root.config(bg='#ecf0f1')
        
        # Canvas y Scrollbar para todo el contenido
        canvas = tk.Canvas(self.root, bg='#ecf0f1', highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.root, orient="vertical", command=canvas.yview)
        
        # Frame principal que contendrá todo
        main = tk.Frame(canvas, bg='#ecf0f1', padx=25, pady=25)
        
        # Configurar canvas
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Empaquetar scrollbar y canvas
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Crear ventana en canvas
        canvas_frame = canvas.create_window((0, 0), window=main, anchor='nw')
        
        # Función para actualizar el scroll region
        def configure_scroll_region(event=None):
            canvas.configure(scrollregion=canvas.bbox("all"))
            # Ajustar ancho del frame al canvas
            canvas_width = canvas.winfo_width()
            canvas.itemconfig(canvas_frame, width=canvas_width)
        
        main.bind('<Configure>', configure_scroll_region)
        canvas.bind('<Configure>', lambda e: canvas.itemconfig(canvas_frame, width=e.width))
        
        # Scroll con rueda del mouse
        def on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
        canvas.bind_all("<MouseWheel>", on_mousewheel)
        
        # Título estilizado
        title_frame = tk.Frame(main, bg='#2c3e50', relief=tk.RAISED, borderwidth=2)
        title_frame.pack(fill=tk.X, pady=(0, 20))
        
        tk.Label(
            title_frame, 
            text="✨ Clasificador Semántico de Textos Clásicos ✨",
            font=('Segoe UI', 18, 'bold'),
            bg='#2c3e50',
            fg='white',
            pady=15
        ).pack()
        
        # Estado con icono
        status_frame = tk.Frame(main, bg='#ffffff', relief=tk.GROOVE, borderwidth=2)
        status_frame.pack(fill=tk.X, pady=(0, 15))
        
        tk.Label(
            status_frame,
            text="📊 Estado del Modelo:",
            font=('Segoe UI', 10, 'bold'),
            bg='#ffffff'
        ).pack(side=tk.LEFT, padx=15, pady=8)
        
        self.status_label = tk.Label(
            status_frame, 
            text="⏳ Cargando modelo...",
            font=('Segoe UI', 10),
            bg='#ffffff',
            fg='#e67e22'
        )
        self.status_label.pack(side=tk.LEFT, pady=8)
        
        tk.Button(
            status_frame,
            text="🔄 Recargar",
            command=self.cargar_modelo,
            font=('Segoe UI', 9),
            bg='#95a5a6',
            fg='white',
            relief=tk.RAISED,
            borderwidth=0,
            padx=12,
            pady=4,
            cursor='hand2'
        ).pack(side=tk.RIGHT, padx=10, pady=5)
        
        # Área de texto con estilo
        input_frame = tk.LabelFrame(
            main, 
            text=" 📝 Ingrese el Texto a Clasificar ",
            font=('Segoe UI', 11, 'bold'),
            bg='#ecf0f1',
            fg='#2c3e50',
            relief=tk.GROOVE,
            borderwidth=3
        )
        input_frame.pack(fill=tk.BOTH, expand=False, pady=(0, 15))
        
        self.text_input = scrolledtext.ScrolledText(
            input_frame,
            width=80,
            height=8,  # Reducido un poco
            font=('Consolas', 11),
            wrap=tk.WORD,
            bg='#ffffff',
            fg='#2c3e50',
            relief=tk.FLAT,
            borderwidth=5,
            insertbackground='#3498db'
        )
        self.text_input.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Hint text
        tk.Label(
            input_frame,
            text="💡 Ingrese un fragmento de texto clásico de la Ilíada u obras similares",
            font=('Segoe UI', 9, 'italic'),
            bg='#ecf0f1',
            fg='#7f8c8d'
        ).pack(pady=(0, 5))
        
        # Botones modernos
        btn_frame = tk.Frame(main, bg='#ecf0f1')
        btn_frame.pack(pady=15)
        
        self.btn_clasificar = tk.Button(
            btn_frame,
            text="🔍 CLASIFICAR TEXTO",
            command=self.clasificar_con_loading,
            font=('Segoe UI', 12, 'bold'),
            bg='#3498db',
            fg='white',
            activebackground='#2980b9',
            activeforeground='white',
            relief=tk.RAISED,
            borderwidth=3,
            padx=30,
            pady=12,
            cursor='hand2'
        )
        self.btn_clasificar.pack(side=tk.LEFT, padx=8)
        
        tk.Button(
            btn_frame,
            text="🗑️ Limpiar",
            command=self.limpiar,
            font=('Segoe UI', 11),
            bg='#e74c3c',
            fg='white',
            activebackground='#c0392b',
            activeforeground='white',
            relief=tk.RAISED,
            borderwidth=3,
            padx=20,
            pady=12,
            cursor='hand2'
        ).pack(side=tk.LEFT, padx=8)
        
        tk.Button(
            btn_frame,
            text="📁 Cargar Archivo",
            command=self.cargar_archivo,
            font=('Segoe UI', 11),
            bg='#95a5a6',
            fg='white',
            activebackground='#7f8c8d',
            activeforeground='white',
            relief=tk.RAISED,
            borderwidth=3,
            padx=20,
            pady=12,
            cursor='hand2'
        ).pack(side=tk.LEFT, padx=8)
        
        # Separador elegante
        sep_frame = tk.Frame(main, height=3, bg='#34495e', relief=tk.GROOVE, borderwidth=2)
        sep_frame.pack(fill=tk.X, pady=15)
        
        # RESULTADOS - Diseño moderno con scroll
        result_title = tk.Frame(main, bg='#27ae60', relief=tk.RAISED, borderwidth=2)
        result_title.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(
            result_title, 
            text="📊 RESULTADO DE LA CLASIFICACIÓN",
            font=('Segoe UI', 13, 'bold'),
            bg='#27ae60',
            fg='white',
            pady=8
        ).pack()
        
        # Frame contenedor con altura fija para scroll
        result_container = tk.Frame(main, bg='#ecf0f1')
        result_container.pack(fill=tk.BOTH, expand=True, pady=5)
        
        # Canvas para scroll en resultados
        result_canvas = tk.Canvas(result_container, bg='#ffffff', height=300, highlightthickness=0)
        result_scrollbar = ttk.Scrollbar(result_container, orient="vertical", command=result_canvas.yview)
        
        # Frame de resultado con scroll
        result_frame = tk.Frame(
            result_canvas, 
            bg='#ffffff',
            relief=tk.RAISED,
            borderwidth=3
        )
        
        result_canvas.configure(yscrollcommand=result_scrollbar.set)
        
        # Empaquetar
        result_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        result_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Crear ventana en canvas de resultados
        result_canvas_frame = result_canvas.create_window((0, 0), window=result_frame, anchor='nw')
        
        # Configurar scroll region para resultados
        def configure_result_scroll(event=None):
            result_canvas.configure(scrollregion=result_canvas.bbox("all"))
            canvas_width = result_canvas.winfo_width()
            result_canvas.itemconfig(result_canvas_frame, width=canvas_width)
        
        result_frame.bind('<Configure>', configure_result_scroll)
        result_canvas.bind('<Configure>', lambda e: result_canvas.itemconfig(result_canvas_frame, width=e.width))
        
        # Scroll con rueda del mouse en resultados
        def on_result_mousewheel(event):
            result_canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
        result_canvas.bind("<Enter>", lambda e: result_canvas.bind_all("<MouseWheel>", on_result_mousewheel))
        result_canvas.bind("<Leave>", lambda e: result_canvas.bind_all("<MouseWheel>", on_mousewheel))
        
        # Categoría con diseño destacado
        cat_container = tk.Frame(result_frame, bg='#ffffff')
        cat_container.pack(fill=tk.X, padx=20, pady=15)
        
        tk.Label(
            cat_container,
            text="📌 Categoría:",
            font=('Segoe UI', 13, 'bold'),
            bg='#ffffff',
            fg='#2c3e50'
        ).pack(side=tk.LEFT, padx=(0, 10))
        
        self.categoria_label = tk.Label(
            cat_container,
            text="---",
            font=('Segoe UI', 18, 'bold'),
            bg='#ffffff',
            fg='#3498db',
            wraplength=600  # Wrap text si es muy largo
        )
        self.categoria_label.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        # Confianza con color dinámico
        conf_container = tk.Frame(result_frame, bg='#ffffff')
        conf_container.pack(fill=tk.X, padx=20, pady=(0, 15))
        
        tk.Label(
            conf_container,
            text="💯 Confianza:",
            font=('Segoe UI', 13, 'bold'),
            bg='#ffffff',
            fg='#2c3e50'
        ).pack(side=tk.LEFT, padx=(0, 10))
        
        self.confianza_label = tk.Label(
            conf_container,
            text="---",
            font=('Segoe UI', 16, 'bold'),
            bg='#ffffff',
            fg='#27ae60'
        )
        self.confianza_label.pack(side=tk.LEFT)
        
        # Barra de progreso visual
        progress_container = tk.Frame(result_frame, bg='#ffffff')
        progress_container.pack(fill=tk.X, padx=20, pady=(0, 20))
        
        tk.Label(
            progress_container,
            text="📊 Nivel:",
            font=('Segoe UI', 11, 'bold'),
            bg='#ffffff',
            fg='#2c3e50'
        ).pack(side=tk.LEFT, padx=(0, 10))
        
        self.progress_bar = ttk.Progressbar(
            progress_container,
            orient='horizontal',
            length=400,
            mode='determinate',
            style='Custom.Horizontal.TProgressbar'
        )
        self.progress_bar.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        # Configurar estilo de barra de progreso
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('Custom.Horizontal.TProgressbar', 
                       troughcolor='#ecf0f1',
                       background='#27ae60',
                       thickness=20)
        
        # Probabilidades con tabla estilizada - MÁS GRANDE
        prob_container = tk.LabelFrame(
            result_frame,
            text=" 📈 Distribución de Probabilidades ",
            font=('Segoe UI', 12, 'bold'),
            bg='#ffffff',
            fg='#2c3e50',
            relief=tk.GROOVE,
            borderwidth=2
        )
        prob_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 20))
        
        # Scrolled text para probabilidades
        self.prob_text = scrolledtext.ScrolledText(
            prob_container,
            height=6,  # Aumentado
            width=70,
            font=('Consolas', 12),  # Fuente más grande
            bg='#f8f9fa',
            fg='#2c3e50',
            relief=tk.FLAT,
            borderwidth=8,
            wrap=tk.NONE
        )
        self.prob_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        self.prob_text.config(state='disabled')
        
        # Info adicional al final
        info_frame = tk.Frame(result_frame, bg='#ecf0f1', relief=tk.GROOVE, borderwidth=2)
        info_frame.pack(fill=tk.X, padx=20, pady=(0, 20))
        
        tk.Label(
            info_frame,
            text="💡 Tip: Puedes hacer scroll en esta sección para ver todos los resultados",
            font=('Segoe UI', 9, 'italic'),
            bg='#ecf0f1',
            fg='#7f8c8d',
            pady=10
        ).pack()
    
    def cargar_modelo(self):
        try:
            self.status_label.config(text="⏳ Cargando modelo...", fg='#e67e22')
            self.root.update()
            
            self.clasificador = ClasificadorTextosClasicos()
            
            self.status_label.config(text="✅ Modelo cargado correctamente", fg='#27ae60')
            self.btn_clasificar.config(state='normal')
            
        except Exception as e:
            self.status_label.config(text="❌ Error al cargar modelo", fg='#e74c3c')
            self.btn_clasificar.config(state='disabled')
            messagebox.showerror("Error", f"No se pudo cargar el modelo:\n{str(e)}")
    
    def clasificar_con_loading(self):
        """Wrapper para mostrar indicador de carga"""
        texto = self.text_input.get("1.0", tk.END).strip()
        
        if len(texto) < 10:
            messagebox.showwarning("Texto corto", "Ingrese al menos 10 caracteres")
            return
        
        # Mostrar estado de carga
        self.btn_clasificar.config(state='disabled', text="⏳ Procesando...")
        self.categoria_label.config(text="⏳ Clasificando...")
        self.confianza_label.config(text="Espere...")
        self.progress_bar['value'] = 0
        
        # Actualizar UI
        self.root.update()
        
        # Ejecutar clasificación después de un breve delay
        self.root.after(100, lambda: self.clasificar(texto))
    
    def clasificar(self, texto):
        try:
            # Clasificar
            categoria, confianza, probs = self.clasificador.predecir(texto, return_probs=True)
            
            print(f"\n{'='*60}")
            print(f"CLASIFICACIÓN EXITOSA:")
            print(f"Categoría: {categoria}")
            print(f"Confianza: {confianza*100:.2f}%")
            print(f"{'='*60}\n")
            
            # ACTUALIZAR UI
            # 1. Actualizar categoría
            self.categoria_label.config(text=str(categoria))
            
            # 2. Actualizar confianza con color según nivel
            conf_texto = f"{confianza*100:.2f}%"
            if confianza >= 0.8:
                color_conf = '#27ae60'  # Verde
            elif confianza >= 0.6:
                color_conf = '#f39c12'  # Naranja
            else:
                color_conf = '#e74c3c'  # Rojo
            
            self.confianza_label.config(text=conf_texto, fg=color_conf)
            
            # 3. Actualizar barra de progreso
            self.progress_bar['value'] = confianza * 100
            
            # 4. Actualizar probabilidades con formato mejorado
            self.prob_text.config(state='normal')
            self.prob_text.delete('1.0', tk.END)
            
            # Ordenar por probabilidad
            sorted_probs = sorted(probs.items(), key=lambda x: x[1], reverse=True)
            
            # Agregar encabezado
            self.prob_text.insert(tk.END, f"{'Categoría':<45} {'Probabilidad':>12} {'Visualización'}\n")
            self.prob_text.insert(tk.END, "="*85 + "\n\n")
            
            for cat, prob in sorted_probs:
                barra_len = int(prob * 40)  # Más larga
                barra = "█" * barra_len
                
                # Color según probabilidad
                if prob >= 0.8:
                    color = "🟢"
                elif prob >= 0.6:
                    color = "🟡"
                elif prob >= 0.3:
                    color = "🟠"
                else:
                    color = "🔴"
                
                linea = f"{color} {cat:<42} {prob*100:6.2f}%  {barra}\n"
                self.prob_text.insert(tk.END, linea)
            
            # Agregar información adicional
            self.prob_text.insert(tk.END, "\n" + "="*85 + "\n")
            max_cat = max(probs.items(), key=lambda x: x[1])
            self.prob_text.insert(tk.END, f"\n✓ Predicción: {max_cat[0]} con {max_cat[1]*100:.2f}% de confianza\n")
            
            self.prob_text.config(state='disabled')
            
            # 5. Forzar actualización completa
            self.root.update_idletasks()
            self.root.update()
            
            print("✓ Interfaz actualizada correctamente")
            
        except Exception as e:
            print(f"❌ Error: {e}")
            import traceback
            traceback.print_exc()
            
            # Mostrar error en UI
            self.categoria_label.config(text="ERROR")
            self.confianza_label.config(text="---", fg='#e74c3c')
            self.progress_bar['value'] = 0
            messagebox.showerror("Error", f"Error al clasificar:\n{str(e)}")
        
        finally:
            # Restaurar botón
            self.btn_clasificar.config(state='normal', text="🔍 CLASIFICAR TEXTO")
    
    def limpiar(self):
        """Limpia todos los campos"""
        self.text_input.delete("1.0", tk.END)
        self.categoria_label.config(text="---", fg='#3498db')
        self.confianza_label.config(text="---", fg='#27ae60')
        self.progress_bar['value'] = 0
        self.prob_text.config(state='normal')
        self.prob_text.delete("1.0", tk.END)
        self.prob_text.config(state='disabled')
    
    def cargar_archivo(self):
        """Carga texto desde un archivo"""
        archivo = filedialog.askopenfilename(
            title="Seleccionar archivo de texto",
            filetypes=[("Archivos de texto", "*.txt"), ("Todos", "*.*")]
        )
        if archivo:
            try:
                with open(archivo, 'r', encoding='utf-8') as f:
                    self.text_input.delete("1.0", tk.END)
                    self.text_input.insert("1.0", f.read())
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo leer el archivo:\n{e}")


def main():
    root = tk.Tk()
    app = AplicacionClasificacion(root)
    root.mainloop()


if __name__ == '__main__':
    main()