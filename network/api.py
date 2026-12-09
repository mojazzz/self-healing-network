import json  # ใช้แปลงข้อมูล Python เป็นข้อความ JSON
from http.server import BaseHTTPRequestHandler, HTTPServer  # นำเข้าตัวจัดการคำขอและตัว HTTP Server

from event_store import init_db, recent_events  # นำฟังก์ชันเตรียมฐานข้อมูลและอ่านประวัติมาใช้


class EventHandler(BaseHTTPRequestHandler):  # สร้างคลาสกำหนดว่า API จะตอบคำขออย่างไร
    def do_GET(self):  # เมื่อมีคำขอแบบ GET เข้ามา Python จะเรียกเมธอดนี้
        if self.path != "/events":  # ตรวจว่าเส้นทางที่ผู้ใช้ขอต่างจาก /events หรือไม่
            self.send_error(404)  # ส่งรหัส 404 เพื่อแจ้งว่าไม่พบหน้าที่ขอ
            return  # จบคำขอนี้ทันที

        body = json.dumps(recent_events(), indent=2).encode("utf-8")  # อ่านประวัติ แปลงเป็น JSON แล้วเข้ารหัสเป็นไบต์
        self.send_response(200)  # กำหนดรหัสตอบกลับเป็น 200 หมายถึงคำขอสำเร็จ
        self.send_header("Content-Type", "application/json; charset=utf-8")  # บอกผู้รับว่าเนื้อหาเป็น JSON ที่ใช้ UTF-8
        self.send_header("Content-Length", str(len(body)))  # แจ้งขนาดเนื้อหาที่จะส่ง หน่วยเป็นไบต์
        self.end_headers()  # จบส่วนหัว HTTP เพื่อเริ่มส่งเนื้อหา
        self.wfile.write(body)  # ส่งข้อมูลประวัติกลับไปยังเบราว์เซอร์หรือ curl ที่เรียก API


if __name__ == "__main__":  # ทำส่วนนี้เมื่อรัน python3 network/api.py โดยตรง
    init_db()  # เตรียมตารางให้พร้อมก่อนรับคำขอ
    with HTTPServer(("127.0.0.1", 8000), EventHandler) as server:  # เปิดเซิร์ฟเวอร์ภายใน Ubuntu VM ที่พอร์ต 8000
        print("API ready at http://127.0.0.1:8000/events", flush=True)  # แสดง URL บนหน้าจอทันที
        server.serve_forever()  # รอรับคำขอต่อเนื่องจนกด Ctrl+C
