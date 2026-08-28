import sys
import oracledb

# --- DATOS DE CONEXIÓN ---
local_dsn = "tcps://db.freesql.com:2484/23ai_34ui2"
USER = "POSADANOHEMI56_SCHEMA_TAI1X"
PASSWORD = "TU_CONTRASEÑA"


def get_connection():
    """Abre la conexión con Oracle Database."""
    return oracledb.connect(
        user=USER,
        password=PASSWORD,
        dsn=local_dsn,
    )

#crea la tabla si no existe
def preparar_tabla():
    """Crea la tabla 'jobs' si no existe en la base de datos."""
    sql = """
        BEGIN
            EXECUTE IMMEDIATE '
                CREATE TABLE jobs (
                    job_id VARCHAR2(10),
                    job_title VARCHAR2(35) CONSTRAINT job_title_nn NOT NULL,
                    min_salary NUMBER(6),
                    max_salary NUMBER(6),
                    CONSTRAINT job_id_pk PRIMARY KEY (job_id)
                )';
        EXCEPTION
            WHEN OTHERS THEN
                IF SQLCODE != -955 THEN RAISE; END IF;
        END;
    """
    try:
        with get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(sql)
                print("[+] Verificación de tabla 'JOBS' completada.")
    except Exception as e:
        print(f"[-] Error al verificar la tabla: {e}")


def crear_job():
    """CREATE: Solicita datos e inserta un registro."""
    print("\n--- REGISTRAR NUEVO PUESTO ---")
    job_id = input("ID del puesto (ej. PY_DEV): ").strip().upper()
    job_title = input("Título del puesto: ").strip()
    min_salary = float(input("Salario mínimo: "))
    max_salary = float(input("Salario máximo: "))

    sql = "INSERT INTO jobs (job_id, job_title, min_salary, max_salary) VALUES (:1, :2, :3, :4)"
    try:
        with get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(sql, (job_id, job_title, min_salary, max_salary))
                conn.commit()
                print(f"[+] Éxito: Puesto '{job_id}' registrado.")
    except Exception as e:
        print(f"[-] Error al insertar: {e}")


def leer_jobs():
    """READ: Consulta y muestra todos los registros."""
    sql = "SELECT job_id, job_title, min_salary, max_salary FROM jobs ORDER BY job_id"
    try:
        with get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(sql)
                filas = cursor.fetchall()
                print("\n=================== REGISTROS EN 'JOBS' ===================")
                if not filas:
                    print("(La tabla está vacía)")
                else:
                    for f in filas:
                        print(
                            f"ID: {f[0]:<10} | Título: {f[1]:<25} | Min: ${f[2]:<8} | Max: ${f[3]:<8}"
                        )
                print(
                    "===========================================================\n"
                )
    except Exception as e:
        print(f"[-] Error al consultar: {e}")


def actualizar_salario():
    """UPDATE: Modifica los salarios de un puesto existente."""
    print("\n--- ACTUALIZAR SALARIOS DE UN PUESTO ---")
    job_id = input("Ingrese el ID del puesto a actualizar: ").strip().upper()
    nuevo_min = float(input("Nuevo salario mínimo: "))
    nuevo_max = float(input("Nuevo salario máximo: "))

    sql = "UPDATE jobs SET min_salary = :1, max_salary = :2 WHERE job_id = :3"
    try:
        with get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(sql, (nuevo_min, nuevo_max, job_id))
                conn.commit()
                if cursor.rowcount > 0:
                    print(f"[~] Éxito: Salarios de '{job_id}' actualizados.")
                else:
                    print(
                        f"[!] No se encontró ningún puesto con el ID '{job_id}'."
                    )
    except Exception as e:
        print(f"[-] Error al actualizar: {e}")


def eliminar_job():
    """DELETE: Elimina un puesto por su ID."""
    print("\n--- ELIMINAR UN PUESTO ---")
    job_id = input("Ingrese el ID del puesto a eliminar: ").strip().upper()

    sql = "DELETE FROM jobs WHERE job_id = :1"
    try:
        with get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(sql, (job_id,))
                conn.commit()
                if cursor.rowcount > 0:
                    print(f"[-] Éxito: Puesto '{job_id}' eliminado.")
                else:
                    print(
                        f"[!] No se encontró ningún puesto con el ID '{job_id}'."
                    )
    except Exception as e:
        print(f"[-] Error al eliminar: {e}")


# --- MENÚ PRINCIPAL INTERACTIVO ---
def menu():
    preparar_tabla()

    while True:
        print("      SISTEMA DE GESTIÓN DE JOBS")
        print("=" * 40)
        print("1. Agregar nuevo puesto (Create)")
        print("2. Consultar puestos (Read)")
        print("3. Actualizar salarios (Update)")
        print("4. Eliminar puesto (Delete)")
        print("5. Salir")

        opcion = input("Seleccione una opción (1-5): ").strip()

        if opcion == "1":
            crear_job()
        elif opcion == "2":
            leer_jobs()
        elif opcion == "3":
            actualizar_salario()
        elif opcion == "4":
            eliminar_job()
        elif opcion == "5":
            print("\n¡Gracias por usar el sistema! Saliendo...")
            sys.exit()
        else:
            print("\n[!] Opción no válida. Intente de nuevo.")


if __name__ == "__main__":
    menu()