import mysql.connector
import hashlib
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

# -------------------------------
# Conexión a la base de datos
# -------------------------------
def conectar():
    return mysql.connector.connect(
        host="localhost",
        user="tu_usuario",
        password="tu_contraseña",
        database="tu_base_de_datos"
    )

# -------------------------------
# Funciones auxiliares
# -------------------------------
def hash_md5(texto):
    return hashlib.md5(texto.encode()).hexdigest()

def existe_paciente(cursor, num_paciente):
    cursor.execute("SELECT * FROM Pacientes WHERE NumPaciente = %s", (num_paciente,))
    return cursor.fetchone() is not None

def exportar_pdf(registros, nombre_archivo="resultado.pdf"):
    c = canvas.Canvas(nombre_archivo, pagesize=letter)
    width, height = letter
    y = height - 50
    c.setFont("Helvetica", 12)
    for r in registros:
        texto = ", ".join(str(x) for x in r)
        c.drawString(50, y, texto)
        y -= 20
        if y < 50:
            c.showPage()
            y = height - 50
    c.save()
    print(f"PDF generado: {nombre_archivo}")

# -------------------------------
# Autenticación de usuarios
# -------------------------------
def verificar_usuario(username: str, password: str) -> bool:
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT 1 FROM Usuarios WHERE username = %s AND password_md5 = %s",
        (username, hash_md5(password))
    )
    ok = cursor.fetchone() is not None
    conn.close()
    return ok

def login_prompt() -> bool:
    print("\n=== LOGIN DE USUARIO ===")
    username = input("Usuario: ").strip()
    password = input("Password: ").strip()
    if verificar_usuario(username, password):
        print("Acceso concedido.")
        return True
    else:
        print("Acceso denegado.")
        return False

# -------------------------------
# Operaciones sobre Pacientes
# -------------------------------
def ingresar_paciente():
    conn = conectar()
    cursor = conn.cursor()
    num = input("Número de paciente: ")
    if existe_paciente(cursor, num):
        print("Ya existe ese paciente.")
        conn.close()
        return
    cod = input("Código de acceso: ")
    peso = float(input("Peso: "))
    fecha = input("Fecha de nacimiento (YYYY-MM-DD): ")
    cod_hash = hash_md5(cod)
    cursor.execute("INSERT INTO Pacientes VALUES (%s, %s, %s, %s)", (num, cod_hash, peso, fecha))
    conn.commit()
    print("Paciente ingresado.")
    conn.close()

def login_paciente():
    conn = conectar()
    cursor = conn.cursor()
    num = input("Número de paciente: ")
    cod = input("Código de acceso: ")
    cod_hash = hash_md5(cod)
    cursor.execute("SELECT * FROM Pacientes WHERE NumPaciente = %s AND codAcceso = %s", (num, cod_hash))
    resultado = cursor.fetchone()
    if resultado:
        print("Registro encontrado:", resultado)
    else:
        print("No existe ese registro.")
    conn.close()

def mostrar_todos():
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM Pacientes")
    registros = cursor.fetchall()
    for r in registros:
        print(r)
    exportar_pdf(registros, "todos_los_pacientes.pdf")
    conn.close()

def mostrar_mayores_80():
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM Pacientes WHERE peso > 80")
    registros = cursor.fetchall()
    if registros:
        for r in registros:
            print(r)
        exportar_pdf(registros, "pacientes_mayores_80.pdf")
    else:
        print("No hay pacientes con peso mayor a 80.")
    conn.close()

def modificar_paciente():
    conn = conectar()
    cursor = conn.cursor()
    num = input("Número de paciente a modificar: ")
    if not existe_paciente(cursor, num):
        print("No existe ese paciente.")
        conn.close()
        return
    print("1. Modificar peso\n2. Modificar fecha de nacimiento")
    opcion = input("Elige opción: ")
    if opcion == "1":
        nuevo_peso = float(input("Nuevo peso: "))
        cursor.execute("UPDATE Pacientes SET peso = %s WHERE NumPaciente = %s", (nuevo_peso, num))
    elif opcion == "2":
        nueva_fecha = input("Nueva fecha (YYYY-MM-DD): ")
        cursor.execute("UPDATE Pacientes SET fechaNac = %s WHERE NumPaciente = %s", (nueva_fecha, num))
    else:
        print("Opción inválida.")
        conn.close()
        return
    conn.commit()
    print("Datos modificados.")
    conn.close()

def eliminar_paciente():
    conn = conectar()
    cursor = conn.cursor()
    num = input("Número de paciente a eliminar: ")
    if not existe_paciente(cursor, num):
        print("No existe ese paciente.")
        conn.close()
        return
    cursor.execute("DELETE FROM Pacientes WHERE NumPaciente = %s", (num,))
    conn.commit()
    print("Registro eliminado.")
    conn.close()

# -------------------------------
# Atenciones médicas
# -------------------------------
def crear_atencion():
    conn = conectar()
    cursor = conn.cursor()
    num = input("Número de paciente: ")
    if not existe_paciente(cursor, num):
        print("No se puede crear atención: el paciente no existe.")
        conn.close()
        return
    motivo = input("Motivo de atención: ")
    fecha = input("Fecha (YYYY-MM-DD): ")
    cursor.execute("INSERT INTO Atenciones (NumPaciente, motivo, fecha) VALUES (%s, %s, %s)", (num, motivo, fecha))
    conn.commit()
    print("Atención registrada.")
    conn.close()

# -------------------------------
# Menú principal
# -------------------------------
def menu():
    if not login_prompt():
        return

    while True:
        print("\n--- MENÚ PRINCIPAL ---")
        print("1. Ingresar paciente")
        print("2. Login paciente")
        print("3. Mostrar todos los pacientes")
        print("4. Mostrar pacientes con peso > 80")
        print("5. Modificar paciente")
        print("6. Eliminar paciente")
        print("7. Crear atención médica")
        print("8. Salir")
        opcion = input("Elige opción: ").strip()
        if opcion == "1":
            ingresar_paciente()
        elif opcion == "2":
            login_paciente()
        elif opcion == "3":
            mostrar_todos()
        elif opcion == "4":
            mostrar_mayores_80()
        elif opcion == "5":
            modificar_paciente()
        elif opcion == "6":
            eliminar_paciente()
        elif opcion == "7":
            crear_atencion()
        elif opcion == "8":
            print("Saliendo...")
            break
        else:
            print("Opción inválida.")

# -------------------------------
# Punto de entrada
# -------------------------------
if __name__ == "__main__":
    menu()
