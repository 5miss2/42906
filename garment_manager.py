from database import db
from member_manager import member_manager
from transaction_manager import transaction_manager
from datetime import datetime, timedelta

class GarmentManager:
    def __init__(self):
        self.status_options = ["received", "washing", "drying", "ironing", "ready", "delivered"]
        self.status_names = {
            "received": "已接收",
            "washing": "洗涤中",
            "drying": "烘干中",
            "ironing": "熨烫中",
            "ready": "待取",
            "delivered": "已交付"
        }
        
        self.service_types = {
            "干洗": "dry_clean",
            "水洗": "wash",
            "熨烫": "iron",
            "皮革护理": "leather_care",
            "奢侈品护理": "luxury_care",
            "织补": "mend",
            "染色": "dye"
        }
        
        self.garment_types = [
            "上衣", "裤子", "外套", "大衣", "西装", "衬衫", "T恤", 
            "连衣裙", "裙子", "毛衣", "羽绒服", "皮衣", "皮具", 
            "床上用品", "窗帘", "地毯", "其他"
        ]
    
    def add_garment_record(self, member_id, garment_type, garment_name, service_type, 
                           service_price, color=None, fabric=None, 
                           expected_delivery_days=3, notes=None):
        member = member_manager.get_member_by_id(member_id)
        if not member:
            return {"success": False, "error": "会员不存在"}
        
        if service_price < 0:
            return {"success": False, "error": "服务价格不能为负数"}
        
        received_date = datetime.now().strftime("%Y-%m-%d")
        
        if expected_delivery_days:
            expected_delivery_date = (datetime.now() + timedelta(days=expected_delivery_days)).strftime("%Y-%m-%d")
        else:
            expected_delivery_date = None
        
        query = '''
        INSERT INTO garment_records (
            member_id, garment_type, garment_name, color, fabric, 
            service_type, service_price, status, received_date, 
            expected_delivery_date, notes
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        '''
        params = (
            member_id, garment_type, garment_name, color, fabric,
            service_type, service_price, "received", received_date,
            expected_delivery_date, notes
        )
        
        try:
            record_id = db.execute_query(query, params, commit=True)
            return {
                "success": True,
                "record_id": record_id,
                "member_name": member["name"],
                "garment_name": garment_name,
                "service_type": service_type,
                "service_price": service_price,
                "status": "已接收",
                "message": "衣物记录创建成功"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def get_garment_record(self, record_id):
        query = '''
        SELECT gr.*, m.name as member_name, m.phone as member_phone
        FROM garment_records gr
        JOIN members m ON gr.member_id = m.id
        WHERE gr.id = ?
        '''
        result = db.execute_query(query, (record_id,))
        
        if result:
            return self._format_garment_record(result[0])
        return None
    
    def get_member_garments(self, member_id, status=None):
        query = '''
        SELECT gr.*, m.name as member_name, m.phone as member_phone
        FROM garment_records gr
        JOIN members m ON gr.member_id = m.id
        WHERE gr.member_id = ?
        '''
        params = [member_id]
        
        if status:
            query += " AND gr.status = ?"
            params.append(status)
        
        query += " ORDER BY gr.received_date DESC"
        results = db.execute_query(query, params)
        
        return [self._format_garment_record(row) for row in results]
    
    def get_garments_by_status(self, status):
        query = '''
        SELECT gr.*, m.name as member_name, m.phone as member_phone
        FROM garment_records gr
        JOIN members m ON gr.member_id = m.id
        WHERE gr.status = ?
        ORDER BY gr.received_date
        '''
        results = db.execute_query(query, (status,))
        
        return [self._format_garment_record(row) for row in results]
    
    def update_garment_status(self, record_id, new_status, notes=None):
        if new_status not in self.status_options:
            return {"success": False, "error": f"无效的状态，可选状态: {', '.join(self.status_options)}"}
        
        record = self.get_garment_record(record_id)
        if not record:
            return {"success": False, "error": "衣物记录不存在"}
        
        current_status_index = self.status_options.index(record["status"])
        new_status_index = self.status_options.index(new_status)
        
        if new_status_index < current_status_index:
            return {"success": False, "error": "状态不能回退"}
        
        update_fields = ["status = ?"]
        params = [new_status]
        
        if new_status == "delivered":
            update_fields.append("actual_delivery_date = CURRENT_DATE")
        
        if notes:
            if record["notes"]:
                new_notes = f"{record['notes']}\n[{datetime.now().strftime('%Y-%m-%d %H:%M')}] {notes}"
            else:
                new_notes = f"[{datetime.now().strftime('%Y-%m-%d %H:%M')}] {notes}"
            update_fields.append("notes = ?")
            params.append(new_notes)
        
        params.append(record_id)
        query = f"UPDATE garment_records SET {', '.join(update_fields)} WHERE id = ?"
        
        try:
            db.execute_query(query, params, commit=True)
            return {
                "success": True,
                "record_id": record_id,
                "old_status": self.status_names.get(record["status"], record["status"]),
                "new_status": self.status_names.get(new_status, new_status),
                "message": "状态更新成功"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def deliver_garment(self, record_id, use_balance=True, use_coupon_id=None):
        record = self.get_garment_record(record_id)
        if not record:
            return {"success": False, "error": "衣物记录不存在"}
        
        if record["status"] == "delivered":
            return {"success": False, "error": "衣物已交付"}
        
        if use_balance:
            consume_result = transaction_manager.consume(
                record["member_id"],
                record["service_price"],
                description=f"衣物护理服务: {record['garment_name']} - {record['service_type']}",
                use_coupon_id=use_coupon_id
            )
            
            if not consume_result["success"]:
                return consume_result
        
        status_result = self.update_garment_status(record_id, "delivered")
        if not status_result["success"]:
            return status_result
        
        result = {
            "success": True,
            "record_id": record_id,
            "member_name": record["member_name"],
            "garment_name": record["garment_name"],
            "service_price": record["service_price"],
            "message": "衣物交付成功"
        }
        
        if use_balance and 'consume_result' in locals():
            result["consume_details"] = consume_result
        
        return result
    
    def get_overdue_garments(self):
        today = datetime.now().strftime("%Y-%m-%d")
        query = '''
        SELECT gr.*, m.name as member_name, m.phone as member_phone
        FROM garment_records gr
        JOIN members m ON gr.member_id = m.id
        WHERE gr.status != 'delivered' 
          AND gr.expected_delivery_date IS NOT NULL 
          AND gr.expected_delivery_date < ?
        ORDER BY gr.expected_delivery_date
        '''
        results = db.execute_query(query, (today,))
        
        return [self._format_garment_record(row) for row in results]
    
    def get_statistics(self, start_date=None, end_date=None):
        conditions = []
        params = []
        
        if start_date:
            conditions.append("date(received_date) >= ?")
            params.append(start_date)
        
        if end_date:
            conditions.append("date(received_date) <= ?")
            params.append(end_date)
        
        where_clause = " AND ".join(conditions) if conditions else "1=1"
        
        total_query = f'''
        SELECT COUNT(*) as total, COALESCE(SUM(service_price), 0) as total_revenue
        FROM garment_records 
        WHERE {where_clause}
        '''
        
        status_query = f'''
        SELECT status, COUNT(*) as count, COALESCE(SUM(service_price), 0) as revenue
        FROM garment_records 
        WHERE {where_clause}
        GROUP BY status
        '''
        
        service_query = f'''
        SELECT service_type, COUNT(*) as count, COALESCE(SUM(service_price), 0) as revenue
        FROM garment_records 
        WHERE {where_clause}
        GROUP BY service_type
        ORDER BY count DESC
        '''
        
        total_result = db.execute_query(total_query, params if params else None)
        status_results = db.execute_query(status_query, params if params else None)
        service_results = db.execute_query(service_query, params if params else None)
        
        status_stats = {}
        for row in status_results:
            status_stats[row[0]] = {
                "count": row[1],
                "revenue": row[2],
                "name": self.status_names.get(row[0], row[0])
            }
        
        service_stats = []
        for row in service_results:
            service_stats.append({
                "service_type": row[0],
                "count": row[1],
                "revenue": row[2]
            })
        
        return {
            "total_garments": total_result[0][0] if total_result else 0,
            "total_revenue": total_result[0][1] if total_result else 0,
            "status_statistics": status_stats,
            "service_statistics": service_stats
        }
    
    def _format_garment_record(self, row):
        return {
            "id": row[0],
            "member_id": row[1],
            "member_name": row[12] if len(row) > 12 else None,
            "member_phone": row[13] if len(row) > 13 else None,
            "garment_type": row[2],
            "garment_name": row[3],
            "color": row[4],
            "fabric": row[5],
            "service_type": row[6],
            "service_price": row[7],
            "status": row[8],
            "status_name": self.status_names.get(row[8], row[8]),
            "received_date": row[9],
            "expected_delivery_date": row[10],
            "actual_delivery_date": row[11],
            "notes": row[12] if len(row) > 12 else None
        }

garment_manager = GarmentManager()
