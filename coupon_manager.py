from database import db
from member_manager import member_manager
from datetime import datetime
import random
import string

class CouponManager:
    def __init__(self):
        pass
    
    def generate_coupon_code(self):
        prefix = "DC"
        timestamp = datetime.now().strftime("%m%d")
        random_suffix = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
        return f"{prefix}{timestamp}{random_suffix}"
    
    def create_coupon(self, coupon_type, discount_amount, valid_from, valid_to, 
                      minimum_spend=0.0, quantity=1, description=None):
        coupon_code = self.generate_coupon_code()
        
        query = '''
        INSERT INTO coupons (coupon_code, coupon_type, discount_amount, minimum_spend, 
                             valid_from, valid_to, quantity, description)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        '''
        params = (coupon_code, coupon_type, discount_amount, minimum_spend, 
                  valid_from, valid_to, quantity, description)
        
        try:
            coupon_id = db.execute_query(query, params, commit=True)
            return {
                "success": True,
                "coupon_id": coupon_id,
                "coupon_code": coupon_code,
                "message": "优惠券创建成功"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def get_coupon_by_id(self, coupon_id):
        query = "SELECT * FROM coupons WHERE id = ?"
        result = db.execute_query(query, (coupon_id,))
        if result:
            return self._format_coupon(result[0])
        return None
    
    def get_coupon_by_code(self, coupon_code):
        query = "SELECT * FROM coupons WHERE coupon_code = ?"
        result = db.execute_query(query, (coupon_code,))
        if result:
            return self._format_coupon(result[0])
        return None
    
    def get_all_coupons(self, status=None):
        query = "SELECT * FROM coupons ORDER BY created_at DESC"
        results = db.execute_query(query)
        
        coupons = []
        today = datetime.now().strftime("%Y-%m-%d")
        
        for row in results:
            coupon = self._format_coupon(row)
            
            if today < coupon["valid_from"]:
                coupon["status"] = "not_active"
            elif today > coupon["valid_to"]:
                coupon["status"] = "expired"
            else:
                coupon["status"] = "active"
            
            if coupon["issued_count"] >= coupon["quantity"]:
                coupon["status"] = "sold_out"
            
            if status and coupon["status"] != status:
                continue
            
            coupons.append(coupon)
        
        return coupons
    
    def issue_coupon_to_member(self, member_id, coupon_id):
        member = member_manager.get_member_by_id(member_id)
        if not member:
            return {"success": False, "error": "会员不存在"}
        
        coupon = self.get_coupon_by_id(coupon_id)
        if not coupon:
            return {"success": False, "error": "优惠券不存在"}
        
        today = datetime.now().strftime("%Y-%m-%d")
        if today < coupon["valid_from"] or today > coupon["valid_to"]:
            return {"success": False, "error": "优惠券不在有效期内"}
        
        if coupon["issued_count"] >= coupon["quantity"]:
            return {"success": False, "error": "优惠券已发放完毕"}
        
        check_query = '''
        SELECT * FROM member_coupons 
        WHERE member_id = ? AND coupon_id = ? AND status = 'active'
        '''
        existing = db.execute_query(check_query, (member_id, coupon_id))
        if existing:
            return {"success": False, "error": "该会员已拥有此优惠券"}
        
        member_coupon_query = '''
        INSERT INTO member_coupons (member_id, coupon_id, status)
        VALUES (?, ?, 'active')
        '''
        
        update_coupon_query = '''
        UPDATE coupons SET issued_count = issued_count + 1 WHERE id = ?
        '''
        
        try:
            db.execute_query(member_coupon_query, (member_id, coupon_id), commit=True)
            db.execute_query(update_coupon_query, (coupon_id,), commit=True)
            
            return {
                "success": True,
                "member_name": member["name"],
                "coupon_code": coupon["coupon_code"],
                "message": "优惠券发放成功"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def use_coupon(self, member_id, coupon_id):
        member_coupon = self.get_member_coupon(member_id, coupon_id)
        if not member_coupon or member_coupon["status"] != "active":
            return {"success": False, "error": "优惠券无效或已使用"}
        
        coupon = self.get_coupon_by_id(coupon_id)
        if not coupon:
            return {"success": False, "error": "优惠券不存在"}
        
        today = datetime.now().strftime("%Y-%m-%d")
        if today < coupon["valid_from"] or today > coupon["valid_to"]:
            return {"success": False, "error": "优惠券已过期"}
        
        update_member_coupon_query = '''
        UPDATE member_coupons 
        SET status = 'used', used_date = CURRENT_TIMESTAMP 
        WHERE member_id = ? AND coupon_id = ?
        '''
        
        update_coupon_query = '''
        UPDATE coupons SET used_count = used_count + 1 WHERE id = ?
        '''
        
        try:
            db.execute_query(update_member_coupon_query, (member_id, coupon_id), commit=True)
            db.execute_query(update_coupon_query, (coupon_id,), commit=True)
            
            return {"success": True, "message": "优惠券使用成功"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def get_member_coupons(self, member_id, status=None):
        query = '''
        SELECT mc.*, c.coupon_code, c.coupon_type, c.discount_amount, 
               c.minimum_spend, c.valid_from, c.valid_to, c.description as coupon_description
        FROM member_coupons mc
        JOIN coupons c ON mc.coupon_id = c.id
        WHERE mc.member_id = ?
        '''
        params = [member_id]
        
        if status:
            query += " AND mc.status = ?"
            params.append(status)
        
        query += " ORDER BY mc.issued_date DESC"
        results = db.execute_query(query, params)
        
        today = datetime.now().strftime("%Y-%m-%d")
        coupons = []
        
        for row in results:
            coupon = {
                "id": row[0],
                "member_id": row[1],
                "coupon_id": row[2],
                "status": row[3],
                "issued_date": row[4],
                "used_date": row[5],
                "coupon_code": row[6],
                "coupon_type": row[7],
                "discount_amount": row[8],
                "minimum_spend": row[9],
                "valid_from": row[10],
                "valid_to": row[11],
                "coupon_description": row[12]
            }
            
            if today > coupon["valid_to"] and coupon["status"] == "active":
                coupon["status"] = "expired"
            
            coupons.append(coupon)
        
        return coupons
    
    def get_member_coupon(self, member_id, coupon_id):
        query = '''
        SELECT mc.*, c.coupon_code, c.coupon_type, c.discount_amount, 
               c.minimum_spend, c.valid_from, c.valid_to
        FROM member_coupons mc
        JOIN coupons c ON mc.coupon_id = c.id
        WHERE mc.member_id = ? AND mc.coupon_id = ?
        '''
        result = db.execute_query(query, (member_id, coupon_id))
        
        if result:
            row = result[0]
            return {
                "id": row[0],
                "member_id": row[1],
                "coupon_id": row[2],
                "status": row[3],
                "issued_date": row[4],
                "used_date": row[5],
                "coupon_code": row[6],
                "coupon_type": row[7],
                "discount_amount": row[8],
                "minimum_spend": row[9],
                "valid_from": row[10],
                "valid_to": row[11]
            }
        return None
    
    def _format_coupon(self, row):
        return {
            "id": row[0],
            "coupon_code": row[1],
            "coupon_type": row[2],
            "discount_amount": row[3],
            "minimum_spend": row[4],
            "valid_from": row[5],
            "valid_to": row[6],
            "quantity": row[7],
            "issued_count": row[8] or 0,
            "used_count": row[9] or 0,
            "description": row[10],
            "created_at": row[11]
        }

coupon_manager = CouponManager()
