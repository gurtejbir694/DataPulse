import psycopg2
import smtplib
from email.mime.text import MIMEText
from datetime import datetime, timedelta
import time
#import logging
import os
from dotenv import load_dotenv

load_dotenv()

#logging.basicConfig(filename='monitor_machines.log', level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def get_db_connection():
    return psycopg2.connect(
        host="localhost",
        port=5432,
        database="dataops",
        user="host",
        password="241536"
    )

def send_email_alert(machine_code, retries=3, delay=5):
    smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
    smtp_port = int(os.getenv("SMTP_PORT", 587))
    smtp_user = os.getenv("SMTP_USER")
    smtp_password = os.getenv("SMTP_PASSWORD")
    recipient = os.getenv("ALERT_RECIPIENT", "admin@example.com")
    
    msg = MIMEText(f"Machine {machine_code} is non-responsive as of {datetime.now()}")
    msg['Subject'] = f"Alert: Machine {machine_code} Non-Responsive"
    msg['From'] = smtp_user
    msg['To'] = recipient

    for attempt in range(retries):
        try:
            with smtplib.SMTP(smtp_server, smtp_port, timeout=10) as server:
                server.starttls()
                server.login(smtp_user, smtp_password)
                server.sendmail(smtp_user, recipient, msg.as_string())
            print(f"Sent alert for {machine_code} to {recipient}")
            return True
        except Exception as e:
            print(f"Attempt {attempt+1}/{retries} failed to send alert for {machine_code}: {str(e)}")
            if attempt < retries - 1:
                time.sleep(delay)
    return False

def monitor_machines():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT DISTINCT machine_code FROM machine.machine_tags")
        machines = [str(row[0]) for row in cursor.fetchall()]
        
        for machine in machines:
            query = """
            SELECT MAX(tag_record_time)
            FROM machine.machine_tags
            WHERE machine_code = %s
            """
            cursor.execute(query, (machine,))
            last_update = cursor.fetchone()[0]
            
            current_time = datetime.now()
            if last_update is None or (current_time - last_update) > timedelta(minutes=5):
                status = "Non-Responsive"
                if not send_email_alert(machine):
                    print(f"Failed to send alert for {machine} after retries")
                
                cursor.execute("""
                    INSERT INTO machine.machine_status_log
                    (machine_code, status, check_date, check_time, last_check_date, last_check_time)
                    VALUES (%s, %s, %s, %s, %s, %s)
                """, (
                    str(machine),
                    status,
                    current_time.date(),
                    current_time.time(),
                    last_update.date() if last_update else current_time.date(),
                    last_update.time() if last_update else current_time.time()
                ))
        
        conn.commit()
        cursor.close()
        conn.close()
        print("Monitoring cycle completed")
    except Exception as e:
        print(f"Monitoring error: {str(e)}")

if __name__ == "__main__":
    print("Starting machine monitoring...")
    while True:
        monitor_machines()
        print("Waiting for 5 minutes for next check")
        time.sleep(300)
    
