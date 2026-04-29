from database import db
from member_manager import member_manager
from datetime import datetime, timedelta
import smtplib
from email.mime.text import MIMEText
from email.header import Header

class BirthdayReminder:
    def __init__(self):
        pass
    
    def check_upcoming_birthdays(self, days_ahead=7):
        return member_manager.get_members_with_upcoming_birthdays(days_ahead)
    
    def create_reminder(self, member_id, reminder_date=None, reminder_type="birthday"):
        member = member_manager.get_member_by_id(member_id)
        if not member:
            return {"success": False, "error": "会员不存在"}
        
        if not member["birthday"]:
            return {"success": False, "error": "会员未设置生日"}
        
        if not reminder_date:
            today = datetime.now()
            current_year = today.year
            birthday = datetime.strptime(member["birthday"], "%Y-%m-%d")
            birthday_this_year = birthday.replace(year=current_year)
            
            if birthday_this_year < today:
                birthday_this_year = birthday.replace(year=current_year + 1)
            
            reminder_date = birthday_this_year.strftime("%Y-%m-%d")
        
        check_query = '''
        SELECT * FROM birthday_reminders 
        WHERE member_id = ? AND reminder_date = ? AND status = 'pending'
        '''
        existing = db.execute_query(check_query, (member_id, reminder_date))
        if existing:
            return {"success": False, "error": "该日期的提醒已存在"}
        
        query = '''
        INSERT INTO birthday_reminders (member_id, reminder_date, reminder_type, status)
        VALUES (?, ?, ?, 'pending')
        '''
        
        try:
            reminder_id = db.execute_query(query, (member_id, reminder_date, reminder_type), commit=True)
            return {
                "success": True,
                "reminder_id": reminder_id,
                "member_name": member["name"],
                "reminder_date": reminder_date,
                "message": "提醒创建成功"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def get_pending_reminders(self):
        today = datetime.now().strftime("%Y-%m-%d")
        query = '''
        SELECT br.*, m.name as member_name, m.phone as member_phone, m.birthday
        FROM birthday_reminders br
        JOIN members m ON br.member_id = m.id
        WHERE br.status = 'pending' AND br.reminder_date <= ?
        ORDER BY br.reminder_date
        '''
        results = db.execute_query(query, (today,))
        
        return [self._format_reminder(row) for row in results]
    
    def get_all_reminders(self, status=None):
        query = '''
        SELECT br.*, m.name as member_name, m.phone as member_phone, m.birthday
        FROM birthday_reminders br
        JOIN members m ON br.member_id = m.id
        '''
        params = []
        
        if status:
            query += " WHERE br.status = ?"
            params.append(status)
        
        query += " ORDER BY br.reminder_date DESC"
        results = db.execute_query(query, params if params else None)
        
        return [self._format_reminder(row) for row in results]
    
    def mark_reminder_sent(self, reminder_id, message_content=None):
        query = '''
        UPDATE birthday_reminders 
        SET status = 'sent', message_sent = ? 
        WHERE id = ?
        '''
        try:
            db.execute_query(query, (message_content, reminder_id), commit=True)
            return {"success": True, "message": "提醒标记为已发送"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def generate_birthday_message(self, member):
        age = None
        if member["birthday"]:
            birth_year = int(member["birthday"].split("-")[0])
            current_year = datetime.now().year
            age = current_year - birth_year
        
        messages = [
            f"亲爱的{member['name']}会员：\n\n在这个特别的日子里，干洗店全体员工祝您生日快乐！\n\n",
            f"愿您的生日充满欢乐与温馨，愿您的每一天都阳光灿烂！\n\n",
            f"为了感谢您一直以来的支持，我们为您准备了生日特别优惠：\n",
            f"  - 生日当天所有服务享受8折优惠\n",
            f"  - 赠送精美小礼品一份\n",
            f"  - 额外赠送100积分\n\n",
            f"期待您的光临，再次祝您生日快乐！\n\n",
            f"干洗店会员服务中心\n",
            f"{datetime.now().strftime('%Y年%m月%d日')}"
        ]
        
        return "".join(messages)
    
    def send_reminders(self, days_ahead=0):
        upcoming = self.check_upcoming_birthdays(days_ahead)
        sent_count = 0
        failed_count = 0
        results = []
        
        for member in upcoming:
            reminder_result = self.create_reminder(member["id"])
            
            if reminder_result["success"] or "已存在" in str(reminder_result.get("error", "")):
                message = self.generate_birthday_message(member)
                
                print(f"\n{'='*50}")
                print(f"生日提醒 - {member['name']}")
                print(f"{'='*50}")
                print(message)
                print(f"{'='*50}\n")
                
                sent_count += 1
                results.append({
                    "member_name": member["name"],
                    "member_phone": member["phone"],
                    "birthday": member["birthday"],
                    "days_until": member.get("days_until_birthday", 0),
                    "message": message,
                    "status": "sent"
                })
            else:
                failed_count += 1
                results.append({
                    "member_name": member["name"],
                    "error": reminder_result["error"],
                    "status": "failed"
                })
        
        return {
            "success": True,
            "total_count": len(upcoming),
            "sent_count": sent_count,
            "failed_count": failed_count,
            "results": results
        }
    
    def _format_reminder(self, row):
        return {
            "id": row[0],
            "member_id": row[1],
            "member_name": row[5] if len(row) > 5 else None,
            "member_phone": row[6] if len(row) > 6 else None,
            "birthday": row[7] if len(row) > 7 else None,
            "reminder_date": row[2],
            "reminder_type": row[3],
            "status": row[4],
            "message_sent": row[8] if len(row) > 8 else None
        }

birthday_reminder = BirthdayReminder()
