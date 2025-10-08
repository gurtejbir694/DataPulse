import psycopg2
import random
import time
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

machines = [f"M{i}" for i in range(1, 11)]
tags = ["Tag1", "Tag2", "Tag3"]
types = ["Production", "Downtime", "Rejection"]

while True:
    machine_code = random.choice(machines)
    tag_name = random.choice(tags)
    tag_value_type = random.choice(types)
    tag_record_time = datetime.now()

    # 30% chance to insert NULL tag_value
    if random.random() < 0.3:
        tag_value = None
    else:
        if tag_value_type == "Production":
            tag_value = random.randint(0, 20000)
        elif tag_value_type == "Downtime":
            tag_value = random.choice(["TRUE", "FALSE"])
        elif tag_value_type == "Rejection":
            tag_value = round(random.uniform(0, 500), 2)

    query = """
    INSERT INTO machine.machine_tags (machine_code, tag_name, tag_value, tag_record_time, tag_value_type)
    VALUES (%s, %s, %s, %s, %s)
    """

    cursor.execute(query, (machine_code, tag_name, tag_value, tag_record_time, tag_value_type))

    print(f"Inserted: {machine_code}, {tag_name}, {tag_value}, {tag_record_time}, {tag_value_type}")

    time.sleep(10)
