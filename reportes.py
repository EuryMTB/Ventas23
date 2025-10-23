import tkinter as tk
from tkinter import messagebox, ttk
from conexion_db import obtener_conexion
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import pandas as pd

class GestorReportes:
    def __init__(self):
        self.ventana = tk.Tk()
        self.configurar_ventana()
        self.crear_interfaz()
        
    def configurar_ventana(self):
        self.ventana.title("📊 Reportes y Análisis")
        self.ventana.geometry("1200x800")
        self.ventana.resizable(True, True)
        self.ventana.eval('tk::PlaceWindow . center')
        
        self.ventana.configure(bg='#fff8e1')
        
        style = ttk.Style()
        style.theme_use('clam')
        
        style.configure('Title.TLabel', 
                       font=('Segoe UI', 18, 'bold'),
                       foreground='#2c3e50',
                       background='#fff8e1')
        
        style.configure('Header.TLabel',
                       font=('Segoe UI', 12, 'bold'),
                       foreground='#34495e',
                       background='#fff8e1')
        
        style.configure('Action.TButton',
                       font=('Segoe UI', 10, 'bold'),
                       padding=(10, 5))
        
        style.map('Action.TButton',
                 background=[('active', '#ffa726'),
                           ('pressed', '#ff9800')])
    
    def crear_interfaz(self):
        """Crea la interfaz de usuario"""
        # Frame principal
        main_frame = ttk.Frame(self.ventana, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Título
        titulo = ttk.Label(main_frame, text="📊 Reportes y Análisis", style='Title.TLabel')
        titulo.pack(pady=(0, 20))
        
        # Frame para controles
        control_frame = ttk.LabelFrame(main_frame, text="Filtros y Controles", padding="15")
        control_frame.pack(fill=tk.X, pady=(0, 20))
        
        self.crear_controles(control_frame)
        
        # Frame para contenido
        content_frame = ttk.Frame(main_frame)
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # Notebook para pestañas
        self.notebook = ttk.Notebook(content_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        # Crear pestañas
        self.crear_pestanas()
        
        # Frame de botones
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(20, 0))
        
        self.crear_botones(button_frame)
    
    def crear_controles(self, parent):
        """Crea los controles de filtros"""
        # Frame para fechas
        date_frame = ttk.Frame(parent)
        date_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(date_frame, text="Fecha desde:", style='Header.TLabel').pack(side=tk.LEFT, padx=(0, 5))
        
        self.var_fecha_desde = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
        fecha_desde_entry = ttk.Entry(date_frame, textvariable=self.var_fecha_desde, width=12)
        fecha_desde_entry.pack(side=tk.LEFT, padx=(0, 20))
        
        ttk.Label(date_frame, text="Fecha hasta:", style='Header.TLabel').pack(side=tk.LEFT, padx=(0, 5))
        
        self.var_fecha_hasta = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
        fecha_hasta_entry = ttk.Entry(date_frame, textvariable=self.var_fecha_hasta, width=12)
        fecha_hasta_entry.pack(side=tk.LEFT, padx=(0, 20))
        
        # Botones de filtros rápidos
        ttk.Button(date_frame, text="Hoy", 
                  command=lambda: self.establecer_filtro_rapido("hoy")).pack(side=tk.LEFT, padx=2)
        ttk.Button(date_frame, text="Esta Semana", 
                  command=lambda: self.establecer_filtro_rapido("semana")).pack(side=tk.LEFT, padx=2)
        ttk.Button(date_frame, text="Este Mes", 
                  command=lambda: self.establecer_filtro_rapido("mes")).pack(side=tk.LEFT, padx=2)
        ttk.Button(date_frame, text="Últimos 30 días", 
                  command=lambda: self.establecer_filtro_rapido("30_dias")).pack(side=tk.LEFT, padx=2)
        
        # Frame para botones de actualización
        update_frame = ttk.Frame(parent)
        update_frame.pack(fill=tk.X)
        
        ttk.Button(update_frame, text="🔄 Actualizar Reportes", 
                  command=self.actualizar_todos_reportes, style='Action.TButton').pack(side=tk.LEFT, padx=(0, 10))
        
        ttk.Button(update_frame, text="📈 Generar Gráficos", 
                  command=self.generar_graficos, style='Action.TButton').pack(side=tk.LEFT)
    
    def crear_pestanas(self):
        """Crea las pestañas del notebook"""
        # Pestaña de resumen general
        self.frame_resumen = ttk.Frame(self.notebook)
        self.notebook.add(self.frame_resumen, text="📋 Resumen General")
        self.crear_resumen_general()
        
        # Pestaña de ventas por pizza
        self.frame_ventas_pizza = ttk.Frame(self.notebook)
        self.notebook.add(self.frame_ventas_pizza, text="🍕 Ventas por Pizza")
        self.crear_ventas_pizza()
        
        # Pestaña de ventas por cliente
        self.frame_ventas_cliente = ttk.Frame(self.notebook)
        self.notebook.add(self.frame_ventas_cliente, text="👥 Ventas por Cliente")
        self.crear_ventas_cliente()
        
        # Pestaña de ventas por fecha
        self.frame_ventas_fecha = ttk.Frame(self.notebook)
        self.notebook.add(self.frame_ventas_fecha, text="📅 Ventas por Fecha")
        self.crear_ventas_fecha()
        
        # Pestaña de gráficos
        self.frame_graficos = ttk.Frame(self.notebook)
        self.notebook.add(self.frame_graficos, text="📈 Gráficos")
        self.crear_graficos()
    
    def crear_resumen_general(self):
        """Crea la pestaña de resumen general"""
        # Frame para métricas principales
        metrics_frame = ttk.LabelFrame(self.frame_resumen, text="Métricas Principales", padding="15")
        metrics_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Variables para las métricas
        self.var_total_ventas = tk.StringVar(value="$0.00")
        self.var_total_pizzas = tk.StringVar(value="0")
        self.var_total_clientes = tk.StringVar(value="0")
        self.var_promedio_venta = tk.StringVar(value="$0.00")
        
        # Crear métricas
        metrics = [
            ("💰 Total de Ventas:", self.var_total_ventas),
            ("🍕 Pizzas Vendidas:", self.var_total_pizzas),
            ("👥 Clientes Atendidos:", self.var_total_clientes),
            ("📊 Promedio por Venta:", self.var_promedio_venta)
        ]
        
        for i, (etiqueta, variable) in enumerate(metrics):
            row = i // 2
            col = i % 2
            
            metric_frame = ttk.Frame(metrics_frame)
            metric_frame.grid(row=row, column=col, padx=10, pady=5, sticky="ew")
            
            ttk.Label(metric_frame, text=etiqueta, style='Header.TLabel').pack(side=tk.LEFT)
            ttk.Label(metric_frame, textvariable=variable, style='Header.TLabel', 
                     foreground='#27ae60').pack(side=tk.RIGHT)
        
        # Configurar grid
        metrics_frame.columnconfigure(0, weight=1)
        metrics_frame.columnconfigure(1, weight=1)
        
        # Frame para tabla de ventas recientes
        recent_frame = ttk.LabelFrame(self.frame_resumen, text="Ventas Recientes", padding="15")
        recent_frame.pack(fill=tk.BOTH, expand=True)
        
        # Treeview para ventas recientes
        columns = ('ID', 'Cliente', 'Fecha', 'Total', 'Método Pago')
        self.tree_ventas_recientes = ttk.Treeview(recent_frame, columns=columns, show='headings', height=10)
        
        self.tree_ventas_recientes.heading('ID', text='ID')
        self.tree_ventas_recientes.heading('Cliente', text='Cliente')
        self.tree_ventas_recientes.heading('Fecha', text='Fecha')
        self.tree_ventas_recientes.heading('Total', text='Total')
        self.tree_ventas_recientes.heading('Método Pago', text='Método Pago')
        
        self.tree_ventas_recientes.column('ID', width=50, anchor='center')
        self.tree_ventas_recientes.column('Cliente', width=150)
        self.tree_ventas_recientes.column('Fecha', width=120, anchor='center')
        self.tree_ventas_recientes.column('Total', width=100, anchor='center')
        self.tree_ventas_recientes.column('Método Pago', width=120, anchor='center')
        
        scrollbar_recent = ttk.Scrollbar(recent_frame, orient=tk.VERTICAL, command=self.tree_ventas_recientes.yview)
        self.tree_ventas_recientes.configure(yscrollcommand=scrollbar_recent.set)
        
        self.tree_ventas_recientes.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_recent.pack(side=tk.RIGHT, fill=tk.Y)
    
    def crear_ventas_pizza(self):
        """Crea la pestaña de ventas por pizza"""
        # Treeview para ventas por pizza
        columns = ('Pizza', 'Cantidad Vendida', 'Total Vendido', 'Promedio por Unidad')
        self.tree_ventas_pizza = ttk.Treeview(self.frame_ventas_pizza, columns=columns, show='headings', height=15)
        
        self.tree_ventas_pizza.heading('Pizza', text='Pizza')
        self.tree_ventas_pizza.heading('Cantidad Vendida', text='Cantidad Vendida')
        self.tree_ventas_pizza.heading('Total Vendido', text='Total Vendido')
        self.tree_ventas_pizza.heading('Promedio por Unidad', text='Promedio por Unidad')
        
        self.tree_ventas_pizza.column('Pizza', width=200)
        self.tree_ventas_pizza.column('Cantidad Vendida', width=120, anchor='center')
        self.tree_ventas_pizza.column('Total Vendido', width=120, anchor='center')
        self.tree_ventas_pizza.column('Promedio por Unidad', width=120, anchor='center')
        
        scrollbar_pizza = ttk.Scrollbar(self.frame_ventas_pizza, orient=tk.VERTICAL, command=self.tree_ventas_pizza.yview)
        self.tree_ventas_pizza.configure(yscrollcommand=scrollbar_pizza.set)
        
        self.tree_ventas_pizza.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_pizza.pack(side=tk.RIGHT, fill=tk.Y)
    
    def crear_ventas_cliente(self):
        """Crea la pestaña de ventas por cliente"""
        # Treeview para ventas por cliente
        columns = ('Cliente', 'Total Compras', 'Cantidad Ventas', 'Promedio por Venta')
        self.tree_ventas_cliente = ttk.Treeview(self.frame_ventas_cliente, columns=columns, show='headings', height=15)
        
        self.tree_ventas_cliente.heading('Cliente', text='Cliente')
        self.tree_ventas_cliente.heading('Total Compras', text='Total Compras')
        self.tree_ventas_cliente.heading('Cantidad Ventas', text='Cantidad Ventas')
        self.tree_ventas_cliente.heading('Promedio por Venta', text='Promedio por Venta')
        
        self.tree_ventas_cliente.column('Cliente', width=200)
        self.tree_ventas_cliente.column('Total Compras', width=120, anchor='center')
        self.tree_ventas_cliente.column('Cantidad Ventas', width=120, anchor='center')
        self.tree_ventas_cliente.column('Promedio por Venta', width=120, anchor='center')
        
        scrollbar_cliente = ttk.Scrollbar(self.frame_ventas_cliente, orient=tk.VERTICAL, command=self.tree_ventas_cliente.yview)
        self.tree_ventas_cliente.configure(yscrollcommand=scrollbar_cliente.set)
        
        self.tree_ventas_cliente.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_cliente.pack(side=tk.RIGHT, fill=tk.Y)
    
    def crear_ventas_fecha(self):
        """Crea la pestaña de ventas por fecha"""
        # Treeview para ventas por fecha
        columns = ('Fecha', 'Total Ventas', 'Cantidad Ventas', 'Pizzas Vendidas')
        self.tree_ventas_fecha = ttk.Treeview(self.frame_ventas_fecha, columns=columns, show='headings', height=15)
        
        self.tree_ventas_fecha.heading('Fecha', text='Fecha')
        self.tree_ventas_fecha.heading('Total Ventas', text='Total Ventas')
        self.tree_ventas_fecha.heading('Cantidad Ventas', text='Cantidad Ventas')
        self.tree_ventas_fecha.heading('Pizzas Vendidas', text='Pizzas Vendidas')
        
        self.tree_ventas_fecha.column('Fecha', width=120, anchor='center')
        self.tree_ventas_fecha.column('Total Ventas', width=120, anchor='center')
        self.tree_ventas_fecha.column('Cantidad Ventas', width=120, anchor='center')
        self.tree_ventas_fecha.column('Pizzas Vendidas', width=120, anchor='center')
        
        scrollbar_fecha = ttk.Scrollbar(self.frame_ventas_fecha, orient=tk.VERTICAL, command=self.tree_ventas_fecha.yview)
        self.tree_ventas_fecha.configure(yscrollcommand=scrollbar_fecha.set)
        
        self.tree_ventas_fecha.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_fecha.pack(side=tk.RIGHT, fill=tk.Y)
    
    def crear_graficos(self):
        """Crea la pestaña de gráficos"""
        # Frame para contenedor de gráficos
        self.graficos_frame = ttk.Frame(self.frame_graficos)
        self.graficos_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Label inicial
        self.label_graficos = ttk.Label(self.graficos_frame, 
                                       text="Haga clic en 'Generar Gráficos' para ver los análisis visuales",
                                       style='Header.TLabel')
        self.label_graficos.pack(expand=True)
    
    def crear_botones(self, parent):
        """Crea los botones de acción"""
        botones = [
            ("📄 Exportar Reporte", self.exportar_reporte, '#27ae60'),
            ("🖨️ Imprimir", self.imprimir_reporte, '#3498db'),
            ("❌ Cerrar", self.cerrar_ventana, '#7f8c8d')
        ]
        
        for texto, comando, color in botones:
            btn = ttk.Button(parent, text=texto, command=comando, style='Action.TButton')
            btn.pack(side=tk.LEFT, padx=5)
    
    def establecer_filtro_rapido(self, tipo):
        """Establece filtros de fecha rápidos"""
        hoy = datetime.now()
        
        if tipo == "hoy":
            fecha_desde = hoy.strftime("%Y-%m-%d")
            fecha_hasta = hoy.strftime("%Y-%m-%d")
        elif tipo == "semana":
            fecha_desde = (hoy - timedelta(days=hoy.weekday())).strftime("%Y-%m-%d")
            fecha_hasta = hoy.strftime("%Y-%m-%d")
        elif tipo == "mes":
            fecha_desde = hoy.replace(day=1).strftime("%Y-%m-%d")
            fecha_hasta = hoy.strftime("%Y-%m-%d")
        elif tipo == "30_dias":
            fecha_desde = (hoy - timedelta(days=30)).strftime("%Y-%m-%d")
            fecha_hasta = hoy.strftime("%Y-%m-%d")
        
        self.var_fecha_desde.set(fecha_desde)
        self.var_fecha_hasta.set(fecha_hasta)
        self.actualizar_todos_reportes()
    
    def actualizar_todos_reportes(self):
        """Actualiza todos los reportes"""
        try:
            fecha_desde = self.var_fecha_desde.get()
            fecha_hasta = self.var_fecha_hasta.get()
            
            # Validar fechas
            try:
                datetime.strptime(fecha_desde, "%Y-%m-%d")
                datetime.strptime(fecha_hasta, "%Y-%m-%d")
            except ValueError:
                messagebox.showerror("Error", "Formato de fecha inválido. Use YYYY-MM-DD")
                return
            
            self.actualizar_resumen_general(fecha_desde, fecha_hasta)
            self.actualizar_ventas_pizza(fecha_desde, fecha_hasta)
            self.actualizar_ventas_cliente(fecha_desde, fecha_hasta)
            self.actualizar_ventas_fecha(fecha_desde, fecha_hasta)
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al actualizar reportes: {str(e)}")
    
    def actualizar_resumen_general(self, fecha_desde, fecha_hasta):
        """Actualiza el resumen general"""
        try:
            db = obtener_conexion()
            
            # Obtener métricas principales
            metricas = db.ejecutar_consulta("""
                SELECT 
                    COALESCE(SUM(total), 0) as total_ventas,
                    COUNT(*) as cantidad_ventas,
                    COALESCE(SUM(total) / COUNT(*), 0) as promedio_venta
                FROM ventas 
                WHERE DATE(fecha_venta) BETWEEN ? AND ?
            """, (fecha_desde, fecha_hasta))
            
            # Obtener total de pizzas vendidas
            pizzas_vendidas = db.ejecutar_consulta("""
                SELECT COALESCE(SUM(cantidad), 0) as total_pizzas
                FROM detalle_ventas dv
                JOIN ventas v ON dv.venta_id = v.id
                WHERE DATE(v.fecha_venta) BETWEEN ? AND ?
            """, (fecha_desde, fecha_hasta))
            
            # Obtener clientes únicos
            clientes_unicos = db.ejecutar_consulta("""
                SELECT COUNT(DISTINCT cliente_id) as total_clientes
                FROM ventas 
                WHERE DATE(fecha_venta) BETWEEN ? AND ?
            """, (fecha_desde, fecha_hasta))
            
            # Actualizar variables
            if metricas:
                self.var_total_ventas.set(f"${metricas[0]['total_ventas']:.2f}")
                self.var_promedio_venta.set(f"${metricas[0]['promedio_venta']:.2f}")
            
            if pizzas_vendidas:
                self.var_total_pizzas.set(str(pizzas_vendidas[0]['total_pizzas']))
            
            if clientes_unicos:
                self.var_total_clientes.set(str(clientes_unicos[0]['total_clientes']))
            
            # Actualizar tabla de ventas recientes
            ventas_recientes = db.ejecutar_consulta("""
                SELECT v.id, c.nombre as cliente, DATE(v.fecha_venta) as fecha, 
                       v.total, v.metodo_pago
                FROM ventas v
                LEFT JOIN clientes c ON v.cliente_id = c.id
                WHERE DATE(v.fecha_venta) BETWEEN ? AND ?
                ORDER BY v.fecha_venta DESC
                LIMIT 20
            """, (fecha_desde, fecha_hasta))
            
            # Limpiar tabla
            for item in self.tree_ventas_recientes.get_children():
                self.tree_ventas_recientes.delete(item)
            
            # Agregar ventas recientes
            for venta in ventas_recientes:
                self.tree_ventas_recientes.insert('', 'end', values=(
                    venta['id'],
                    venta['cliente'] or "Cliente no registrado",
                    venta['fecha'],
                    f"${venta['total']:.2f}",
                    venta['metodo_pago']
                ))
            
            db.desconectar()
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al actualizar resumen: {str(e)}")
    
    def actualizar_ventas_pizza(self, fecha_desde, fecha_hasta):
        """Actualiza las ventas por pizza"""
        try:
            db = obtener_conexion()
            
            ventas_pizza = db.ejecutar_consulta("""
                SELECT p.nombre, SUM(dv.cantidad) as cantidad_vendida,
                       SUM(dv.subtotal) as total_vendido,
                       AVG(dv.precio_unitario) as promedio_unidad
                FROM detalle_ventas dv
                JOIN pizzas p ON dv.pizza_id = p.id
                JOIN ventas v ON dv.venta_id = v.id
                WHERE DATE(v.fecha_venta) BETWEEN ? AND ?
                GROUP BY p.id, p.nombre
                ORDER BY cantidad_vendida DESC
            """, (fecha_desde, fecha_hasta))
            
            # Limpiar tabla
            for item in self.tree_ventas_pizza.get_children():
                self.tree_ventas_pizza.delete(item)
            
            # Agregar datos
            for venta in ventas_pizza:
                self.tree_ventas_pizza.insert('', 'end', values=(
                    venta['nombre'],
                    venta['cantidad_vendida'],
                    f"${venta['total_vendido']:.2f}",
                    f"${venta['promedio_unidad']:.2f}"
                ))
            
            db.desconectar()
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al actualizar ventas por pizza: {str(e)}")
    
    def actualizar_ventas_cliente(self, fecha_desde, fecha_hasta):
        """Actualiza las ventas por cliente"""
        try:
            db = obtener_conexion()
            
            ventas_cliente = db.ejecutar_consulta("""
                SELECT c.nombre, SUM(v.total) as total_compras,
                       COUNT(v.id) as cantidad_ventas,
                       AVG(v.total) as promedio_venta
                FROM ventas v
                LEFT JOIN clientes c ON v.cliente_id = c.id
                WHERE DATE(v.fecha_venta) BETWEEN ? AND ?
                GROUP BY c.id, c.nombre
                ORDER BY total_compras DESC
            """, (fecha_desde, fecha_hasta))
            
            # Limpiar tabla
            for item in self.tree_ventas_cliente.get_children():
                self.tree_ventas_cliente.delete(item)
            
            # Agregar datos
            for venta in ventas_cliente:
                self.tree_ventas_cliente.insert('', 'end', values=(
                    venta['nombre'] or "Cliente no registrado",
                    f"${venta['total_compras']:.2f}",
                    venta['cantidad_ventas'],
                    f"${venta['promedio_venta']:.2f}"
                ))
            
            db.desconectar()
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al actualizar ventas por cliente: {str(e)}")
    
    def actualizar_ventas_fecha(self, fecha_desde, fecha_hasta):
        """Actualiza las ventas por fecha"""
        try:
            db = obtener_conexion()
            
            ventas_fecha = db.ejecutar_consulta("""
                SELECT DATE(v.fecha_venta) as fecha,
                       SUM(v.total) as total_ventas,
                       COUNT(v.id) as cantidad_ventas,
                       SUM(dv.cantidad) as pizzas_vendidas
                FROM ventas v
                LEFT JOIN detalle_ventas dv ON v.id = dv.venta_id
                WHERE DATE(v.fecha_venta) BETWEEN ? AND ?
                GROUP BY DATE(v.fecha_venta)
                ORDER BY fecha DESC
            """, (fecha_desde, fecha_hasta))
            
            # Limpiar tabla
            for item in self.tree_ventas_fecha.get_children():
                self.tree_ventas_fecha.delete(item)
            
            # Agregar datos
            for venta in ventas_fecha:
                self.tree_ventas_fecha.insert('', 'end', values=(
                    venta['fecha'],
                    f"${venta['total_ventas']:.2f}",
                    venta['cantidad_ventas'],
                    venta['pizzas_vendidas'] or 0
                ))
            
            db.desconectar()
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al actualizar ventas por fecha: {str(e)}")
    
    def generar_graficos(self):
        """Genera gráficos de análisis"""
        try:
            fecha_desde = self.var_fecha_desde.get()
            fecha_hasta = self.var_fecha_hasta.get()
            
            db = obtener_conexion()
            
            # Obtener datos para gráficos
            ventas_pizza = db.ejecutar_consulta("""
                SELECT p.nombre, SUM(dv.cantidad) as cantidad
                FROM detalle_ventas dv
                JOIN pizzas p ON dv.pizza_id = p.id
                JOIN ventas v ON dv.venta_id = v.id
                WHERE DATE(v.fecha_venta) BETWEEN ? AND ?
                GROUP BY p.id, p.nombre
                ORDER BY cantidad DESC
                LIMIT 10
            """, (fecha_desde, fecha_hasta))
            
            ventas_fecha = db.ejecutar_consulta("""
                SELECT DATE(v.fecha_venta) as fecha, SUM(v.total) as total
                FROM ventas v
                WHERE DATE(v.fecha_venta) BETWEEN ? AND ?
                GROUP BY DATE(v.fecha_venta)
                ORDER BY fecha
            """, (fecha_desde, fecha_hasta))
            
            db.desconectar()
            
            if not ventas_pizza and not ventas_fecha:
                messagebox.showinfo("Información", "No hay datos para generar gráficos en el período seleccionado")
                return
            
            # Limpiar frame de gráficos
            for widget in self.graficos_frame.winfo_children():
                widget.destroy()
            
            # Crear figura con subplots
            fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(12, 8))
            fig.suptitle(f'Análisis de Ventas ({fecha_desde} a {fecha_hasta})', fontsize=16)
            
            # Gráfico 1: Ventas por pizza (barras)
            if ventas_pizza:
                nombres = [item['nombre'] for item in ventas_pizza]
                cantidades = [item['cantidad'] for item in ventas_pizza]
                
                ax1.bar(range(len(nombres)), cantidades, color='skyblue')
                ax1.set_title('Top 10 Pizzas Más Vendidas')
                ax1.set_xlabel('Pizzas')
                ax1.set_ylabel('Cantidad Vendida')
                ax1.set_xticks(range(len(nombres)))
                ax1.set_xticklabels(nombres, rotation=45, ha='right')
            
            # Gráfico 2: Ventas por pizza (pie)
            if ventas_pizza:
                nombres = [item['nombre'] for item in ventas_pizza[:5]]  # Top 5
                cantidades = [item['cantidad'] for item in ventas_pizza[:5]]
                
                ax2.pie(cantidades, labels=nombres, autopct='%1.1f%%', startangle=90)
                ax2.set_title('Distribución de Ventas (Top 5)')
            
            # Gráfico 3: Ventas por fecha (línea)
            if ventas_fecha:
                fechas = [datetime.strptime(item['fecha'], '%Y-%m-%d') for item in ventas_fecha]
                totales = [item['total'] for item in ventas_fecha]
                
                ax3.plot(fechas, totales, marker='o', linewidth=2, markersize=6)
                ax3.set_title('Ventas por Fecha')
                ax3.set_xlabel('Fecha')
                ax3.set_ylabel('Total ($)')
                ax3.tick_params(axis='x', rotation=45)
            
            # Gráfico 4: Métricas generales (barras horizontales)
            try:
                db = obtener_conexion()
                metricas = db.ejecutar_consulta("""
                    SELECT 
                        COUNT(*) as ventas,
                        SUM(total) as total_ventas,
                        AVG(total) as promedio_venta
                    FROM ventas 
                    WHERE DATE(fecha_venta) BETWEEN ? AND ?
                """, (fecha_desde, fecha_hasta))
                db.desconectar()
                
                if metricas and metricas[0]['ventas'] > 0:
                    labels = ['Total Ventas', 'Promedio por Venta']
                    values = [metricas[0]['total_ventas'], metricas[0]['promedio_venta']]
                    
                    ax4.barh(labels, values, color=['lightgreen', 'lightcoral'])
                    ax4.set_title('Métricas Generales')
                    ax4.set_xlabel('Valor ($)')
            except:
                ax4.text(0.5, 0.5, 'Sin datos disponibles', ha='center', va='center', transform=ax4.transAxes)
                ax4.set_title('Métricas Generales')
            
            # Ajustar layout
            plt.tight_layout()
            
            # Crear canvas para tkinter
            canvas = FigureCanvasTkAgg(fig, self.graficos_frame)
            canvas.draw()
            canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al generar gráficos: {str(e)}")
    
    def exportar_reporte(self):
        """Exporta el reporte actual a un archivo"""
        try:
            fecha_desde = self.var_fecha_desde.get()
            fecha_hasta = self.var_fecha_hasta.get()
            
            # Crear ventana para seleccionar tipo de exportación
            export_window = tk.Toplevel(self.ventana)
            export_window.title("Exportar Reporte")
            export_window.geometry("300x200")
            export_window.resizable(False, False)
            
            export_window.transient(self.ventana)
            export_window.grab_set()
            
            ttk.Label(export_window, text="Seleccione el formato de exportación:", 
                     style='Header.TLabel').pack(pady=20)
            
            button_frame = ttk.Frame(export_window)
            button_frame.pack(pady=20)
            
            ttk.Button(button_frame, text="📄 CSV", 
                      command=lambda: self.exportar_csv(fecha_desde, fecha_hasta, export_window)).pack(pady=5)
            
            ttk.Button(button_frame, text="📊 Excel", 
                      command=lambda: self.exportar_excel(fecha_desde, fecha_hasta, export_window)).pack(pady=5)
            
            ttk.Button(button_frame, text="Cancelar", 
                      command=export_window.destroy).pack(pady=5)
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al exportar reporte: {str(e)}")
    
    def exportar_csv(self, fecha_desde, fecha_hasta, window):
        """Exporta el reporte a CSV"""
        try:
            from tkinter import filedialog
            
            archivo = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
                title="Guardar reporte CSV"
            )
            
            if archivo:
                db = obtener_conexion()
                
                # Obtener datos completos
                ventas_completas = db.ejecutar_consulta("""
                    SELECT v.id, c.nombre as cliente, v.fecha_venta, v.total, v.metodo_pago,
                           p.nombre as pizza, dv.cantidad, dv.precio_unitario, dv.subtotal
                    FROM ventas v
                    LEFT JOIN clientes c ON v.cliente_id = c.id
                    LEFT JOIN detalle_ventas dv ON v.id = dv.venta_id
                    LEFT JOIN pizzas p ON dv.pizza_id = p.id
                    WHERE DATE(v.fecha_venta) BETWEEN ? AND ?
                    ORDER BY v.fecha_venta DESC
                """, (fecha_desde, fecha_hasta))
                
                db.desconectar()
                
                # Escribir CSV
                import csv
                with open(archivo, 'w', newline='', encoding='utf-8') as csvfile:
                    fieldnames = ['ID_Venta', 'Cliente', 'Fecha', 'Total_Venta', 'Metodo_Pago', 
                                 'Pizza', 'Cantidad', 'Precio_Unitario', 'Subtotal']
                    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                    
                    writer.writeheader()
                    for venta in ventas_completas:
                        writer.writerow({
                            'ID_Venta': venta['id'],
                            'Cliente': venta['cliente'] or 'Cliente no registrado',
                            'Fecha': venta['fecha_venta'],
                            'Total_Venta': venta['total'],
                            'Metodo_Pago': venta['metodo_pago'],
                            'Pizza': venta['pizza'] or '',
                            'Cantidad': venta['cantidad'] or '',
                            'Precio_Unitario': venta['precio_unitario'] or '',
                            'Subtotal': venta['subtotal'] or ''
                        })
                
                messagebox.showinfo("Éxito", f"Reporte exportado exitosamente a:\n{archivo}")
                window.destroy()
                
        except Exception as e:
            messagebox.showerror("Error", f"Error al exportar CSV: {str(e)}")
    
    def exportar_excel(self, fecha_desde, fecha_hasta, window):
        """Exporta el reporte a Excel"""
        try:
            messagebox.showinfo("Información", "La exportación a Excel requiere la librería 'openpyxl'.\nPor ahora, use la exportación CSV.")
            window.destroy()
        except Exception as e:
            messagebox.showerror("Error", f"Error al exportar Excel: {str(e)}")
    
    def imprimir_reporte(self):
        """Imprime el reporte actual"""
        messagebox.showinfo("Información", "Función de impresión próximamente disponible")
    
    def cerrar_ventana(self):
        """Cierra la ventana"""
        self.ventana.destroy()
    
    def ejecutar(self):
        """Inicia el bucle principal de la aplicación"""
        # Cargar reportes iniciales
        self.actualizar_todos_reportes()
        self.ventana.mainloop()

def main():
    """Función principal"""
    try:
        app = GestorReportes()
        app.ejecutar()
    except Exception as e:
        messagebox.showerror("Error crítico", f"Error al iniciar el módulo: {str(e)}")

if __name__ == "__main__":
    main()
