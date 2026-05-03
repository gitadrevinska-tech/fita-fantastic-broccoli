import mysql.connector
import json
import os

DB_CONFIG = {
    "host": "87.110.123.151",
    "port": 3306,
    "user": "fita",
    "password": "2026-04-28",
    "database": "direct_payments"
}

def get_connection():
    return mysql.connector.connect(**DB_CONFIG)

def fetch_schema():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    db_name = "direct_payments"

    # Izgūst tabulas
    cursor.execute("""
        SELECT TABLE_NAME, TABLE_COMMENT
        FROM information_schema.TABLES
        WHERE TABLE_SCHEMA = %s AND TABLE_TYPE = 'BASE TABLE'
        ORDER BY TABLE_NAME
    """, (db_name,))
    tables_raw = cursor.fetchall()

    # Izgūst primārās atslēgas
    cursor.execute("""
        SELECT TABLE_NAME, COLUMN_NAME
        FROM information_schema.KEY_COLUMN_USAGE
        WHERE TABLE_SCHEMA = %s AND CONSTRAINT_NAME = 'PRIMARY'
    """, (db_name,))
    pk_map = {}
    for row in cursor.fetchall():
        pk_map.setdefault(row["TABLE_NAME"], set()).add(row["COLUMN_NAME"])

    # Izgūst ārējās atslēgas
    cursor.execute("""
        SELECT kcu.TABLE_NAME, kcu.COLUMN_NAME,
               kcu.REFERENCED_TABLE_NAME, kcu.REFERENCED_COLUMN_NAME
        FROM information_schema.KEY_COLUMN_USAGE kcu
        JOIN information_schema.TABLE_CONSTRAINTS tc
          ON kcu.CONSTRAINT_NAME = tc.CONSTRAINT_NAME
         AND kcu.TABLE_SCHEMA = tc.TABLE_SCHEMA
         AND kcu.TABLE_NAME = tc.TABLE_NAME
        WHERE kcu.TABLE_SCHEMA = %s AND tc.CONSTRAINT_TYPE = 'FOREIGN KEY'
    """, (db_name,))
    fk_map = {}
    for row in cursor.fetchall():
        fk_map.setdefault(row["TABLE_NAME"], {})[row["COLUMN_NAME"]] = \
            f"FK -> {row['REFERENCED_TABLE_NAME']}.{row['REFERENCED_COLUMN_NAME']}"

    # Savieno visu kopā
    schema = {"database": db_name, "tables": []}

    for tbl in tables_raw:
        table_name = tbl["TABLE_NAME"]
        cursor.execute("""
            SELECT COLUMN_NAME, COLUMN_TYPE, IS_NULLABLE, EXTRA, COLUMN_COMMENT
            FROM information_schema.COLUMNS
            WHERE TABLE_SCHEMA = %s AND TABLE_NAME = %s
            ORDER BY ORDINAL_POSITION
        """, (db_name, table_name))

        columns = []
        for col in cursor.fetchall():
            col_name = col["COLUMN_NAME"]
            constraints = []
            if table_name in pk_map and col_name in pk_map[table_name]:
                constraints.append("PRIMARY KEY")
            if col["IS_NULLABLE"] == "NO":
                constraints.append("NOT NULL")
            if col["EXTRA"] == "auto_increment":
                constraints.append("AUTO_INCREMENT")
            if table_name in fk_map and col_name in fk_map[table_name]:
                constraints.append(fk_map[table_name][col_name])

            columns.append({
                "name": col_name,
                "data_type": col["COLUMN_TYPE"],
                "constraints": constraints,
                "comment": col["COLUMN_COMMENT"] or ""
            })

        schema["tables"].append({
            "name": table_name,
            "comment": tbl.get("TABLE_COMMENT") or "",
            "columns": columns
        })

    cursor.close()
    conn.close()
    return schema

def build_context(schema):
    lines = [
        f"DATABASE: {schema['database']}",
        f"Tabulu skaits: {len(schema['tables'])}",
        "", "=" * 60
    ]
    for tbl in schema["tables"]:
        lines.append(f"\nTABULA: {tbl['name']}")
        if tbl.get("comment"):
            lines.append(f"  Apraksts: {tbl['comment']}")
        lines.append(f"  Kolonnas ({len(tbl['columns'])}):")
        for col in tbl["columns"]:
            c = "  [" + ", ".join(col["constraints"]) + "]" if col["constraints"] else ""
            lines.append(f"    - {col['name']:30s}  {col['data_type']:20s}{c}")
    return "\n".join(lines)

if __name__ == "__main__":
    print("Izgūstu shēmu...")
    schema = fetch_schema()
    os.makedirs("output", exist_ok=True)
    with open("output/schema.json", "w", encoding="utf-8") as f:
        json.dump(schema, f, indent=2, ensure_ascii=False)
    context = build_context(schema)
    with open("output/context.txt", "w", encoding="utf-8") as f:
        f.write(context)
    print(context)
    print("\n Shema saglabata: output/schema.json un output/context.txt")