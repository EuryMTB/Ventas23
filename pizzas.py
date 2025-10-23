import tkinter as tk
from tkinter import messagebox, ttk
from conexion_db import obtener_conexion
import re

class GestorPizzas:
    def __init__(self):
        self.ventana = tk.Tk()
        self.configurar_ventana()
        self.crear_interfaz()
        self.cargar_pizzas()
        
    def configurar_ventana(self):
        self.ventana.title("🍕 Gestión de Pizzas")
        self.ventana.geometry("900x700")
        self.ventana.resizable(True, True)
        self.ventana.eval('tk::PlaceWindow . center')
        
        self.ventana.configure(bg='#fff5f5')
        
        style = ttk.Style()
        style.theme_use('clam')
        
        style.configure('Title.TLabel', 
                       font=('Segoe UI', 18, 'bold'),
                       foreground='#2c3e50',
                       background='#fff5f5')
        
        style.configure('Header.TLabel',
                       font=('Segoe UI', 12, 'bold'),
                       foreground='#34495e',
                       background='#fff5f5')
        
        style.configure('Action.TButton',
                       font=('Segoe UI', 10, 'bold'),
                       padding=(10, 5))
        
        style.map('Action.TButton',
                 background=[('active', '#ff9ff3'),
                           ('pressed', '#f368e0')])
    
    def crear_interfaz(self):
        main_frame = ttk.Frame(self.ventana, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        titulo = ttk.Label(main_frame, text="🍕 Gestión de Pizzas", style='Title.TLabel')
        titulo.pack(pady=(0, 20))
        
        content_frame = ttk.Frame(main_frame)
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        form_frame = ttk.LabelFrame(content_frame, text="Datos de la Pizza", padding="15")
        form_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        self.crear_formulario(form_frame)
        
        list_frame = ttk.LabelFrame(content_frame, text="Catálogo de Pizzas", padding="15")
        list_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(10, 0))
        
        self.crear_lista_pizzas(list_frame)
        
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(20, 0))
        
        self.crear_botones(button_frame)
    
    def crear_formulario(self, parent):
        """Crea el formulario para ingresar/editar pizzas"""
        # Variables para los campos
        self.var_id = tk.StringVar()
        self.var_nombre = tk.StringVar()
        self.var_descripcion = tk.StringVar()
        self.var_precio = tk.StringVar()
        self.var_ingredientes = tk.StringVar()
        self.var_categoria = tk.StringVar(value="Tradicional")
        self.var_disponible = tk.BooleanVar(value=True)
        
        # Campos del formulario
        campos = [
            ("ID:", self.var_id, False),
            ("Nombre:", self.var_nombre, True),
            ("Descripción:", self.var_descripcion, True),
            ("Precio ($):", self.var_precio, True),
            ("Ingredientes:", self.var_ingredientes, True),
            ("Categoría:", self.var_categoria, True),
            ("Disponible:", self.var_disponible, True)
        ]
        
        self.widgets_formulario = {}
        
        for i, (etiqueta, variable, editable) in enumerate(campos):
            # Frame para cada campo
            field_frame = ttk.Frame(parent)
            field_frame.pack(fill=tk.X, pady=5)
            
            # Etiqueta
            label = ttk.Label(field_frame, text=etiqueta, style='Header.TLabel', width=12)
            label.pack(side=tk.LEFT, padx=(0, 10))
            
            # Widget de entrada
            if etiqueta == "ID:":
                widget = ttk.Entry(field_frame, textvariable=variable, state='readonly', width=30)
            elif etiqueta == "Descripción:":
                widget = tk.Text(field_frame, height=3, width=30, wrap=tk.WORD)
                self.text_descripcion = widget
            elif etiqueta == "Categoría:":
                widget = ttk.Combobox(field_frame, textvariable=variable, 
                                    values=["Tradicional", "Especial", "Vegetariana", "Vegana"], 
                                    state="readonly", width=27)
            elif etiqueta == "Disponible:":
                widget = ttk.Checkbutton(field_frame, variable=variable)
            else:
                widget = ttk.Entry(field_frame, textvariable=variable, width=30)
            
            widget.pack(side=tk.LEFT, fill=tk.X, expand=True)
            
            if not editable:
                widget.configure(state='readonly')
            
            self.widgets_formulario[etiqueta] = widget
        
        # Validación para precio
        self.var_precio.trace('w', self.validar_precio)
    
    def crear_lista_pizzas(self, parent):
        """Crea la lista/tabla de pizzas"""
        # Frame para controles de búsqueda
        search_frame = ttk.Frame(parent)
        search_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(search_frame, text="Buscar:", style='Header.TLabel').pack(side=tk.LEFT, padx=(0, 5))
        
        self.var_busqueda = tk.StringVar()
        self.var_busqueda.trace('w', self.buscar_pizzas)
        
        search_entry = ttk.Entry(search_frame, textvariable=self.var_busqueda, width=30)
        search_entry.pack(side=tk.LEFT, padx=(0, 10))
        
        # Botón de limpiar búsqueda
        ttk.Button(search_frame, text="Limpiar", 
                  command=self.limpiar_busqueda).pack(side=tk.LEFT)
        
        # Treeview para mostrar las pizzas
        columns = ('ID', 'Nombre', 'Precio', 'Categoría', 'Disponible')
        self.tree_pizzas = ttk.Treeview(parent, columns=columns, show='headings', height=15)
        
        # Configurar columnas
        self.tree_pizzas.heading('ID', text='ID')
        self.tree_pizzas.heading('Nombre', text='Nombre')
        self.tree_pizzas.heading('Precio', text='Precio ($)')
        self.tree_pizzas.heading('Categoría', text='Categoría')
        self.tree_pizzas.heading('Disponible', text='Disponible')
        
        # Configurar anchos
        self.tree_pizzas.column('ID', width=50, anchor='center')
        self.tree_pizzas.column('Nombre', width=150)
        self.tree_pizzas.column('Precio', width=80, anchor='center')
        self.tree_pizzas.column('Categoría', width=100, anchor='center')
        self.tree_pizzas.column('Disponible', width=80, anchor='center')
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(parent, orient=tk.VERTICAL, command=self.tree_pizzas.yview)
        self.tree_pizzas.configure(yscrollcommand=scrollbar.set)
        
        # Pack widgets
        self.tree_pizzas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Bind eventos
        self.tree_pizzas.bind('<Double-1>', self.seleccionar_pizza)
        self.tree_pizzas.bind('<Button-1>', self.seleccionar_pizza)
    
    def crear_botones(self, parent):
        """Crea los botones de acción"""
        botones = [
            ("➕ Nuevo", self.nueva_pizza, '#27ae60'),
            ("💾 Guardar", self.guardar_pizza, '#3498db'),
            ("✏️ Editar", self.editar_pizza, '#f39c12'),
            ("🗑️ Eliminar", self.eliminar_pizza, '#e74c3c'),
            ("🔄 Actualizar", self.cargar_pizzas, '#95a5a6'),
            ("❌ Cerrar", self.cerrar_ventana, '#7f8c8d')
        ]
        
        for texto, comando, color in botones:
            btn = ttk.Button(parent, text=texto, command=comando, style='Action.TButton')
            btn.pack(side=tk.LEFT, padx=5)
    
    def validar_precio(self, *args):
        """Valida que el precio sea un número válido"""
        precio = self.var_precio.get()
        if precio and not re.match(r'^\d+\.?\d*$', precio):
            self.var_precio.set(precio[:-1])  # Eliminar el último carácter inválido
    
    def limpiar_formulario(self):
        """Limpia todos los campos del formulario"""
        self.var_id.set("")
        self.var_nombre.set("")
        self.var_descripcion.set("")
        self.text_descripcion.delete(1.0, tk.END)
        self.var_precio.set("")
        self.var_ingredientes.set("")
        self.var_categoria.set("Tradicional")
        self.var_disponible.set(True)
    
    def nueva_pizza(self):
        """Prepara el formulario para una nueva pizza"""
        self.limpiar_formulario()
        self.var_id.set("Nuevo")
        self.widgets_formulario["Nombre:"].focus()
    
    def cargar_pizzas(self):
        """Carga todas las pizzas desde la base de datos"""
        try:
            db = obtener_conexion()
            
            # Limpiar la tabla
            for item in self.tree_pizzas.get_children():
                self.tree_pizzas.delete(item)
            
            # Cargar pizzas
            pizzas = db.ejecutar_consulta("""
                SELECT id, nombre, precio, categoria, disponible
                FROM pizzas 
                ORDER BY nombre
            """)
            
            for pizza in pizzas:
                disponible = "Sí" if pizza['disponible'] else "No"
                self.tree_pizzas.insert('', 'end', values=(
                    pizza['id'],
                    pizza['nombre'],
                    f"${pizza['precio']:.2f}",
                    pizza['categoria'],
                    disponible
                ))
            
            db.desconectar()
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar pizzas: {str(e)}")
    
    def buscar_pizzas(self, *args):
        """Busca pizzas según el criterio de búsqueda"""
        busqueda = self.var_busqueda.get().lower()
        
        if not busqueda:
            self.cargar_pizzas()
            return
        
        try:
            db = obtener_conexion()
            
            # Limpiar la tabla
            for item in self.tree_pizzas.get_children():
                self.tree_pizzas.delete(item)
            
            # Buscar pizzas
            pizzas = db.ejecutar_consulta("""
                SELECT id, nombre, precio, categoria, disponible
                FROM pizzas 
                WHERE LOWER(nombre) LIKE ? OR LOWER(descripcion) LIKE ? OR LOWER(ingredientes) LIKE ?
                ORDER BY nombre
            """, (f"%{busqueda}%", f"%{busqueda}%", f"%{busqueda}%"))
            
            for pizza in pizzas:
                disponible = "Sí" if pizza['disponible'] else "No"
                self.tree_pizzas.insert('', 'end', values=(
                    pizza['id'],
                    pizza['nombre'],
                    f"${pizza['precio']:.2f}",
                    pizza['categoria'],
                    disponible
                ))
            
            db.desconectar()
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al buscar pizzas: {str(e)}")
    
    def limpiar_busqueda(self):
        """Limpia la búsqueda y recarga todas las pizzas"""
        self.var_busqueda.set("")
        self.cargar_pizzas()
    
    def seleccionar_pizza(self, event):
        """Selecciona una pizza de la lista para editar"""
        seleccion = self.tree_pizzas.selection()
        if not seleccion:
            return
        
        item = self.tree_pizzas.item(seleccion[0])
        pizza_id = item['values'][0]
        
        try:
            db = obtener_conexion()
            
            pizza = db.ejecutar_consulta("""
                SELECT * FROM pizzas WHERE id = ?
            """, (pizza_id,))
            
            if pizza:
                pizza_data = pizza[0]
                self.var_id.set(str(pizza_data['id']))
                self.var_nombre.set(pizza_data['nombre'])
                self.text_descripcion.delete(1.0, tk.END)
                self.text_descripcion.insert(1.0, pizza_data['descripcion'] or "")
                self.var_precio.set(str(pizza_data['precio']))
                self.var_ingredientes.set(pizza_data['ingredientes'] or "")
                self.var_categoria.set(pizza_data['categoria'])
                self.var_disponible.set(bool(pizza_data['disponible']))
            
            db.desconectar()
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar pizza: {str(e)}")
    
    def validar_datos(self) -> bool:
        """Valida los datos del formulario"""
        if not self.var_nombre.get().strip():
            messagebox.showerror("Error", "El nombre es obligatorio")
            return False
        
        if not self.var_precio.get().strip():
            messagebox.showerror("Error", "El precio es obligatorio")
            return False
        
        try:
            precio = float(self.var_precio.get())
            if precio <= 0:
                messagebox.showerror("Error", "El precio debe ser mayor a 0")
                return False
        except ValueError:
            messagebox.showerror("Error", "El precio debe ser un número válido")
            return False
        
        return True
    
    def guardar_pizza(self):
        """Guarda una nueva pizza o actualiza una existente"""
        if not self.validar_datos():
            return
        
        try:
            db = obtener_conexion()
            
            nombre = self.var_nombre.get().strip()
            descripcion = self.text_descripcion.get(1.0, tk.END).strip()
            precio = float(self.var_precio.get())
            ingredientes = self.var_ingredientes.get().strip()
            categoria = self.var_categoria.get()
            disponible = int(self.var_disponible.get())
            
            pizza_id = self.var_id.get()
            
            if pizza_id == "Nuevo" or pizza_id == "":
                # Insertar nueva pizza
                comando = """
                    INSERT INTO pizzas (nombre, descripcion, precio, ingredientes, categoria, disponible)
                    VALUES (?, ?, ?, ?, ?, ?)
                """
                parametros = (nombre, descripcion, precio, ingredientes, categoria, disponible)
                
                if db.ejecutar_comando(comando, parametros):
                    messagebox.showinfo("Éxito", "Pizza guardada exitosamente")
                    self.limpiar_formulario()
                    self.cargar_pizzas()
                else:
                    messagebox.showerror("Error", "Error al guardar la pizza")
            else:
                # Actualizar pizza existente
                comando = """
                    UPDATE pizzas 
                    SET nombre=?, descripcion=?, precio=?, ingredientes=?, categoria=?, 
                        disponible=?, fecha_modificacion=CURRENT_TIMESTAMP
                    WHERE id=?
                """
                parametros = (nombre, descripcion, precio, ingredientes, categoria, disponible, pizza_id)
                
                if db.ejecutar_comando(comando, parametros):
                    messagebox.showinfo("Éxito", "Pizza actualizada exitosamente")
                    self.cargar_pizzas()
                else:
                    messagebox.showerror("Error", "Error al actualizar la pizza")
            
            db.desconectar()
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al guardar pizza: {str(e)}")
    
    def editar_pizza(self):
        """Prepara el formulario para editar la pizza seleccionada"""
        seleccion = self.tree_pizzas.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Seleccione una pizza para editar")
            return
        
        self.seleccionar_pizza(None)
        self.widgets_formulario["Nombre:"].focus()
    
    def eliminar_pizza(self):
        """Elimina la pizza seleccionada"""
        seleccion = self.tree_pizzas.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Seleccione una pizza para eliminar")
            return
        
        item = self.tree_pizzas.item(seleccion[0])
        pizza_id = item['values'][0]
        pizza_nombre = item['values'][1]
        
        respuesta = messagebox.askyesno("Confirmar eliminación", 
                                      f"¿Está seguro que desea eliminar la pizza '{pizza_nombre}'?")
        
        if respuesta:
            try:
                db = obtener_conexion()
                
                # Verificar si la pizza está en alguna venta
                ventas = db.ejecutar_consulta("""
                    SELECT COUNT(*) as count FROM detalle_ventas WHERE pizza_id = ?
                """, (pizza_id,))
                
                if ventas[0]['count'] > 0:
                    messagebox.showerror("Error", 
                                        "No se puede eliminar esta pizza porque está asociada a ventas existentes")
                    db.desconectar()
                    return
                
                # Eliminar la pizza
                if db.ejecutar_comando("DELETE FROM pizzas WHERE id = ?", (pizza_id,)):
                    messagebox.showinfo("Éxito", "Pizza eliminada exitosamente")
                    self.limpiar_formulario()
                    self.cargar_pizzas()
                else:
                    messagebox.showerror("Error", "Error al eliminar la pizza")
                
                db.desconectar()
                
            except Exception as e:
                messagebox.showerror("Error", f"Error al eliminar pizza: {str(e)}")
    
    def cerrar_ventana(self):
        """Cierra la ventana"""
        self.ventana.destroy()
    
    def ejecutar(self):
        """Inicia el bucle principal de la aplicación"""
        self.ventana.mainloop()

def main():
    """Función principal"""
    try:
        app = GestorPizzas()
        app.ejecutar()
    except Exception as e:
        messagebox.showerror("Error crítico", f"Error al iniciar el módulo: {str(e)}")

if __name__ == "__main__":
    main()