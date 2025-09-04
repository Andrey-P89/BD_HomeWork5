import psycopg2

def drop_table_dataabase(conn):
    with conn.cursor() as cur:
        cur.execute("""
            DROP TABLE phone; 
            DROP TABLE client
        ;""")
    conn.commit()
    return

def create_database(conn):
    with conn.cursor() as cur:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS client(
                id_client SERIAL PRIMARY KEY,
                name VARCHAR(40) NOT NULL,
                last_name VARCHAR(40) NOT NULL,
                email VARCHAR(80) UNIQUE NOT NULL
            )
        ;""")
        cur.execute("""
            CREATE TABLE IF NOT EXISTS phone(
            id_phone SERIAL PRIMARY KEY,
            client_id INTEGER NOT NULL REFERENCES client(id_client),
            number VARCHAR(20) UNIQUE NOT NULL
            )
        ;""")
    conn.commit()
    return

def add_client(conn, name, last_name, email, phone=None):
    with conn.cursor() as cur:
        cur.execute("""
            INSERT INTO client(name, last_name, email)
            VALUES(%s, %s, %s)
            RETURNING id_client
            ;""", (name, last_name, email))
        id_create_client = cur.fetchone()[0]
    if phone:
        add_phone_client_id(conn, id_create_client, phone)
    conn.commit()
    return

def add_phone_client_id(conn, client_id, phone):
    with conn.cursor() as cur:
        cur.execute("""
            INSERT INTO phone(client_id, number)
            VALUES(%s, %s)
            ;""", (client_id, phone))
    conn.commit()
    return

def delete_phone_client_id(conn, client_id):
    with conn.cursor() as cur:
        cur.execute("""
            DELETE FROM phone 
            WHERE client_id = %s
        ;""", (client_id))
    conn.commit()
    return

def delete_client(conn, id_client):
    delete_phone_client_id(conn, id_client)
    with conn.cursor() as cur:
        cur.execute("""
            DELETE FROM client
            WHERE id_client = %s
        ;""", (id_client))
    conn.commit()
    return

def edit_client(conn, id_client, name=None, last_name=None, email=None, phone=None):
    with conn.cursor() as cur:
        cur.execute("""
            UPDATE client SET name = %s, last_name = %s, email = %s
            WHERE id_client = %s
            ;""", (name, last_name, email, id_client))
    if phone:
        delete_phone_client_id(conn, id_client)
        add_phone_client_id(conn, id_client, phone)
    conn.commit()
    return

def find_client(conn, name=None, last_name=None, email=None, phone=None):
    if phone:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT * FROM client
                WHERE id_client = (
                    SELECT client_id FROM phone
                    WHERE number = %s
                    )
                ;""", (phone,))
            print(cur.fetchall())
        conn.commit()
        return
    if email:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT * FROM client
                WHERE email=%s
                ;""", (email,))
            print(cur.fetchall())
        conn.commit()
        return
    with conn.cursor() as cur:
        cur.execute("""
            SELECT * FROM client
            WHERE name = %s OR last_name=%s
            ;""", (name, last_name, email))
        print(cur.fetchall())
    conn.commit()
    return

conn = psycopg2.connect(database='netology_db', user='postgres', password='123')
# create_database(conn, )

# add_client(conn, 'Алексей', 'Крутой', '3332@mail.ru', '+19876442510')
# add_phone_client_id(conn, '2', "+79872265432210")

# edit_client(conn, '1', 'Алексей', 'Алешин', '13121@mail.ru', '12415')
find_client(conn, email='3332@mail.ru')

# delete_client(conn, '2')
# delete_phone_client_id(conn, '1')
# drop_table_database(conn)

conn.close()