import tkinter as tk
from tkinter import messagebox, ttk
from conexion_db import obtener_conexion
from datetime import datetime

class GestorVentas:
    def __init__(self):
        self.ventana = tk.Tk()
        self.carrito = []
        self.cliente_actual = None
        self.configurar_ventana()
        self.crear_interfaz()
        self.cargar_pizzas_disponibles()
        
    def configurar_ventana(self):
        self.ventana.title("💰 Gestión de Ventas")
        self.ventana.geometry("1200x800")
        self.ventana.resizable(True, True)
        self.ventana.eval('tk::PlaceWindow . center')
        
        self.ventana.configure(bg='#f0fff4')
        
        style = ttk.Style()
        style.theme_use('clam')
        
        style.configure('Title.TLabel', 
                       font=('Segoe UI', 18, 'bold'),
                       foreground='#2c3e50',
                       background='#f0fff4')
        
        style.configure('Header.TLabel',
                       font=('Segoe UI', 12, 'bold'),
                       foreground='#34495e',
                       background='#f0fff4')
        
        style.configure('Action.TButton',
                       font=('Segoe UI', 10, 'bold'),
                       padding=(10, 5))
        
        style.map('Action.TButton',
                 background=[('active', '#54a0ff'),
                           ('pressed', '#2e86de')])
    
    def crear_interfaz(self):
        """Crea la interfaz de usuario"""
        # Frame principal
        main_frame = ttk.Frame(self.ventana, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Título
        titulo = ttk.Label(main_frame, text="💰 Gestión de Ventas", style='Title.TLabel')
        titulo.pack(pady=(0, 20))
        
        # Frame para contenido principal
        content_frame = ttk.Frame(main_frame)
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # Frame izquierdo - Selección de pizzas
        left_frame = ttk.LabelFrame(content_frame, text="Seleccionar Pizzas", padding="15")
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        self.crear_seleccion_pizzas(left_frame)
        
        # Frame derecho - Carrito y cliente
        right_frame = ttk.Frame(content_frame)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(10, 0))
        
        # Frame del carrito
        cart_frame = ttk.LabelFrame(right_frame, text="Carrito de Compras", padding="15")
        cart_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        self.crear_carrito(cart_frame)
        
        # Frame del cliente
        client_frame = ttk.LabelFrame(right_frame, text="Información del Cliente", padding="15")
        client_frame.pack(fill=tk.X, pady=(10, 0))
        
        self.crear_formulario_cliente(client_frame)
        
        # Frame de botones
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(20, 0))
        
        self.crear_botones(button_frame)
    
    def crear_seleccion_pizzas(self, parent):

        # Frame para búsqueda
        search_frame = ttk.Frame(parent)
        search_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(search_frame, text="Buscar:", style='Header.TLabel').pack(side=tk.LEFT, padx=(0, 5))
        
        self.var_busqueda_pizza = tk.StringVar()
        self.var_busqueda_pizza.trace('w', self.buscar_pizzas)
        
        search_entry = ttk.Entry(search_frame, textvariable=self.var_busqueda_pizza, width=30)
        search_entry.pack(side=tk.LEFT, padx=(0, 10))
        
        # Botón de limpiar búsqueda
        ttk.Button(search_frame, text="Limpiar", 
                  command=self.limpiar_busqueda_pizzas).pack(side=tk.LEFT)
        

        columns = ('ID', 'Nombre', 'Precio', 'Categoría')
        self.tree_pizzas = ttk.Treeview(parent, columns=columns, show='headings', height=12)
        

        self.tree_pizzas.heading('ID', text='ID')
        self.tree_pizzas.heading('Nombre', text='Nombre')
        self.tree_pizzas.heading('Precio', text='Precio ($)')
        self.tree_pizzas.heading('Categoría', text='Categoría')

        self.tree_pizzas.column('ID', width=50, anchor='center')
        self.tree_pizzas.column('Nombre', width=200)
        self.tree_pizzas.column('Precio', width=80, anchor='center')
        self.tree_pizzas.column('Categoría', width=100, anchor='center')
        
        # Scrollbar
        scrollbar_pizzas = ttk.Scrollbar(parent, orient=tk.VERTICAL, command=self.tree_pizzas.yview)
        self.tree_pizzas.configure(yscrollcommand=scrollbar_pizzas.set)
        
 
        self.tree_pizzas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_pizzas.pack(side=tk.RIGHT, fill=tk.Y)
        
        add_frame = ttk.Frame(parent)
        add_frame.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Label(add_frame, text="Cantidad:", style='Header.TLabel').pack(side=tk.LEFT, padx=(0, 5))
        
        self.var_cantidad = tk.StringVar(value="1")
        cantidad_entry = ttk.Entry(add_frame, textvariable=self.var_cantidad, width=10)
        cantidad_entry.pack(side=tk.LEFT, padx=(0, 10))
        
        ttk.Button(add_frame, text="➕ Agregar al Carrito", 
                  command=self.agregar_al_carrito, style='Action.TButton').pack(side=tk.LEFT)
        
        self.tree_pizzas.bind('<Double-1>', self.seleccionar_pizza_rapida)
    
    def crear_carrito(self, parent):
        """Crea la sección del carrito de compras"""
        columns = ('Pizza', 'Cantidad', 'Precio Unit.', 'Subtotal')
        self.tree_carrito = ttk.Treeview(parent, columns=columns, show='headings', height=8)
        
        self.tree_carrito.heading('Pizza', text='Pizza')
        self.tree_carrito.heading('Cantidad', text='Cantidad')
        self.tree_carrito.heading('Precio Unit.', text='Precio Unit.')
        self.tree_carrito.heading('Subtotal', text='Subtotal')
        
        self.tree_carrito.column('Pizza', width=200)
        self.tree_carrito.column('Cantidad', width=80, anchor='center')
        self.tree_carrito.column('Precio Unit.', width=100, anchor='center')
        self.tree_carrito.column('Subtotal', width=100, anchor='center')
        
        scrollbar_carrito = ttk.Scrollbar(parent, orient=tk.VERTICAL, command=self.tree_carrito.yview)
        self.tree_carrito.configure(yscrollcommand=scrollbar_carrito.set)
        
        self.tree_carrito.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_carrito.pack(side=tk.RIGHT, fill=tk.Y)
        
        total_frame = ttk.Frame(parent)
        total_frame.pack(fill=tk.X, pady=(10, 0))
        
        self.var_subtotal = tk.StringVar(value="$0.00")
        self.var_impuesto = tk.StringVar(value="$0.00")
        self.var_total = tk.StringVar(value="$0.00")
        
        ttk.Label(total_frame, text="Subtotal:", style='Header.TLabel').pack(side=tk.LEFT)
        ttk.Label(total_frame, textvariable=self.var_subtotal, style='Header.TLabel').pack(side=tk.RIGHT)
        
        ttk.Label(total_frame, text="Impuesto (16%):", style='Header.TLabel').pack(side=tk.LEFT)
        ttk.Label(total_frame, textvariable=self.var_impuesto, style='Header.TLabel').pack(side=tk.RIGHT)
        
        ttk.Label(total_frame, text="TOTAL:", style='Header.TLabel').pack(side=tk.LEFT)
        ttk.Label(total_frame, textvariable=self.var_total, style='Header.TLabel').pack(side=tk.RIGHT)
        
        self.tree_carrito.bind('<Double-1>', self.eliminar_del_carrito)
    
    def crear_formulario_cliente(self, parent):
        # Variables para los campos del cliente
        self.var_cliente_id = tk.StringVar()
        self.var_nombre_cliente = tk.StringVar()
        self.var_telefono_cliente = tk.StringVar()
        self.var_email_cliente = tk.StringVar()
        self.var_direccion_cliente = tk.StringVar()
        self.var_metodo_pago = tk.StringVar(value="Efectivo")
        
        # Campos del formulario
        campos_cliente = [
            ("Nombre:", self.var_nombre_cliente, True),
            ("Teléfono:", self.var_telefono_cliente, True),
            ("Email:", self.var_email_cliente, True),
            ("Dirección:", self.var_direccion_cliente, True),
            ("Método de Pago:", self.var_metodo_pago, True)
        ]
        
        for etiqueta, variable, editable in campos_cliente:
            field_frame = ttk.Frame(parent)
            field_frame.pack(fill=tk.X, pady=2)
            
            label = ttk.Label(field_frame, text=etiqueta, style='Header.TLabel', width=15)
            label.pack(side=tk.LEFT, padx=(0, 10))
            
            if etiqueta == "Método de Pago:":
                widget = ttk.Combobox(field_frame, textvariable=variable, 
                                    values=["Efectivo", "Tarjeta", "Transferencia"], 
                                    state="readonly", width=20)
            else:
                widget = ttk.Entry(field_frame, textvariable=variable, width=25)
            
            widget.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        # Botones para cliente
        client_button_frame = ttk.Frame(parent)
        client_button_frame.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Button(client_button_frame, text="💾 Guardar Cliente", 
                  command=self.guardar_cliente, style='Action.TButton').pack(side=tk.LEFT, padx=(0, 5))
        
        ttk.Button(client_button_frame, text="🔍 Buscar Cliente", 
                  command=self.buscar_cliente, style='Action.TButton').pack(side=tk.LEFT)
    
    def crear_botones(self, parent):
        """Crea los botones de acción principales"""
        botones = [
            ("🛒 Procesar Venta", self.procesar_venta, '#27ae60'),
            ("🗑️ Limpiar Carrito", self.limpiar_carrito, '#e74c3c'),
            ("📋 Nueva Venta", self.nueva_venta, '#3498db'),
            ("❌ Cerrar", self.cerrar_ventana, '#7f8c8d')
        ]
        
        for texto, comando, color in botones:
            btn = ttk.Button(parent, text=texto, command=comando, style='Action.TButton')
            btn.pack(side=tk.LEFT, padx=5)
    
    def cargar_pizzas_disponibles(self):
        """Carga las pizzas disponibles desde la base de datos"""
        try:
            db = obtener_conexion()
            
            # Limpiar la tabla
            for item in self.tree_pizzas.get_children():
                self.tree_pizzas.delete(item)
            
            # Cargar pizzas disponibles
            pizzas = db.ejecutar_consulta("""
                SELECT id, nombre, precio, categoria
                FROM pizzas 
                WHERE disponible = 1
                ORDER BY nombre
            """)
            
            for pizza in pizzas:
                self.tree_pizzas.insert('', 'end', values=(
                    pizza['id'],
                    pizza['nombre'],
                    f"${pizza['precio']:.2f}",
                    pizza['categoria']
                ))
            
            db.desconectar()
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar pizzas: {str(e)}")
    
    def buscar_pizzas(self, *args):
        """Busca pizzas según el criterio de búsqueda"""
        busqueda = self.var_busqueda_pizza.get().lower()
        
        if not busqueda:
            self.cargar_pizzas_disponibles()
            return
        
        try:
            db = obtener_conexion()
            
            # Limpiar la tabla
            for item in self.tree_pizzas.get_children():
                self.tree_pizzas.delete(item)
            
            # Buscar pizzas
            pizzas = db.ejecutar_consulta("""
                SELECT id, nombre, precio, categoria
                FROM pizzas 
                WHERE disponible = 1 AND (LOWER(nombre) LIKE ? OR LOWER(categoria) LIKE ?)
                ORDER BY nombre
            """, (f"%{busqueda}%", f"%{busqueda}%"))
            
            for pizza in pizzas:
                self.tree_pizzas.insert('', 'end', values=(
                    pizza['id'],
                    pizza['nombre'],
                    f"${pizza['precio']:.2f}",
                    pizza['categoria']
                ))
            
            db.desconectar()
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al buscar pizzas: {str(e)}")
    
    def limpiar_busqueda_pizzas(self):
        """Limpia la búsqueda de pizzas"""
        self.var_busqueda_pizza.set("")
        self.cargar_pizzas_disponibles()
    
    def seleccionar_pizza_rapida(self, event):
        """Selecciona una pizza rápidamente con cantidad 1"""
        self.var_cantidad.set("1")
        self.agregar_al_carrito()
    
    def agregar_al_carrito(self):
        """Agrega la pizza seleccionada al carrito"""
        seleccion = self.tree_pizzas.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Seleccione una pizza para agregar al carrito")
            return
        
        try:
            cantidad = int(self.var_cantidad.get())
            if cantidad <= 0:
                messagebox.showerror("Error", "La cantidad debe ser mayor a 0")
                return
        except ValueError:
            messagebox.showerror("Error", "La cantidad debe ser un número válido")
            return
        
        item = self.tree_pizzas.item(seleccion[0])
        pizza_id = item['values'][0]
        pizza_nombre = item['values'][1]
        precio_str = item['values'][2].replace('$', '')
        precio = float(precio_str)
        
        # Verificar si la pizza ya está en el carrito
        for i, item_carrito in enumerate(self.carrito):
            if item_carrito['pizza_id'] == pizza_id:
                self.carrito[i]['cantidad'] += cantidad
                self.carrito[i]['subtotal'] = self.carrito[i]['cantidad'] * precio
                self.actualizar_carrito()
                return
        
        # Agregar nueva pizza al carrito
        nuevo_item = {
            'pizza_id': pizza_id,
            'nombre': pizza_nombre,
            'cantidad': cantidad,
            'precio': precio,
            'subtotal': cantidad * precio
        }
        
        self.carrito.append(nuevo_item)
        self.actualizar_carrito()
        
        # Limpiar cantidad
        self.var_cantidad.set("1")
    
    def actualizar_carrito(self):
        """Actualiza la visualización del carrito"""
        # Limpiar la tabla del carrito
        for item in self.tree_carrito.get_children():
            self.tree_carrito.delete(item)
        
        # Agregar items del carrito
        subtotal_total = 0
        for item in self.carrito:
            self.tree_carrito.insert('', 'end', values=(
                item['nombre'],
                item['cantidad'],
                f"${item['precio']:.2f}",
                f"${item['subtotal']:.2f}"
            ))
            subtotal_total += item['subtotal']
        
        # Calcular totales
        impuesto = subtotal_total * 0.16  # 16% de impuesto
        total = subtotal_total + impuesto
        
        self.var_subtotal.set(f"${subtotal_total:.2f}")
        self.var_impuesto.set(f"${impuesto:.2f}")
        self.var_total.set(f"${total:.2f}")
    
    def eliminar_del_carrito(self, event):
        """Elimina un item del carrito al hacer doble clic"""
        seleccion = self.tree_carrito.selection()
        if not seleccion:
            return
        
        item = self.tree_carrito.item(seleccion[0])
        pizza_nombre = item['values'][0]
        
        respuesta = messagebox.askyesno("Confirmar eliminación", 
                                      f"¿Eliminar '{pizza_nombre}' del carrito?")
        
        if respuesta:
            # Encontrar y eliminar el item del carrito
            for i, item_carrito in enumerate(self.carrito):
                if item_carrito['nombre'] == pizza_nombre:
                    del self.carrito[i]
                    break
            
            self.actualizar_carrito()
    
    def limpiar_carrito(self):
        """Limpia todo el carrito"""
        if not self.carrito:
            messagebox.showinfo("Información", "El carrito ya está vacío")
            return
        
        respuesta = messagebox.askyesno("Confirmar limpieza", 
                                      "¿Está seguro que desea limpiar todo el carrito?")
        
        if respuesta:
            self.carrito.clear()
            self.actualizar_carrito()
    
    def guardar_cliente(self):
        """Guarda la información del cliente"""
        nombre = self.var_nombre_cliente.get().strip()
        telefono = self.var_telefono_cliente.get().strip()
        email = self.var_email_cliente.get().strip()
        direccion = self.var_direccion_cliente.get().strip()
        
        if not nombre:
            messagebox.showerror("Error", "El nombre del cliente es obligatorio")
            return
        
        try:
            db = obtener_conexion()
            
            # Verificar si el cliente ya existe por teléfono
            if telefono:
                cliente_existente = db.ejecutar_consulta("""
                    SELECT id FROM clientes WHERE telefono = ?
                """, (telefono,))
                
                if cliente_existente:
                    self.cliente_actual = cliente_existente[0]['id']
                    messagebox.showinfo("Información", "Cliente encontrado en la base de datos")
                    db.desconectar()
                    return
            
            # Insertar nuevo cliente
            comando = """
                INSERT INTO clientes (nombre, telefono, email, direccion)
                VALUES (?, ?, ?, ?)
            """
            parametros = (nombre, telefono, email, direccion)
            
            if db.ejecutar_comando(comando, parametros):
                self.cliente_actual = db.obtener_ultimo_id()
                messagebox.showinfo("Éxito", "Cliente guardado exitosamente")
            else:
                messagebox.showerror("Error", "Error al guardar el cliente")
            
            db.desconectar()
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al guardar cliente: {str(e)}")
    
    def buscar_cliente(self):
        """Busca un cliente existente"""
        # Crear ventana de búsqueda
        search_window = tk.Toplevel(self.ventana)
        search_window.title("Buscar Cliente")
        search_window.geometry("600x400")
        search_window.resizable(False, False)
        
        # Centrar la ventana
        search_window.transient(self.ventana)
        search_window.grab_set()
        
        # Frame principal
        main_frame = ttk.Frame(search_window, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Campo de búsqueda
        search_frame = ttk.Frame(main_frame)
        search_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(search_frame, text="Buscar por nombre o teléfono:", 
                 style='Header.TLabel').pack(side=tk.LEFT, padx=(0, 10))
        
        var_busqueda_cliente = tk.StringVar()
        search_entry = ttk.Entry(search_frame, textvariable=var_busqueda_cliente, width=30)
        search_entry.pack(side=tk.LEFT, padx=(0, 10))
        
        # Treeview para resultados
        columns = ('ID', 'Nombre', 'Teléfono', 'Email')
        tree_clientes = ttk.Treeview(main_frame, columns=columns, show='headings', height=10)
        
        tree_clientes.heading('ID', text='ID')
        tree_clientes.heading('Nombre', text='Nombre')
        tree_clientes.heading('Teléfono', text='Teléfono')
        tree_clientes.heading('Email', text='Email')
        
        tree_clientes.column('ID', width=50, anchor='center')
        tree_clientes.column('Nombre', width=150)
        tree_clientes.column('Teléfono', width=120)
        tree_clientes.column('Email', width=200)
        
        scrollbar_clientes = ttk.Scrollbar(main_frame, orient=tk.VERTICAL, command=tree_clientes.yview)
        tree_clientes.configure(yscrollcommand=scrollbar_clientes.set)
        
        tree_clientes.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_clientes.pack(side=tk.RIGHT, fill=tk.Y)
        
        def buscar_clientes(*args):
            busqueda = var_busqueda_cliente.get().lower()
            
            # Limpiar la tabla
            for item in tree_clientes.get_children():
                tree_clientes.delete(item)
            
            if not busqueda:
                return
            
            try:
                db = obtener_conexion()
                
                clientes = db.ejecutar_consulta("""
                    SELECT id, nombre, telefono, email
                    FROM clientes 
                    WHERE LOWER(nombre) LIKE ? OR LOWER(telefono) LIKE ?
                    ORDER BY nombre
                """, (f"%{busqueda}%", f"%{busqueda}%"))
                
                for cliente in clientes:
                    tree_clientes.insert('', 'end', values=(
                        cliente['id'],
                        cliente['nombre'],
                        cliente['telefono'] or "",
                        cliente['email'] or ""
                    ))
                
                db.desconectar()
                
            except Exception as e:
                messagebox.showerror("Error", f"Error al buscar clientes: {str(e)}")
        
        def seleccionar_cliente(event):
            seleccion = tree_clientes.selection()
            if not seleccion:
                return
            
            item = tree_clientes.item(seleccion[0])
            cliente_id = item['values'][0]
            
            try:
                db = obtener_conexion()
                
                cliente = db.ejecutar_consulta("""
                    SELECT * FROM clientes WHERE id = ?
                """, (cliente_id,))
                
                if cliente:
                    cliente_data = cliente[0]
                    self.var_nombre_cliente.set(cliente_data['nombre'])
                    self.var_telefono_cliente.set(cliente_data['telefono'] or "")
                    self.var_email_cliente.set(cliente_data['email'] or "")
                    self.var_direccion_cliente.set(cliente_data['direccion'] or "")
                    self.cliente_actual = cliente_data['id']
                
                db.desconectar()
                search_window.destroy()
                
            except Exception as e:
                messagebox.showerror("Error", f"Error al cargar cliente: {str(e)}")
        
        var_busqueda_cliente.trace('w', buscar_clientes)
        tree_clientes.bind('<Double-1>', seleccionar_cliente)
        
        # Botones
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Button(button_frame, text="Cerrar", 
                  command=search_window.destroy).pack(side=tk.RIGHT)
    
    def procesar_venta(self):
        """Procesa la venta completa"""
        if not self.carrito:
            messagebox.showwarning("Advertencia", "El carrito está vacío")
            return
        
        if not self.cliente_actual:
            messagebox.showwarning("Advertencia", "Debe seleccionar o registrar un cliente")
            return
        
        # Calcular totales
        subtotal = sum(item['subtotal'] for item in self.carrito)
        impuesto = subtotal * 0.16
        total = subtotal + impuesto
        
        # Confirmar venta
        mensaje = f"""Confirmar Venta:
        
Cliente: {self.var_nombre_cliente.get()}
Items: {len(self.carrito)}
Subtotal: ${subtotal:.2f}
Impuesto: ${impuesto:.2f}
TOTAL: ${total:.2f}

¿Procesar esta venta?"""
        
        respuesta = messagebox.askyesno("Confirmar Venta", mensaje)
        
        if not respuesta:
            return
        
        try:
            db = obtener_conexion()
            
            # Insertar venta
            comando_venta = """
                INSERT INTO ventas (cliente_id, total, metodo_pago, observaciones)
                VALUES (?, ?, ?, ?)
            """
            observaciones = f"Venta procesada el {datetime.now().strftime('%d/%m/%Y %H:%M')}"
            parametros_venta = (self.cliente_actual, total, self.var_metodo_pago.get(), observaciones)
            
            if not db.ejecutar_comando(comando_venta, parametros_venta):
                messagebox.showerror("Error", "Error al procesar la venta")
                db.desconectar()
                return
            
            venta_id = db.obtener_ultimo_id()
            
            # Insertar detalles de venta
            for item in self.carrito:
                comando_detalle = """
                    INSERT INTO detalle_ventas (venta_id, pizza_id, cantidad, precio_unitario, subtotal)
                    VALUES (?, ?, ?, ?, ?)
                """
                parametros_detalle = (
                    venta_id,
                    item['pizza_id'],
                    item['cantidad'],
                    item['precio'],
                    item['subtotal']
                )
                
                if not db.ejecutar_comando(comando_detalle, parametros_detalle):
                    messagebox.showerror("Error", "Error al procesar los detalles de la venta")
                    db.desconectar()
                    return
            
            db.desconectar()
            
            messagebox.showinfo("Éxito", f"Venta procesada exitosamente!\n\nNúmero de venta: {venta_id}\nTotal: ${total:.2f}")
            
            # Limpiar para nueva venta
            self.nueva_venta()
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al procesar la venta: {str(e)}")
    
    def nueva_venta(self):
        """Prepara el sistema para una nueva venta"""
        self.carrito.clear()
        self.cliente_actual = None
        self.actualizar_carrito()
        
        # Limpiar formulario del cliente
        self.var_nombre_cliente.set("")
        self.var_telefono_cliente.set("")
        self.var_email_cliente.set("")
        self.var_direccion_cliente.set("")
        self.var_metodo_pago.set("Efectivo")
        
        # Limpiar búsqueda de pizzas
        self.var_busqueda_pizza.set("")
        self.cargar_pizzas_disponibles()
    
    def cerrar_ventana(self):
        """Cierra la ventana"""
        if self.carrito:
            respuesta = messagebox.askyesno("Confirmar salida", 
                                          "Hay items en el carrito. ¿Está seguro que desea salir?")
            if not respuesta:
                return
        
        self.ventana.destroy()
    
    def ejecutar(self):
        """Inicia el bucle principal de la aplicación"""
        self.ventana.mainloop()

def main():
    """Función principal"""
    try:
        app = GestorVentas()
        app.ejecutar()
    except Exception as e:
        messagebox.showerror("Error crítico", f"Error al iniciar el módulo: {str(e)}")

if __name__ == "__main__":
    main()
