import tkinter as tk
from tkinter import messagebox, ttk
import subprocess, sys, os
from datetime import datetime

class SistemaVentasPizzas:
    def __init__(self):
        self.inicio = tk.Tk()
        self.configurar_ventana()
        self.crear_interfaz()
        
    def configurar_ventana(self):
        self.inicio.title("🍕 Sistema de Ventas de Pizzas")
        self.inicio.geometry("600x500")
        self.inicio.resizable(False, False)
        self.inicio.eval('tk::PlaceWindow . center')
        
        self.inicio.configure(bg='#e8f4fd')
        
        style = ttk.Style()
        style.theme_use('clam')
        
        style.configure('Title.TLabel', 
                       font=('Segoe UI', 24, 'bold'),
                       foreground='#2c3e50',
                       background='#e8f4fd')
        
        style.configure('Subtitle.TLabel',
                       font=('Segoe UI', 12),
                       foreground='#7f8c8d',
                       background='#e8f4fd')
        
        style.configure('Menu.TButton',
                       font=('Segoe UI', 12, 'bold'),
                       padding=(20, 10),
                       width=25)
        
        style.map('Menu.TButton',
                 background=[('active', '#ff6b6b'),
                           ('pressed', '#ee5a52')])
    
    def crear_interfaz(self):
        main_frame = ttk.Frame(self.inicio, padding="40")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        titulo = ttk.Label(main_frame, text="🍕 Sistema de Ventas de Pizzas", 
                          style='Title.TLabel')
        titulo.pack(pady=(0, 10))
        
        subtitulo = ttk.Label(main_frame, text="Gestión completa de ventas y inventario", 
                             style='Subtitle.TLabel')
        subtitulo.pack(pady=(0, 30))
        
        menu_frame = ttk.Frame(main_frame)
        menu_frame.pack(pady=20)
        
        botones_menu = [
            ("📝 Registro de Pizzas", "pizzas", "Gestionar el catálogo de pizzas"),
            ("💰 Registro de Ventas", "ventas", "Registrar nuevas ventas"),
            ("📊 Reportes", "reportes", "Ver estadísticas y reportes"),
            ("❌ Salir", "salir", "Cerrar la aplicación")
        ]
        
        for i, (texto, comando, descripcion) in enumerate(botones_menu):
            btn = ttk.Button(menu_frame, text=texto, style='Menu.TButton',
                           command=lambda cmd=comando: self.ejecutar_comando(cmd))
            btn.pack(pady=8, fill=tk.X)
            self.crear_tooltip(btn, descripcion)
        
        info_frame = ttk.LabelFrame(main_frame, text="Información del Sistema", padding="10")
        info_frame.pack(fill=tk.X, pady=(30, 0))
        
        fecha_actual = datetime.now().strftime("%d/%m/%Y %H:%M")
        info_label = ttk.Label(info_frame, text=f"Fecha y hora: {fecha_actual}")
        info_label.pack()
        
        version_label = ttk.Label(info_frame, text="Versión 1.0 | Desarrollado con Python & Tkinter")
        version_label.pack()
    
    def crear_tooltip(self, widget, texto):
        def mostrar_tooltip(event):
            tooltip = tk.Toplevel()
            tooltip.wm_overrideredirect(True)
            tooltip.wm_geometry(f"+{event.x_root+10}+{event.y_root+10}")
            
            label = ttk.Label(tooltip, text=texto, background="#ffffe0", 
                            relief="solid", borderwidth=1, padding="5")
            label.pack()
            
            widget.tooltip = tooltip
        
        def ocultar_tooltip(event):
            if hasattr(widget, 'tooltip'):
                widget.tooltip.destroy()
                del widget.tooltip
        
        widget.bind("<Enter>", mostrar_tooltip)
        widget.bind("<Leave>", ocultar_tooltip)
    
    def ejecutar_comando(self, comando):
        if comando == "salir":
            self.salir()
        else:
            self.abrir_modulo(comando)
    
    def abrir_modulo(self, modulo):
        try:
            ruta = os.path.join(os.path.dirname(__file__), f"{modulo}.py")
            if os.path.exists(ruta):
                subprocess.Popen([sys.executable, ruta])
            else:
                messagebox.showwarning("Módulo no encontrado", 
                                     f"El módulo '{modulo}' no existe aún.")
        except Exception as e:
            messagebox.showerror("Error", f"Error al abrir el módulo: {str(e)}")
    
    def salir(self):
        respuesta = messagebox.askyesno("Confirmar salida", 
                                      "¿Está seguro que desea salir del sistema?")
        if respuesta:
            self.inicio.destroy()
    
    def ejecutar(self):
        self.inicio.mainloop()

def main():
    try:
        app = SistemaVentasPizzas()
        app.ejecutar()
    except Exception as e:
        messagebox.showerror("Error crítico", f"Error al iniciar la aplicación: {str(e)}")

if __name__ == "__main__":
    main()