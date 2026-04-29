from database import db
from datetime import datetime
from dateutil.relativedelta import relativedelta
import random
import string
import re

class MemberManager:
    def __init__(self):
        self.phone_pattern = re.compile(r'^1[3-9]\d{9}$')
        self.email_pattern = re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')
        self.id_card_pattern = re.compile(r'(^\d{18}$)|(^\d{17}(\d|X|x)$)')
    
    def validate_phone(self, phone):
        if not phone or not self.phone_pattern.match(phone):
            return False, "手机号格式不正确，请输入11位有效手机号（如：13800138000）"
        return True, None
    
    def validate_birthday(self, birthday):
        if not birthday:
            return True, None
        try:
            date = datetime.strptime(birthday, "%Y-%m-%d")
            if date > datetime.now():
                return False, "生日日期不能是未来日期"
            return True, None
        except ValueError:
            return False, "生日格式不正确，请使用 YYYY-MM-DD 格式（如：1990-05-15）"
    
    def validate_email(self, email):
        if not email:
            return True, None
        if not self.email_pattern.match(email):
            return False, "邮箱格式不正确，请输入有效的邮箱地址"
        return True, None
    
    def validate_id_card(self, id_card):
        if not id_card:
            return True, None
        if not self.id_card_pattern.match(id_card):
            return False, "身份证号格式不正确，请输入15或18位身份证号"
        return True, None
    
    def validate_gender(self, gender):
        if not gender:
            return True, None
        valid_genders = ["男", "女", "未知"]
        if gender not in valid_genders:
            return False, f"性别格式不正确，可选值: {', '.join(valid_genders)}"
        return True, None
    
    def check_phone_unique(self, phone, exclude_member_id=None):
        query = "SELECT id FROM members WHERE phone = ?"
        params = [phone]
        
        if exclude_member_id:
            query += " AND id != ?"
            params.append(exclude_member_id)
        
        result = db.execute_query(query, params)
        if result:
            return False, "该手机号已被其他会员使用"
        return True, None
    
    def generate_member_code(self):
        timestamp = datetime.now().strftime("%Y%m%d")
        random_suffix = ''.join(random.choices(string.digits, k=4))
        return f"DC{timestamp}{random_suffix}"
    
    def add_member(self, name, phone, birthday=None, gender=None, 
                   address=None, email=None, id_card=None, notes=None):
        valid, error = self.validate_phone(phone)
        if not valid:
            return {"success": False, "error": error}
        
        valid, error = self.check_phone_unique(phone)
        if not valid:
            return {"success": False, "error": error}
        
        valid, error = self.validate_birthday(birthday)
        if not valid:
            return {"success": False, "error": error}
        
        valid, error = self.validate_email(email)
        if not valid:
            return {"success": False, "error": error}
        
        valid, error = self.validate_id_card(id_card)
        if not valid:
            return {"success": False, "error": error}
        
        valid, error = self.validate_gender(gender)
        if not valid:
            return {"success": False, "error": error}
        
        member_code = self.generate_member_code()
        join_date = datetime.now().strftime("%Y-%m-%d")
        
        query = '''
        INSERT INTO members (
            member_code, name, phone, birthday, balance, points, 
            join_date, status, member_level, address, email, 
            id_card, gender, notes, total_consume
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        '''
        params = (
            member_code, name, phone, birthday, 0.0, 0,
            join_date, "active", "普通会员", address, email,
            id_card, gender, notes, 0.0
        )
        
        try:
            member_id = db.execute_query(query, params, commit=True)
            return {
                "success": True, 
                "member_id": member_id, 
                "member_code": member_code,
                "message": f"会员 {name} 创建成功"
            }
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
    
    def search_members(self, keyword=None, status=None, member_level=None,
                        min_balance=None, max_balance=None, min_points=None, 
                        max_points=None, join_date_from=None, join_date_to=None,
                        page=1, page_size=20):
        conditions = ["1=1"]
        params = []
        
        if keyword:
            conditions.append("(name LIKE ? OR phone LIKE ? OR member_code LIKE ?)")
            params.extend([f"%{keyword}%", f"%{keyword}%", f"%{keyword}%"])
        
        if status:
            conditions.append("status = ?")
            params.append(status)
        
        if member_level:
            conditions.append("member_level = ?")
            params.append(member_level)
        
        if min_balance is not None:
            conditions.append("balance >= ?")
            params.append(min_balance)
        
        if max_balance is not None:
            conditions.append("balance <= ?")
            params.append(max_balance)
        
        if min_points is not None:
            conditions.append("points >= ?")
            params.append(min_points)
        
        if max_points is not None:
            conditions.append("points <= ?")
            params.append(max_points)
        
        if join_date_from:
            conditions.append("join_date >= ?")
            params.append(join_date_from)
        
        if join_date_to:
            conditions.append("join_date <= ?")
            params.append(join_date_to)
        
        where_clause = " AND ".join(conditions)
        
        count_query = f"SELECT COUNT(*) FROM members WHERE {where_clause}"
        count_result = db.execute_query(count_query, params if params else None)
        total_count = count_result[0][0] if count_result else 0
        
        offset = (page - 1) * page_size
        query = f'''
        SELECT * FROM members 
        WHERE {where_clause}
        ORDER BY created_at DESC
        LIMIT ? OFFSET ?
        '''
        params.extend([page_size, offset])
        results = db.execute_query(query, params)
        
        total_pages = (total_count + page_size - 1) // page_size
        
        return {
            "members": [self._format_member(row) for row in results],
            "pagination": {
                "current_page": page,
                "page_size": page_size,
                "total_count": total_count,
                "total_pages": total_pages,
                "has_next": page < total_pages,
                "has_prev": page > 1
            }
        }
    
    def get_all_members_simple(self):
        query = "SELECT id, member_code, name, phone FROM members WHERE status = 'active' ORDER BY name"
        results = db.execute_query(query)
        return [{"id": r[0], "member_code": r[1], "name": r[2], "phone": r[3]} for r in results]
    
    def update_member(self, member_id, name=None, phone=None, birthday=None, 
                      gender=None, address=None, email=None, id_card=None, 
                      notes=None, status=None, member_level=None):
        member = self.get_member_by_id(member_id)
        if not member:
            return {"success": False, "error": "会员不存在"}
        
        update_fields = []
        params = []
        
        if name is not None and name != member.get("name"):
            update_fields.append("name = ?")
            params.append(name)
        
        if phone is not None and phone != member.get("phone"):
            valid, error = self.validate_phone(phone)
            if not valid:
                return {"success": False, "error": error}
            valid, error = self.check_phone_unique(phone, member_id)
            if not valid:
                return {"success": False, "error": error}
            update_fields.append("phone = ?")
            params.append(phone)
        
        if birthday is not None and birthday != member.get("birthday"):
            valid, error = self.validate_birthday(birthday)
            if not valid:
                return {"success": False, "error": error}
            update_fields.append("birthday = ?")
            params.append(birthday)
        
        if gender is not None and gender != member.get("gender"):
            valid, error = self.validate_gender(gender)
            if not valid:
                return {"success": False, "error": error}
            update_fields.append("gender = ?")
            params.append(gender)
        
        if address is not None:
            update_fields.append("address = ?")
            params.append(address)
        
        if email is not None and email != member.get("email"):
            valid, error = self.validate_email(email)
            if not valid:
                return {"success": False, "error": error}
            update_fields.append("email = ?")
            params.append(email)
        
        if id_card is not None and id_card != member.get("id_card"):
            valid, error = self.validate_id_card(id_card)
            if not valid:
                return {"success": False, "error": error}
            update_fields.append("id_card = ?")
            params.append(id_card)
        
        if notes is not None:
            update_fields.append("notes = ?")
            params.append(notes)
        
        if status is not None and status != member.get("status"):
            update_fields.append("status = ?")
            params.append(status)
        
        if member_level is not None and member_level != member.get("member_level"):
            update_fields.append("member_level = ?")
            params.append(member_level)
        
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
    
    def update_total_consume(self, member_id, amount):
        query = '''
        UPDATE members 
        SET total_consume = total_consume + ?,
            last_transaction_date = CURRENT_TIMESTAMP
        WHERE id = ?
        '''
        try:
            db.execute_query(query, (amount, member_id), commit=True)
            
            level_result = self.auto_upgrade_member_level(member_id)
            
            return {"success": True, "level_upgraded": level_result.get("upgraded", False)}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def get_member_level_config(self, level_code=None):
        if level_code:
            query = "SELECT * FROM member_level_config WHERE level_code = ?"
            result = db.execute_query(query, (level_code,))
            if result:
                return self._format_level_config(result[0])
            return None
        
        query = "SELECT * FROM member_level_config ORDER BY min_consume"
        results = db.execute_query(query)
        return [self._format_level_config(row) for row in results]
    
    def auto_upgrade_member_level(self, member_id):
        member = self.get_member_by_id(member_id)
        if not member:
            return {"success": False, "error": "会员不存在"}
        
        query = '''
        SELECT level_name, level_code FROM member_level_config 
        WHERE min_consume <= ?
        ORDER BY min_consume DESC
        LIMIT 1
        '''
        result = db.execute_query(query, (member["total_consume"],))
        
        if result:
            new_level_name = result[0][0]
            new_level_code = result[0][1]
            
            if new_level_name != member.get("member_level", "普通会员"):
                update_query = "UPDATE members SET member_level = ? WHERE id = ?"
                db.execute_query(update_query, (new_level_name, member_id), commit=True)
                return {
                    "success": True, 
                    "upgraded": True,
                    "old_level": member.get("member_level", "普通会员"),
                    "new_level": new_level_name,
                    "new_level_code": new_level_code
                }
        
        return {"success": True, "upgraded": False}
    
    def get_member_level_benefits(self, member_id):
        member = self.get_member_by_id(member_id)
        if not member:
            return {"success": False, "error": "会员不存在"}
        
        level_name = member.get("member_level", "普通会员")
        query = "SELECT * FROM member_level_config WHERE level_name = ?"
        result = db.execute_query(query, (level_name,))
        
        if result:
            config = self._format_level_config(result[0])
            return {
                "success": True,
                "member_name": member["name"],
                "current_level": level_name,
                "discount_rate": config["discount_rate"],
                "discount_description": f"{config['discount_rate'] * 10}折" if config["discount_rate"] < 1 else "无折扣",
                "points_multiplier": config["points_multiplier"],
                "points_description": f"{config['points_multiplier']}倍积分",
                "next_level": self._get_next_level(config["min_consume"]),
                "current_total_consume": member["total_consume"]
            }
        
        return {"success": False, "error": "未找到会员等级配置"}
    
    def _get_next_level(self, current_min_consume):
        query = '''
        SELECT * FROM member_level_config 
        WHERE min_consume > ?
        ORDER BY min_consume
        LIMIT 1
        '''
        result = db.execute_query(query, (current_min_consume,))
        if result:
            config = self._format_level_config(result[0])
            return {
                "level_name": config["level_name"],
                "required_consume": config["min_consume"]
            }
        return None
    
    def deactivate_member(self, member_id):
        return self.update_member(member_id, status="inactive")
    
    def activate_member(self, member_id):
        return self.update_member(member_id, status="active")
    
    def batch_update_status(self, member_ids, status):
        if not member_ids:
            return {"success": False, "error": "没有选择会员"}
        
        placeholders = ', '.join(['?'] * len(member_ids))
        query = f"UPDATE members SET status = ? WHERE id IN ({placeholders})"
        params = [status] + member_ids
        
        try:
            db.execute_query(query, params, commit=True)
            return {"success": True, "updated_count": len(member_ids)}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def get_members_with_upcoming_birthdays(self, days_ahead=7):
        today = datetime.now()
        current_year = today.year
        
        query = "SELECT * FROM members WHERE birthday IS NOT NULL AND status = 'active'"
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
                    member["age"] = current_year - birthday.year
                    upcoming_birthdays.append(member)
            except:
                continue
        
        return sorted(upcoming_birthdays, key=lambda x: x["days_until_birthday"])
    
    def get_member_statistics(self):
        query = "SELECT COUNT(*) FROM members"
        total_result = db.execute_query(query)
        total_members = total_result[0][0] if total_result else 0
        
        query = "SELECT COUNT(*) FROM members WHERE status = 'active'"
        active_result = db.execute_query(query)
        active_members = active_result[0][0] if active_result else 0
        
        query = "SELECT COUNT(*) FROM members WHERE status = 'inactive'"
        inactive_result = db.execute_query(query)
        inactive_members = inactive_result[0][0] if inactive_result else 0
        
        query = "SELECT member_level, COUNT(*) FROM members GROUP BY member_level"
        level_results = db.execute_query(query)
        level_stats = {}
        for row in level_results:
            level_stats[row[0]] = row[1]
        
        query = "SELECT COALESCE(SUM(balance), 0) FROM members"
        balance_result = db.execute_query(query)
        total_balance = balance_result[0][0] if balance_result else 0.0
        
        query = "SELECT COALESCE(SUM(points), 0) FROM members"
        points_result = db.execute_query(query)
        total_points = points_result[0][0] if points_result else 0
        
        return {
            "total_members": total_members,
            "active_members": active_members,
            "inactive_members": inactive_members,
            "level_statistics": level_stats,
            "total_balance": total_balance,
            "total_points": total_points
        }
    
    def get_member_detail(self, member_id):
        member = self.get_member_by_id(member_id)
        if not member:
            return {"success": False, "error": "会员不存在"}
        
        from transaction_manager import transaction_manager
        from coupon_manager import coupon_manager
        from garment_manager import garment_manager
        
        recent_transactions = transaction_manager.get_transactions_by_member(member_id, limit=10)
        
        member_coupons = coupon_manager.get_member_coupons(member_id)
        active_coupons = [c for c in member_coupons if c['status'] == 'active']
        
        recent_garments = garment_manager.get_member_garments(member_id)
        pending_garments = [g for g in recent_garments if g['status'] != 'delivered']
        
        level_benefits = self.get_member_level_benefits(member_id)
        
        return {
            "success": True,
            "member_info": member,
            "level_benefits": level_benefits,
            "recent_transactions": recent_transactions,
            "active_coupons": active_coupons,
            "pending_garments": pending_garments,
            "recent_garments": recent_garments[:10]
        }
    
    def _format_member(self, row):
        if len(row) >= 18:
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
                "created_at": row[9],
                "member_level": row[10] or "普通会员",
                "address": row[11],
                "email": row[12],
                "id_card": row[13],
                "gender": row[14],
                "notes": row[15],
                "total_consume": row[16] or 0.0,
                "last_transaction_date": row[17]
            }
        else:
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
                "created_at": row[9],
                "member_level": "普通会员",
                "address": None,
                "email": None,
                "id_card": None,
                "gender": None,
                "notes": None,
                "total_consume": 0.0,
                "last_transaction_date": None
            }
    
    def _format_level_config(self, row):
        return {
            "id": row[0],
            "level_name": row[1],
            "level_code": row[2],
            "min_consume": row[3] or 0.0,
            "discount_rate": row[4] or 1.0,
            "points_multiplier": row[5] or 1.0,
            "description": row[6],
            "created_at": row[7]
        }

member_manager = MemberManager()
