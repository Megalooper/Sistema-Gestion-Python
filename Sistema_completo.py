import tkinter as tk
from tkinter import messagebox, filedialog, ttk
import sqlite3
import hashlib # Para encriptar contraseñas
import csv

# ==========================================
# 1. MÓDULO DE BASE DE DATOS Y SEGURIDAD
# ==========================================

def init_db():
    conn = sqlite3.connect("sistema_erwin.db")
    cursor = conn.cursor()
    # Tabla de Usuarios (Login)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)
    # Tabla de Clientes (CRUD)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS clientes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            correo TEXT,
            telefono TEXT,
            observaciones TEXT
        )
    """)
    conn.commit()
    conn.close()

def hash_password(password):
    # Convierte "1234" en una cadena encriptada ilegible
    return hashlib.sha256(password.encode()).hexdigest()

def registrar_usuario_inicial():
    # Crea un usuario admin si no existe
    conn = sqlite3.connect("sistema_erwin.db")
    cursor = conn.cursor()
    try:
        pass_encriptada = hash_password("admin123")
        cursor.execute("INSERT INTO usuarios (username, password) VALUES (?, ?)", ("admin", pass_encriptada))
        conn.commit()
        print("Usuario 'admin' creado con clave 'admin123'")
    except sqlite3.IntegrityError:
        pass # Ya existe, no hacemos nada
    conn.close()

# ==========================================
# 2. HERRAMIENTAS DEL SISTEMA (FUNCIONES)
# ==========================================

def abrir_calculadora():
    # Ventana hija
    ventana_calc = tk.Toplevel()
    ventana_calc.title("Calculadora de Honorarios")
    ventana_calc.geometry("300x250")

    def calcular():
        try:
            horas = float(entry_horas.get())
            materiales = float(entry_mat.get()) if entry_mat.get() else 0
            tarifa = 20 # $20 la hora
            total = (horas * tarifa) + materiales
            lbl_res.config(text=f"Total: ${total:.2f}", fg="green")
        except ValueError:
            messagebox.showerror("Error", "Ingresa números válidos.")

    tk.Label(ventana_calc, text="Horas Trabajadas:").pack(pady=5)
    entry_horas = tk.Entry(ventana_calc)
    entry_horas.pack()
    
    tk.Label(ventana_calc, text="Gastos Extra ($):").pack(pady=5)
    entry_mat = tk.Entry(ventana_calc)
    entry_mat.pack()

    tk.Button(ventana_calc, text="CALCULAR", bg="#4CAF50", fg="white", command=calcular).pack(pady=15)
    lbl_res = tk.Label(ventana_calc, text="Total: $0.00", font=("Arial", 14, "bold"))
    lbl_res.pack()

def abrir_crm_clientes():
    ventana_crm = tk.Toplevel()
    ventana_crm.title("Gestión de Clientes (CRUD)")
    ventana_crm.geometry("700x500")

    # --- Funciones internas del CRM ---
    def cargar_tabla():
        for item in tabla.get_children():
            tabla.delete(item)
        conn = sqlite3.connect("sistema_erwin.db")
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM clientes ORDER BY id DESC")
        for row in cursor.fetchall():
            tabla.insert("", tk.END, values=row)
        conn.close()

    def guardar():
        if not entry_nombre.get():
            messagebox.showwarning("Error", "Nombre obligatorio")
            return
        conn = sqlite3.connect("sistema_erwin.db")
        cursor = conn.cursor()
        cursor.execute("INSERT INTO clientes (nombre, correo, telefono, observaciones) VALUES (?,?,?,?)",
                       (entry_nombre.get(), entry_correo.get(), entry_tel.get(), txt_obs.get("1.0", "end-1c")))
        conn.commit()
        conn.close()
        cargar_tabla()
        limpiar()

    def eliminar():
        sel = tabla.selection()
        if sel:
            if messagebox.askyesno("Confirmar", "¿Borrar cliente?"):
                id_cliente = tabla.item(sel)['values'][0]
                conn = sqlite3.connect("sistema_erwin.db")
                conn.execute("DELETE FROM clientes WHERE id=?", (id_cliente,))
                conn.commit()
                conn.close()
                cargar_tabla()

    def exportar():
        f = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV", "*.csv")])
        if f:
            conn = sqlite3.connect("sistema_erwin.db")
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM clientes")
            with open(f, 'w', newline='', encoding='utf-8') as archivo:
                writer = csv.writer(archivo)
                writer.writerow([i[0] for i in cursor.description])
                writer.writerows(cursor.fetchall())
            conn.close()
            messagebox.showinfo("Exportado", "Datos guardados.")

    def limpiar():
        entry_nombre.delete(0, tk.END)
        entry_correo.delete(0, tk.END)
        entry_tel.delete(0, tk.END)
        txt_obs.delete("1.0", tk.END)

    # --- GUI del CRM ---
    frame_form = tk.LabelFrame(ventana_crm, text="Datos del Cliente")
    frame_form.pack(fill="x", padx=10, pady=5)

    tk.Label(frame_form, text="Nombre:").grid(row=0, column=0)
    entry_nombre = tk.Entry(frame_form); entry_nombre.grid(row=0, column=1)
    
    tk.Label(frame_form, text="Correo:").grid(row=0, column=2)
    entry_correo = tk.Entry(frame_form); entry_correo.grid(row=0, column=3)

    tk.Label(frame_form, text="Tel:").grid(row=1, column=0)
    entry_tel = tk.Entry(frame_form); entry_tel.grid(row=1, column=1)

    tk.Label(frame_form, text="Notas:").grid(row=1, column=2)
    txt_obs = tk.Text(frame_form, width=20, height=3); txt_obs.grid(row=1, column=3)

    frame_btns = tk.Frame(ventana_crm)
    frame_btns.pack(pady=5)
    tk.Button(frame_btns, text="GUARDAR", bg="green", fg="white", command=guardar).pack(side=tk.LEFT, padx=5)
    tk.Button(frame_btns, text="ELIMINAR", bg="red", fg="white", command=eliminar).pack(side=tk.LEFT, padx=5)
    tk.Button(frame_btns, text="EXPORTAR EXCEL", bg="blue", fg="white", command=exportar).pack(side=tk.LEFT, padx=5)

    # Tabla
    cols = ("ID", "Nombre", "Correo", "Tel", "Notas")
    tabla = ttk.Treeview(ventana_crm, columns=cols, show="headings")
    for col in cols: tabla.heading(col, text=col)
    tabla.pack(fill="both", expand=True, padx=10, pady=10)
    
    cargar_tabla()

# ==========================================
# 3. INTERFAZ PRINCIPAL (LOGIN Y MENU)
# ==========================================

def mostrar_menu_principal():
    # Ocultar login y mostrar menú
    root.withdraw() 
    menu = tk.Toplevel()
    menu.title("Sistema Erwin V3.0 - Dashboard")
    menu.geometry("400x400")
    
    # Al cerrar el menú, cerramos todo el programa
    menu.protocol("WM_DELETE_WINDOW", root.quit)

    tk.Label(menu, text="Bienvenido, Erwin", font=("Arial", 20, "bold")).pack(pady=20)
    
    tk.Button(menu, text="👥 GESTIÓN DE CLIENTES", font=("Arial", 12), bg="#2196F3", fg="white", width=25, height=2, command=abrir_crm_clientes).pack(pady=10)
    tk.Button(menu, text="🧮 CALCULADORA COTIZACIÓN", font=("Arial", 12), bg="#FF9800", fg="white", width=25, height=2, command=abrir_calculadora).pack(pady=10)
    tk.Button(menu, text="🚪 CERRAR SESIÓN", font=("Arial", 10), bg="#9E9E9E", fg="white", command=root.quit).pack(pady=30)

def intentar_login():
    user = entry_user.get()
    password = entry_pass.get()
    
    pass_hash = hash_password(password)
    
    conn = sqlite3.connect("sistema_erwin.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM usuarios WHERE username=? AND password=?", (user, pass_hash))
    usuario = cursor.fetchone()
    conn.close()
    
    if usuario:
        mostrar_menu_principal()
    else:
        messagebox.showerror("Error", "Usuario o contraseña incorrectos")

def registrar_nuevo_user():
    # Función rápida para crear usuarios desde la interfaz (útil para pruebas)
    user = entry_user.get()
    password = entry_pass.get()
    if not user or not password:
        messagebox.showwarning("Ojo", "Llena los campos para registrarte")
        return
        
    try:
        conn = sqlite3.connect("sistema_erwin.db")
        conn.execute("INSERT INTO usuarios (username, password) VALUES (?, ?)", (user, hash_password(password)))
        conn.commit()
        conn.close()
        messagebox.showinfo("Éxito", "Usuario registrado. Ahora puedes iniciar sesión.")
    except:
        messagebox.showerror("Error", "El usuario ya existe.")

# --- ARRANQUE DE LA APLICACIÓN ---
init_db()
registrar_usuario_inicial() # Crea admin/admin123 si no existe

root = tk.Tk()
root.title("Login - Sistema Erwin")
root.geometry("300x350")

tk.Label(root, text="INICIAR SESIÓN", font=("Arial", 16, "bold")).pack(pady=20)

tk.Label(root, text="Usuario:").pack()
entry_user = tk.Entry(root, font=("Arial", 12))
entry_user.pack(pady=5)

tk.Label(root, text="Contraseña:").pack()
entry_pass = tk.Entry(root, font=("Arial", 12), show="*") # Oculta la clave con asteriscos
entry_pass.pack(pady=5)

tk.Button(root, text="ENTRAR", bg="#4CAF50", fg="white", font=("Arial", 12, "bold"), width=15, command=intentar_login).pack(pady=20)

tk.Button(root, text="Registrar Nuevo Usuario", fg="blue", relief="flat", command=registrar_nuevo_user).pack(pady=5)

tk.Label(root, text="Usuario por defecto:\nadmin / admin123", fg="gray").pack(side=tk.BOTTOM, pady=10)

root.mainloop()