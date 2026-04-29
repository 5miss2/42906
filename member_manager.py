from database import db
from datetime import datetime
import random
import string

class MemberManager:
    def __init__(self):
        pass
    
    def generate_member_code(self):
        timestamp = datetime.now().strftime("%Y%m%d")
        random_suffix = ''.join(random.choices(string.digits, k=4))
        return f"DC{timestamp}{random_suffix}"
    
    def add_member(self, name, phone, birthday=None):
        member_code = self.generate_member_code()
        join_date = datetime.now().strftime("%Y-%m-%d")
        status = "active"
        
        query = '''
        INSERT INTO members (member_code, name, phone, birthday, balance, points, join_date, status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        '''
        params = (member_code, name, phone, birthday, 0.0, 0, join_date, status)
        
        try:
            member_id = db.execute_query(query, params, commit=True)
            return {"success": True, "member_id": member_id, "member_code": member_code}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def get_member_by_id(self, member_id):
        query = "SELECT * FROM members WHERE id = ?"
        result = db.execute_query(query, (member_id,))
        if result:
            return self._format_member(result[0])
        return None
    
    def get_member_by_code(self, member_code):
        query = "SELECT * FROM members WHERE member_code = ?"
        result = db.execute_query(query, (member_code,))
        if result:
            return self._format_member(result[0])
        return None
    
    def get_member_by_phone(self, phone):
        query = "SELECT * FROM members WHERE phone = ?"
        result = db.execute_query(query, (phone,))
        if result:
            return self._format_member(result[0])
        return None
    
    def search_members(self, keyword=None):
        if keyword:
            query = '''
            SELECT * FROM members 
            WHERE name LIKE ? OR phone LIKE ? OR member_code LIKE ?
            '''
            params = (f"%{keyword}%", f"%{keyword}%", f"%{keyword}%")
            results = db.execute_query(query, params)
        else:
            query = "SELECT * FROM members ORDER BY created_at DESC"
            results = db.execute_query(query)
        
        return [self._format_member(row) for row in results]
    
    def update_member(self, member_id, name=None, phone=None, birthday=None, status=None):
        update_fields = []
        params = []
        
        if name is not None:
            update_fields.append("name = ?")
            params.append(name)
        if phone is not None:
            update_fields.append("phone = ?")
            params.append(phone)
        if birthday is not None:
            update_fields.append("birthday = ?")
            params.append(birthday)
        if status is not None:
            update_fields.append("status = ?")
            params.append(status)
        
        if not update_fields:
            return {"success": False, "error": "没有需要更新的字段"}
        
        params.append(member_id)
        query = f"UPDATE members SET {', '.join(update_fields)} WHERE id = ?"
        
        try:
            db.execute_query(query, params, commit=True)
            return {"success": True, "message": "会员信息更新成功"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def update_balance_and_points(self, member_id, balance_change=0.0, points_change=0):
        member = self.get_member_by_id(member_id)
        if not member:
            return {"success": False, "error": "会员不存在"}
        
        new_balance = max(0.0, member["balance"] + balance_change)
        new_points = max(0, member["points"] + points_change)
        
        query = "UPDATE members SET balance = ?, points = ? WHERE id = ?"
        try:
            db.execute_query(query, (new_balance, new_points, member_id), commit=True)
            return {"success": True, "new_balance": new_balance, "new_points": new_points}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def deactivate_member(self, member_id):
        return self.update_member(member_id, status="inactive")
    
    def activate_member(self, member_id):
        return self.update_member(member_id, status="active")
    
    def get_members_with_upcoming_birthdays(self, days_ahead=7):
        today = datetime.now()
        current_year = today.year
        
        query = "SELECT * FROM members WHERE birthday IS NOT NULL"
        all_members = db.execute_query(query)
        
        upcoming_birthdays = []
        for row in all_members:
            member = self._format_member(row)
            try:
                birthday = datetime.strptime(member["birthday"], "%Y-%m-%d")
                birthday_this_year = birthday.replace(year=current_year)
                if birthday_this_year < today:
                    birthday_this_year = birthday.replace(year=current_year + 1)
                
                days_until = (birthday_this_year - today).days
                if 0 <= days_until <= days_ahead:
                    member["days_until_birthday"] = days_until
                    upcoming_birthdays.append(member)
            except:
                continue
        
        return upcoming_birthdays
    
    def _format_member(self, row):
        return {
            "id": row[0],
            "member_code": row[1],
            "name": row[2],
            "phone": row[3],
            "birthday": row[4],
            "balance": row[5] or 0.0,
            "points": row[6] or 0,
            "join_date": row[7],
            "status": row[8],
            "created_at": row[9]
        }

member_manager = MemberManager()
