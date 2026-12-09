import sqlite3  # นำเข้าเครื่องมือที่ Python ใช้ติดต่อฐานข้อมูล SQLite
from contextlib import closing  # ใช้ปิดการเชื่อมต่อฐานข้อมูลเมื่อจบบล็อก with
from pathlib import Path  # ใช้จัดการตำแหน่งไฟล์และโฟลเดอร์

DB_PATH = Path(__file__).resolve().parents[1] / "data" / "events.db"  # ตำแหน่งไฟล์ฐานข้อมูลในโปรเจกต์


def init_db():  # ประกาศฟังก์ชันเตรียมโฟลเดอร์และตารางสำหรับเก็บข้อมูล
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)  # สร้างโฟลเดอร์ data รวมถึงโฟลเดอร์แม่ที่จำเป็น ถ้ามีแล้วก็ทำต่อ
    with closing(sqlite3.connect(DB_PATH)) as db:  # เปิดไฟล์ฐานข้อมูลเป็นตัวแปร db ถ้าไฟล์ยังไม่มี SQLite จะสร้างให้
        db.execute("""                              -- เริ่มคำสั่ง SQL สำหรับสร้างตาราง
            CREATE TABLE IF NOT EXISTS route_events (  -- สร้างตารางชื่อ route_events ถ้ายังไม่มี
                id INTEGER PRIMARY KEY,                -- เลขประจำเหตุการณ์ SQLite กำหนดให้เมื่อเพิ่มแถว
                recorded_at_utc TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,  -- บันทึกเวลา UTC อัตโนมัติ
                route TEXT NOT NULL,                   -- เก็บชื่อเส้นทาง เช่น PRIMARY, BACKUP หรือ NO PATH
                path TEXT NOT NULL                     -- เก็บลำดับอุปกรณ์ เช่น h1 -> s1 -> s3 -> s4 -> h2
            )                                          -- จบรายการคอลัมน์ของตาราง
        """)  # จบข้อความ SQL และเรียก execute ให้ทำคำสั่ง
        db.commit()  # ยืนยันการเปลี่ยนแปลงในฐานข้อมูล


def record_route(route, path):  # รับชื่อเส้นทางและลิสต์อุปกรณ์ เพื่อบันทึกหนึ่งเหตุการณ์
    with closing(sqlite3.connect(DB_PATH)) as db:  # เปิดฐานข้อมูลสำหรับการบันทึกครั้งนี้
        db.execute(  # เตรียมส่งคำสั่ง SQL พร้อมค่าที่ต้องการบันทึก
            "INSERT INTO route_events (route, path) VALUES (?, ?)",  # เพิ่มหนึ่งแถว โดย ? สองตำแหน่งรอรับค่า
            (route, " -> ".join(path)),  # ค่าแรกคือชื่อเส้นทาง ค่าที่สองคือนำชื่ออุปกรณ์มาเชื่อมด้วยลูกศร
        )  # ส่งคำสั่ง INSERT พร้อมค่าทั้งสองให้ SQLite
        db.commit()  # ยืนยันการเพิ่มแถว เพื่อให้เปิดฐานข้อมูลครั้งต่อไปแล้วยังพบข้อมูล


def recent_events():  # ประกาศฟังก์ชันอ่านประวัติสูงสุด 20 เหตุการณ์ล่าสุด
    with closing(sqlite3.connect(DB_PATH)) as db:  # เปิดฐานข้อมูลสำหรับอ่านข้อมูล
        db.row_factory = sqlite3.Row  # ทำให้เข้าถึงค่าในแถวผ่านชื่อคอลัมน์ได้ เช่น row["route"]
        rows = db.execute("""                       -- เริ่มคำสั่ง SQL สำหรับอ่านข้อมูล
            SELECT id, recorded_at_utc, route, path  -- เลือกสี่คอลัมน์ที่ต้องการ
            FROM route_events                       -- อ่านจากตารางประวัติเส้นทาง
            ORDER BY id DESC                        -- เรียงเลข id จากมากไปน้อย ให้รายการล่าสุดอยู่บนสุด
            LIMIT 20                                -- เอาสูงสุด 20 แถว
        """).fetchall()  # ดึงแถวทั้งหมดที่ตรงกับคำสั่ง SELECT มาเก็บใน rows
        return [dict(row) for row in rows]  # แปลงแต่ละแถวเป็น dictionary แล้วส่งกลับเป็นลิสต์


if __name__ == "__main__":  # ทำส่วนนี้เมื่อรัน python3 network/event_store.py โดยตรง
    init_db()  # เตรียมโฟลเดอร์ ไฟล์ฐานข้อมูล และตาราง
    print(f"Database ready: {DB_PATH}")  # แสดงตำแหน่งฐานข้อมูลที่พร้อมใช้งาน
