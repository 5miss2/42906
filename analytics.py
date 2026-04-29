from database import db
from member_manager import member_manager
from transaction_manager import transaction_manager
from garment_manager import garment_manager
from datetime import datetime, timedelta
from collections import defaultdict

class Analytics:
    def __init__(self):
        pass
    
    def get_overview(self, days=30):
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        start_date_str = start_date.strftime("%Y-%m-%d")
        end_date_str = end_date.strftime("%Y-%m-%d")
        
        transaction_stats = transaction_manager.get_transaction_statistics(
            start_date=start_date_str,
            end_date=end_date_str
        )
        
        garment_stats = garment_manager.get_statistics(
            start_date=start_date_str,
            end_date=end_date_str
        )
        
        total_members = len(member_manager.search_members())
        active_members = self.get_active_members_count(days)
        
        return {
            "period": f"最近{days}天",
            "start_date": start_date_str,
            "end_date": end_date_str,
            "finance": {
                "total_recharge": transaction_stats["total_recharge"],
                "total_consume": transaction_stats["total_consume"],
                "recharge_count": transaction_stats["recharge_count"],
                "consume_count": transaction_stats["consume_count"],
                "total_points_earned": transaction_stats["total_points_earned"]
            },
            "garments": {
                "total_garments": garment_stats["total_garments"],
                "total_revenue": garment_stats["total_revenue"],
                "status_statistics": garment_stats["status_statistics"],
                "service_statistics": garment_stats["service_statistics"]
            },
            "members": {
                "total_members": total_members,
                "active_members": active_members,
                "active_rate": round(active_members / total_members * 100, 2) if total_members > 0 else 0
            }
        }
    
    def get_active_members_count(self, days=30):
        start_date = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
        query = '''
        SELECT COUNT(DISTINCT member_id) as active_count
        FROM transactions
        WHERE date(transaction_date) >= ?
        '''
        result = db.execute_query(query, (start_date,))
        return result[0][0] if result else 0
    
    def get_sales_trend(self, days=30):
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        daily_data = defaultdict(lambda: {"recharge": 0.0, "consume": 0.0, "count": 0})
        
        transaction_query = '''
        SELECT date(transaction_date) as date, transaction_type, SUM(amount) as total, COUNT(*) as count
        FROM transactions
        WHERE date(transaction_date) >= ? AND date(transaction_date) <= ?
        GROUP BY date(transaction_date), transaction_type
        ORDER BY date(transaction_date)
        '''
        params = (start_date.strftime("%Y-%m-%d"), end_date.strftime("%Y-%m-%d"))
        results = db.execute_query(transaction_query, params)
        
        for row in results:
            date_str = row[0]
            trans_type = row[1]
            total = row[2]
            count = row[3]
            
            if trans_type == "recharge":
                daily_data[date_str]["recharge"] = total
            elif trans_type == "consume":
                daily_data[date_str]["consume"] = total
                daily_data[date_str]["count"] = count
        
        trend_data = []
        current = start_date
        while current <= end_date:
            date_str = current.strftime("%Y-%m-%d")
            data = daily_data.get(date_str, {"recharge": 0.0, "consume": 0.0, "count": 0})
            trend_data.append({
                "date": date_str,
                "recharge": data["recharge"],
                "consume": data["consume"],
                "transaction_count": data["count"]
            })
            current += timedelta(days=1)
        
        total_recharge = sum(d["recharge"] for d in trend_data)
        total_consume = sum(d["consume"] for d in trend_data)
        total_transactions = sum(d["transaction_count"] for d in trend_data)
        
        return {
            "period_days": days,
            "start_date": start_date.strftime("%Y-%m-%d"),
            "end_date": end_date.strftime("%Y-%m-%d"),
            "daily_trend": trend_data,
            "summary": {
                "total_recharge": total_recharge,
                "total_consume": total_consume,
                "total_transactions": total_transactions,
                "avg_daily_recharge": round(total_recharge / days, 2) if days > 0 else 0,
                "avg_daily_consume": round(total_consume / days, 2) if days > 0 else 0
            }
        }
    
    def get_member_analysis(self):
        query = '''
        SELECT m.id, m.name, m.phone, m.balance, m.points, m.join_date,
               COUNT(t.id) as transaction_count,
               COALESCE(SUM(CASE WHEN t.transaction_type = 'recharge' THEN t.amount ELSE 0 END), 0) as total_recharge,
               COALESCE(SUM(CASE WHEN t.transaction_type = 'consume' THEN t.amount ELSE 0 END), 0) as total_consume,
               MAX(t.transaction_date) as last_transaction_date
        FROM members m
        LEFT JOIN transactions t ON m.id = t.member_id
        GROUP BY m.id, m.name, m.phone, m.balance, m.points, m.join_date
        ORDER BY total_consume DESC
        '''
        
        results = db.execute_query(query)
        
        members = []
        for row in results:
            members.append({
                "id": row[0],
                "name": row[1],
                "phone": row[2],
                "balance": row[3],
                "points": row[4],
                "join_date": row[5],
                "transaction_count": row[6],
                "total_recharge": row[7],
                "total_consume": row[8],
                "last_transaction_date": row[9]
            })
        
        high_value_members = [m for m in members if m["total_consume"] >= 500]
        inactive_members = []
        today = datetime.now()
        for m in members:
            if m["last_transaction_date"]:
                try:
                    last_date = datetime.strptime(m["last_transaction_date"].split()[0], "%Y-%m-%d")
                    if (today - last_date).days > 90:
                        inactive_members.append(m)
                except:
                    pass
        
        return {
            "total_members": len(members),
            "high_value_members": {
                "count": len(high_value_members),
                "list": high_value_members[:10]
            },
            "inactive_members": {
                "count": len(inactive_members),
                "list": inactive_members[:10]
            },
            "top_spenders": members[:10]
        }
    
    def get_service_analysis(self, days=30):
        start_date = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
        
        query = '''
        SELECT service_type, 
               COUNT(*) as count, 
               COALESCE(SUM(service_price), 0) as revenue,
               COALESCE(AVG(service_price), 0) as avg_price
        FROM garment_records
        WHERE date(received_date) >= ?
        GROUP BY service_type
        ORDER BY count DESC
        '''
        
        results = db.execute_query(query, (start_date,))
        
        service_data = []
        total_count = 0
        total_revenue = 0.0
        
        for row in results:
            count = row[1]
            revenue = row[2]
            total_count += count
            total_revenue += revenue
            
            service_data.append({
                "service_type": row[0],
                "count": count,
                "revenue": revenue,
                "avg_price": round(row[3], 2),
                "percentage": 0
            })
        
        for service in service_data:
            if total_count > 0:
                service["percentage"] = round(service["count"] / total_count * 100, 2)
        
        return {
            "period_days": days,
            "start_date": start_date,
            "total_services": total_count,
            "total_revenue": total_revenue,
            "service_breakdown": service_data
        }
    
    def get_monthly_comparison(self, months=6):
        end_date = datetime.now()
        start_date = end_date - timedelta(days=months * 30)
        
        query = '''
        SELECT strftime('%Y-%m', transaction_date) as month,
               transaction_type,
               SUM(amount) as total,
               COUNT(*) as count
        FROM transactions
        WHERE date(transaction_date) >= ? AND date(transaction_date) <= ?
        GROUP BY strftime('%Y-%m', transaction_date), transaction_type
        ORDER BY month
        '''
        
        params = (start_date.strftime("%Y-%m-%d"), end_date.strftime("%Y-%m-%d"))
        results = db.execute_query(query, params)
        
        monthly_data = defaultdict(lambda: {"recharge": 0.0, "consume": 0.0, "recharge_count": 0, "consume_count": 0})
        
        for row in results:
            month = row[0]
            trans_type = row[1]
            total = row[2]
            count = row[3]
            
            if trans_type == "recharge":
                monthly_data[month]["recharge"] = total
                monthly_data[month]["recharge_count"] = count
            elif trans_type == "consume":
                monthly_data[month]["consume"] = total
                monthly_data[month]["consume_count"] = count
        
        comparison = []
        for month, data in sorted(monthly_data.items()):
            comparison.append({
                "month": month,
                "total_recharge": data["recharge"],
                "total_consume": data["consume"],
                "recharge_count": data["recharge_count"],
                "consume_count": data["consume_count"],
                "net_income": data["recharge"] - data["consume"]
            })
        
        return {
            "period_months": months,
            "monthly_comparison": comparison
        }
    
    def export_report(self, report_type, days=30):
        reports = {
            "overview": self.get_overview(days),
            "sales_trend": self.get_sales_trend(days),
            "member_analysis": self.get_member_analysis(),
            "service_analysis": self.get_service_analysis(days),
            "monthly_comparison": self.get_monthly_comparison(6)
        }
        
        return reports.get(report_type, {"error": "无效的报告类型"})

analytics = Analytics()
