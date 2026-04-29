from database import db
from member_manager import member_manager
from transaction_manager import transaction_manager
from datetime import datetime

class PointsManager:
    def __init__(self):
        self.exchange_rules = {
            "discount_10": {"points": 100, "type": "discount", "value": 10, "description": "100积分兑换10元抵扣券"},
            "discount_20": {"points": 200, "type": "discount", "value": 20, "description": "200积分兑换20元抵扣券"},
            "discount_50": {"points": 500, "type": "discount", "value": 50, "description": "500积分兑换50元抵扣券"},
            "free_wash": {"points": 300, "type": "service", "value": "免费洗衣一次", "description": "300积分兑换免费洗衣一次"},
            "vip_upgrade": {"points": 1000, "type": "membership", "value": "VIP会员升级", "description": "1000积分升级VIP会员"}
        }
    
    def get_exchange_rules(self):
        return self.exchange_rules
    
    def get_member_points(self, member_id):
        member = member_manager.get_member_by_id(member_id)
        if not member:
            return {"success": False, "error": "会员不存在"}
        return {"success": True, "points": member["points"]}
    
    def exchange_points(self, member_id, rule_key):
        member = member_manager.get_member_by_id(member_id)
        if not member:
            return {"success": False, "error": "会员不存在"}
        
        if rule_key not in self.exchange_rules:
            return {"success": False, "error": "无效的兑换规则"}
        
        rule = self.exchange_rules[rule_key]
        required_points = rule["points"]
        
        if member["points"] < required_points:
            return {
                "success": False, 
                "error": f"积分不足，需要{required_points}积分，当前有{member['points']}积分"
            }
        
        balance_result = member_manager.update_balance_and_points(
            member_id, 
            balance_change=0, 
            points_change=-required_points
        )
        
        if not balance_result["success"]:
            return balance_result
        
        description = f"积分兑换: {rule['description']}"
        
        exchange_query = '''
        INSERT INTO points_exchange (member_id, exchange_type, points_used, description)
        VALUES (?, ?, ?, ?)
        '''
        exchange_params = (member_id, rule["type"], required_points, description)
        
        transaction_query = '''
        INSERT INTO transactions (member_id, transaction_type, amount, points_earned, description)
        VALUES (?, ?, ?, ?, ?)
        '''
        transaction_params = (member_id, "points_exchange", 0.0, -required_points, description)
        
        try:
            db.execute_query(exchange_query, exchange_params, commit=True)
            db.execute_query(transaction_query, transaction_params, commit=True)
            
            return {
                "success": True,
                "member_name": member["name"],
                "exchange_type": rule["type"],
                "exchange_value": rule["value"],
                "points_used": required_points,
                "remaining_points": balance_result["new_points"],
                "message": "积分兑换成功"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def grant_points(self, member_id, points, description="积分赠送"):
        if points <= 0:
            return {"success": False, "error": "赠送积分必须大于0"}
        
        member = member_manager.get_member_by_id(member_id)
        if not member:
            return {"success": False, "error": "会员不存在"}
        
        balance_result = member_manager.update_balance_and_points(
            member_id, 
            balance_change=0, 
            points_change=points
        )
        
        if not balance_result["success"]:
            return balance_result
        
        query = '''
        INSERT INTO transactions (member_id, transaction_type, amount, points_earned, description)
        VALUES (?, ?, ?, ?, ?)
        '''
        params = (member_id, "points_grant", 0.0, points, description)
        
        try:
            transaction_id = db.execute_query(query, params, commit=True)
            return {
                "success": True,
                "transaction_id": transaction_id,
                "member_name": member["name"],
                "points_granted": points,
                "new_points": balance_result["new_points"],
                "message": "积分赠送成功"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def get_member_exchange_history(self, member_id, limit=None):
        if limit:
            query = '''
            SELECT * FROM points_exchange 
            WHERE member_id = ? 
            ORDER BY exchange_date DESC 
            LIMIT ?
            '''
            results = db.execute_query(query, (member_id, limit))
        else:
            query = '''
            SELECT * FROM points_exchange 
            WHERE member_id = ? 
            ORDER BY exchange_date DESC
            '''
            results = db.execute_query(query, (member_id,))
        
        return [self._format_exchange(row) for row in results]
    
    def get_all_exchanges(self, start_date=None, end_date=None):
        query = "SELECT * FROM points_exchange WHERE 1=1"
        params = []
        
        if start_date:
            query += " AND date(exchange_date) >= ?"
            params.append(start_date)
        
        if end_date:
            query += " AND date(exchange_date) <= ?"
            params.append(end_date)
        
        query += " ORDER BY exchange_date DESC"
        results = db.execute_query(query, params if params else None)
        
        return [self._format_exchange(row) for row in results]
    
    def get_points_statistics(self, start_date=None, end_date=None):
        conditions = []
        params = []
        
        if start_date:
            conditions.append("date(transaction_date) >= ?")
            params.append(start_date)
        
        if end_date:
            conditions.append("date(transaction_date) <= ?")
            params.append(end_date)
        
        where_clause = " AND ".join(conditions) if conditions else "1=1"
        
        points_earned_query = f'''
        SELECT COALESCE(SUM(points_earned), 0) as total_earned
        FROM transactions 
        WHERE points_earned > 0 AND {where_clause}
        '''
        
        points_used_query = f'''
        SELECT COALESCE(SUM(ABS(points_earned)), 0) as total_used
        FROM transactions 
        WHERE points_earned < 0 AND {where_clause}
        '''
        
        earned_result = db.execute_query(points_earned_query, params if params else None)
        used_result = db.execute_query(points_used_query, params if params else None)
        
        return {
            "total_points_earned": earned_result[0][0] if earned_result else 0,
            "total_points_used": used_result[0][0] if used_result else 0,
            "net_points": (earned_result[0][0] if earned_result else 0) - (used_result[0][0] if used_result else 0)
        }
    
    def _format_exchange(self, row):
        return {
            "id": row[0],
            "member_id": row[1],
            "exchange_type": row[2],
            "points_used": row[3],
            "description": row[4],
            "exchange_date": row[5]
        }

points_manager = PointsManager()
