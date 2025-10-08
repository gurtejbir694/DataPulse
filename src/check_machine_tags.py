import psycopg2
from datetime import datetime

connection = psycopg2.connect(
    dbname="dataops",
    user="host",
    password="241536",
    host="localhost",
    port="5432"
)
connection.autocommit = True
cursor = connection.cursor()

def record_exists(status, machine_code, tag_name, tag_value, tag_record_time, anomaly_location):
    query = """
    SELECT 1 FROM machine.status
    WHERE status = %s AND machine_code = %s AND tag_name = %s AND tag_value IS NOT DISTINCT FROM %s AND tag_record_time = %s AND anomaly_location = %s
    """
    cursor.execute(query, (status, machine_code, tag_name, tag_value, tag_record_time, anomaly_location))
    return cursor.fetchone() is not None

query = """
SELECT machine_code, tag_name, tag_value, tag_record_time, tag_value_type
FROM machine.machine_tags
ORDER BY machine_code, tag_name, tag_record_time
"""

cursor.execute(query)
records = cursor.fetchall()

previous_values = {}

for record in records:
    machine_code, tag_name, tag_value, tag_record_time, tag_value_type = record

    # Check for NULL value anomaly
    if tag_value is None:
        status = "NULL values found"
        anomaly_location = "NULL in: tag_value"

        if not record_exists(status, machine_code, tag_name, tag_value, tag_record_time, anomaly_location):
            insert_query = """
            INSERT INTO machine.status (status, machine_code, tag_name, tag_value, tag_record_time, anomaly_location, check_timestamp)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """
            cursor.execute(insert_query, (status, machine_code, tag_name, tag_value, tag_record_time, anomaly_location, datetime.now()))
            print(f"Inserted NULL anomaly for {machine_code} - {tag_name}")

    # Check for non-integer anomaly (for all tag types)
    elif tag_value is not None:
        is_non_integer = False

        try:
            float_val = float(tag_value)
            if not float_val.is_integer():
                is_non_integer = True
        except (ValueError, TypeError):
            is_non_integer = True

        if is_non_integer:
            status = "Values are not int Type"
            anomaly_location = f"tag_value not integer for {tag_value_type}"

            if not record_exists(status, machine_code, tag_name, tag_value, tag_record_time, anomaly_location):
                insert_query = """
                INSERT INTO machine.status (status, machine_code, tag_name, tag_value, tag_record_time, anomaly_location, check_timestamp)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                """
                cursor.execute(insert_query, (status, machine_code, tag_name, tag_value, tag_record_time, anomaly_location, datetime.now()))
                print(f"Inserted non-integer anomaly for {machine_code} - {tag_name}")

    # Check for decreasing values anomaly (only for true integers)
    try:
        current_value = float(tag_value)
        if current_value.is_integer():
            current_value = int(current_value)
            key = (machine_code, tag_name)
            if key in previous_values and current_value < previous_values[key]:
                status = "Values are less than older values"
                anomaly_location = f"Current: {current_value}, Previous: {previous_values[key]} for {tag_value_type}"

                if not record_exists(status, machine_code, tag_name, tag_value, tag_record_time, anomaly_location):
                    insert_query = """
                    INSERT INTO machine.status (status, machine_code, tag_name, tag_value, tag_record_time, anomaly_location, check_timestamp)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    """
                    cursor.execute(insert_query, (status, machine_code, tag_name, tag_value, tag_record_time, anomaly_location, datetime.now()))
                    print(f"Inserted decreasing value anomaly for {machine_code} - {tag_name}")

            previous_values[key] = current_value

    except (ValueError, TypeError):
        pass  # Ignore if conversion fails

print("Anomaly check complete.")
