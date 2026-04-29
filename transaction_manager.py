from database import db
from member_manager import member_manager
from datetime import datetime

class TransactionManager:
    def __init__(self):
        self.points_per_yuan = 1
    
    def recharge(self, member_id, amount, description="会员充值"):
        if amount <= 0:
            return {"success": False, "error": "充值金额必须大于0"}
        
        member = member_manager.get_member_by_id(member_id)
        if not member:
            return {"success": False, "error": "会员不存在"}
        
        balance_result = member_manager.update_balance_and_points(
            member_id, 
            balance_change=amount, 
            points_change=0
        )
        
        if not balance_result["success"]:
            return balance_result
        
        query = '''
        INSERT INTO transactions (member_id, transaction_type, amount, points_earned, description)
        VALUES (?, ?, ?, ?, ?)
        '''
        params = (member_id, "recharge", amount, 0, description)
        
        try:
            transaction_id = db.execute_query(query, params, commit=True)
            return {
                "success": True,
                "transaction_id": transaction_id,
                "member_name": member["name"],
                "recharge_amount": amount,
                "new_balance": balance_result["new_balance"],
                "message": "充值成功"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def consume(self, member_id, amount, description="会员消费", use_coupon_id=None):
        if amount <= 0:
            return {"success": False, "error": "消费金额必须大于0"}
        
        member = member_manager.get_member_by_id(member_id)
        if not member:
            return {"success": False, "error": "会员不存在"}
        
        final_amount = amount
        
        if use_coupon_id:
            coupon_result = self._apply_coupon(member_id, use_coupon_id, amount)
            if coupon_result["success"]:
                final_amount = coupon_result["final_amount"]
                description += f" (使用优惠券，优惠{amount - final_amount}元)"
            else:
                return coupon_result
        
        if member["balance"] < final_amount:
            return {"success": False, "error": f"余额不足，当前余额: {member['balance']}元，需支付: {final_amount}元"}
        
        points_earned = int(final_amount * self.points_per_yuan)
        
        balance_result = member_manager.update_balance_and_points(
            member_id, 
            balance_change=-final_amount, 
            points_change=points_earned
        )
        
        if not balance_result["success"]:
            return balance_result
        
        query = '''
        INSERT INTO transactions (member_id, transaction_type, amount, points_earned, description)
        VALUES (?, ?, ?, ?, ?)
        '''
        params = (member_id, "consume", final_amount, points_earned, description)
        
        try:
            transaction_id = db.execute_query(query, params, commit=True)
            return {
                "success": True,
                "transaction_id": transaction_id,
                "member_name": member["name"],
                "original_amount": amount,
                "final_amount": final_amount,
                "points_earned": points_earned,
                "new_balance": balance_result["new_balance"],
                "new_points": balance_result["new_points"],
                "message": "消费成功"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _apply_coupon(self, member_id, coupon_id, amount):
        from coupon_manager import coupon_manager
        
        member_coupon = coupon_manager.get_member_coupon(member_id, coupon_id)
        if not member_coupon or member_coupon["status"] != "active":
            return {"success": False, "error": "优惠券无效或已使用"}
        
        coupon = coupon_manager.get_coupon_by_id(coupon_id)
        if not coupon:
            return {"success": False, "error": "优惠券不存在"}
        
        today = datetime.now().strftime("%Y-%m-%d")
        if today < coupon["valid_from"] or today > coupon["valid_to"]:
            return {"success": False, "error": "优惠券不在有效期内"}
        
        if amount < coupon["minimum_spend"]:
            return {"success": False, "error": f"消费金额不满足优惠券最低消费要求（{coupon['minimum_spend']}元）"}
        
        if coupon["coupon_type"] == "fixed":
            discount = coupon["discount_amount"]
        elif coupon["coupon_type"] == "percentage":
            discount = amount * (coupon["discount_amount"] / 100)
        else:
            return {"success": False, "error": "未知的优惠券类型"}
        
        final_amount = max(0, amount - discount)
        return {"success": True, "final_amount": final_amount, "discount": discount}
    
    def get_transactions_by_member(self, member_id, limit=None):
        if limit:
            query = '''
            SELECT * FROM transactions 
            WHERE member_id = ? 
            ORDER BY transaction_date DESC 
            LIMIT ?
            '''
            results = db.execute_query(query, (member_id, limit))
        else:
            query = '''
            SELECT * FROM transactions 
            WHERE member_id = ? 
            ORDER BY transaction_date DESC
            '''
            results = db.execute_query(query, (member_id,))
        
        return [self._format_transaction(row) for row in results]
    
    def get_all_transactions(self, transaction_type=None, start_date=None, end_date=None):
        query = "SELECT * FROM transactions WHERE 1=1"
        params = []
        
        if transaction_type:
            query += " AND transaction_type = ?"
            params.append(transaction_type)
        
        if start_date:
            query += " AND date(transaction_date) >= ?"
            params.append(start_date)
        
        if end_date:
            query += " AND date(transaction_date) <= ?"
            params.append(end_date)
        
        query += " ORDER BY transaction_date DESC"
        results = db.execute_query(query, params if params else None)
        
        return [self._format_transaction(row) for row in results]
    
    def get_transaction_statistics(self, start_date=None, end_date=None):
        conditions = []
        params = []
        
        if start_date:
            conditions.append("date(transaction_date) >= ?")
            params.append(start_date)
        
        if end_date:
            conditions.append("date(transaction_date) <= ?")
            params.append(end_date)
        
        where_clause = " AND ".join(conditions) if conditions else "1=1"
        
        recharge_query = f'''
        SELECT COALESCE(SUM(amount), 0) as total_recharge,
               COUNT(*) as recharge_count
        FROM transactions 
        WHERE transaction_type = 'recharge' AND {where_clause}
        '''
        
        consume_query = f'''
        SELECT COALESCE(SUM(amount), 0) as total_consume,
               COUNT(*) as consume_count,
               COALESCE(SUM(points_earned), 0) as total_points_earned
        FROM transactions 
        WHERE transaction_type = 'consume' AND {where_clause}
        '''
        
        recharge_result = db.execute_query(recharge_query, params if params else None)
        consume_result = db.execute_query(consume_query, params if params else None)
        
        return {
            "total_recharge": recharge_result[0][0] if recharge_result else 0,
            "recharge_count": recharge_result[0][1] if recharge_result else 0,
            "total_consume": consume_result[0][0] if consume_result else 0,
            "consume_count": consume_result[0][1] if consume_result else 0,
            "total_points_earned": consume_result[0][2] if consume_result else 0
        }
    
    def _format_transaction(self, row):
        return {
            "id": row[0],
            "member_id": row[1],
            "transaction_type": row[2],
            "amount": row[3],
            "points_earned": row[4],
            "description": row[5],
            "transaction_date": row[6]
        }

transaction_manager = TransactionManager()
