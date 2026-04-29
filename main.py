import os
import sys
from datetime import datetime
from member_manager import member_manager
from transaction_manager import transaction_manager
from coupon_manager import coupon_manager
from points_manager import points_manager
from garment_manager import garment_manager
from birthday_reminder import birthday_reminder
from analytics import analytics

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def print_header(title):
    clear_screen()
    print("=" * 60)
    print(f"            {title}")
    print("=" * 60)
    print()

def print_menu(options):
    for i, option in enumerate(options, 1):
        print(f"  {i}. {option}")
    print(f"  0. 返回上一级")
    print()

def get_input(prompt, required=True, input_type=str):
    while True:
        try:
            user_input = input(prompt).strip()
            if required and not user_input:
                print("此项为必填项，请重新输入。")
                continue
            if input_type == int:
                return int(user_input) if user_input else None
            if input_type == float:
                return float(user_input) if user_input else None
            return user_input
        except ValueError:
            print("输入格式不正确，请重新输入。")

def pause():
    input("\n按回车键继续...")

def print_member_detail(member):
    print(f"\n{'='*60}")
    print(f"                    会员详情")
    print(f"{'='*60}")
    print(f"\n【基本信息】")
    print(f"  会员编号: {member['member_code']}")
    print(f"  姓名: {member['name']}")
    print(f"  性别: {member.get('gender', '未设置')}")
    print(f"  手机: {member['phone']}")
    print(f"  邮箱: {member.get('email', '未设置') or '未设置'}")
    print(f"  身份证: {member.get('id_card', '未设置') or '未设置'}")
    print(f"  生日: {member['birthday'] or '未设置'}")
    print(f"  地址: {member.get('address', '未设置') or '未设置'}")
    print(f"  注册日期: {member['join_date']}")
    
    print(f"\n【账户信息】")
    print(f"  会员等级: {member.get('member_level', '普通会员')}")
    print(f"  账户余额: ¥{member['balance']:.2f}")
    print(f"  可用积分: {member['points']}")
    print(f"  累计消费: ¥{member.get('total_consume', 0.0):.2f}")
    print(f"  最后交易: {member.get('last_transaction_date', '无') or '无'}")
    print(f"  状态: {'正常' if member['status'] == 'active' else '已停用'}")
    
    if member.get('notes'):
        print(f"\n【备注】")
        print(f"  {member['notes']}")

def print_member_level_info(level_benefits):
    if not level_benefits.get("success"):
        return
    
    print(f"\n【会员等级权益】")
    print(f"  当前等级: {level_benefits['current_level']}")
    print(f"  消费折扣: {level_benefits['discount_description']}")
    print(f"  积分倍率: {level_benefits['points_description']}")
    print(f"  累计消费: ¥{level_benefits['current_total_consume']:.2f}")
    
    next_level = level_benefits.get('next_level')
    if next_level:
        need_more = next_level['required_consume'] - level_benefits['current_total_consume']
        print(f"\n  距离下一等级 [{next_level['level_name']}] 还需消费: ¥{need_more:.2f}")

def member_management_menu():
    while True:
        print_header("会员管理系统")
        
        stats = member_manager.get_member_statistics()
        print(f"  总会员数: {stats['total_members']} | 活跃: {stats['active_members']} | 停用: {stats['inactive_members']}")
        print()
        
        print_menu([
            "新增会员",
            "查询会员",
            "查看会员详情",
            "修改会员信息",
            "会员列表",
            "高级筛选查询",
            "会员等级管理",
            "会员统计",
            "批量操作",
            "停用/启用会员"
        ])
        
        choice = get_input("请选择操作: ", input_type=int)
        
        if choice == 0:
            break
        
        elif choice == 1:
            print_header("新增会员")
            print("请填写会员信息（带*为必填项）")
            print()
            
            name = get_input("* 姓名: ")
            phone = get_input("* 手机号: ")
            
            print(f"\n可选信息:")
            gender = get_input("  性别 (男/女): ", required=False)
            birthday = get_input("  生日 (YYYY-MM-DD): ", required=False)
            email = get_input("  邮箱: ", required=False)
            id_card = get_input("  身份证号: ", required=False)
            address = get_input("  地址: ", required=False)
            notes = get_input("  备注: ", required=False)
            
            result = member_manager.add_member(
                name, phone, birthday, gender,
                address, email, id_card, notes
            )
            
            if result["success"]:
                print(f"\n✓ 会员创建成功！")
                print(f"  会员编号: {result['member_code']}")
            else:
                print(f"\n✗ 创建失败: {result['error']}")
            pause()
        
        elif choice == 2:
            print_header("查询会员")
            keyword = get_input("请输入会员姓名/手机号/会员编号: ")
            
            if keyword.isdigit() and len(keyword) == 11:
                member = member_manager.get_member_by_phone(keyword)
                if member:
                    print_member_detail(member)
                else:
                    print("\n✗ 未找到该手机号的会员。")
            else:
                result = member_manager.search_members(keyword, page_size=100)
                members = result["members"]
                
                if members:
                    print(f"\n找到 {result['pagination']['total_count']} 个会员:")
                    for i, m in enumerate(members, 1):
                        status = "正常" if m['status'] == 'active' else "停用"
                        print(f"\n  [{i}] 会员编号: {m['member_code']}")
                        print(f"      姓名: {m['name']} | 手机: {m['phone']}")
                        print(f"      等级: {m.get('member_level', '普通会员')} | 余额: ¥{m['balance']:.2f} | 状态: {status}")
                else:
                    print("\n未找到匹配的会员。")
            pause()
        
        elif choice == 3:
            print_header("查看会员详情")
            member_code = get_input("请输入会员编号: ")
            member = member_manager.get_member_by_code(member_code)
            
            if member:
                print_member_detail(member)
                
                level_benefits = member_manager.get_member_level_benefits(member['id'])
                print_member_level_info(level_benefits)
                
                print(f"\n{'='*60}")
                print("【最近交易记录】")
                detail = member_manager.get_member_detail(member['id'])
                if detail['success']:
                    if detail['recent_transactions']:
                        for t in detail['recent_transactions']:
                            type_name = "充值" if t['transaction_type'] == 'recharge' else "消费"
                            points_info = f" (+{t['points_earned']}积分)" if t['points_earned'] > 0 else ""
                            print(f"  [{t['transaction_date'][:10]}] {type_name}: ¥{t['amount']:.2f}{points_info}")
                    else:
                        print("  暂无交易记录")
                    
                    if detail['active_coupons']:
                        print(f"\n【可用优惠券 ({len(detail['active_coupons'])}张)】")
                        for c in detail['active_coupons']:
                            if c['coupon_type'] == 'fixed':
                                discount = f"减{c['discount_amount']}元"
                            else:
                                discount = f"{c['discount_amount']}折"
                            print(f"  {c['coupon_code']}: {discount} (有效期至{c['valid_to']})")
                    
                    if detail['pending_garments']:
                        print(f"\n【待取衣物 ({len(detail['pending_garments'])}件)】")
                        for g in detail['pending_garments']:
                            print(f"  {g['garment_name']} - {g['status_name']} (预计{g['expected_delivery_date'] or '未知'})")
            else:
                print("\n✗ 会员不存在。")
            pause()
        
        elif choice == 4:
            print_header("修改会员信息")
            member_code = get_input("请输入会员编号: ")
            member = member_manager.get_member_by_code(member_code)
            
            if member:
                print_member_detail(member)
                
                print(f"\n{'='*60}")
                print("请输入新信息（直接回车保持不变，输入'clear'清空）:")
                print()
                
                new_name = get_input("  姓名: ", required=False)
                new_phone = get_input("  手机: ", required=False)
                new_gender = get_input("  性别: ", required=False)
                new_birthday = get_input("  生日 (YYYY-MM-DD): ", required=False)
                new_email = get_input("  邮箱: ", required=False)
                new_id_card = get_input("  身份证: ", required=False)
                new_address = get_input("  地址: ", required=False)
                new_notes = get_input("  备注: ", required=False)
                
                updates = {}
                if new_name and new_name != member['name']:
                    updates['name'] = new_name if new_name != 'clear' else None
                if new_phone and new_phone != member['phone']:
                    updates['phone'] = new_phone if new_phone != 'clear' else None
                if new_gender:
                    updates['gender'] = new_gender if new_gender != 'clear' else None
                if new_birthday:
                    updates['birthday'] = new_birthday if new_birthday != 'clear' else None
                if new_email:
                    updates['email'] = new_email if new_email != 'clear' else None
                if new_id_card:
                    updates['id_card'] = new_id_card if new_id_card != 'clear' else None
                if new_address:
                    updates['address'] = new_address if new_address != 'clear' else None
                if new_notes:
                    updates['notes'] = new_notes if new_notes != 'clear' else None
                
                if updates:
                    result = member_manager.update_member(member['id'], **updates)
                    if result["success"]:
                        print("\n✓ 会员信息更新成功！")
                    else:
                        print(f"\n✗ 更新失败: {result['error']}")
                else:
                    print("\n没有需要更新的信息。")
            else:
                print("\n✗ 会员不存在。")
            pause()
        
        elif choice == 5:
            print_header("会员列表")
            page = 1
            page_size = 10
            
            while True:
                result = member_manager.search_members(page=page, page_size=page_size)
                members = result["members"]
                pagination = result["pagination"]
                
                print(f"\n{'编号':<14} {'姓名':<10} {'等级':<10} {'余额':<12} {'积分':<8} {'状态'}")
                print("-" * 70)
                for m in members:
                    status = "正常" if m['status'] == 'active' else "停用"
                    level = m.get('member_level', '普通会员')[:8]
                    print(f"{m['member_code']:<14} {m['name']:<10} {level:<10} ¥{m['balance']:<10.2f} {m['points']:<8} {status}")
                
                print(f"\n第 {pagination['current_page']}/{pagination['total_pages']} 页，共 {pagination['total_count']} 条记录")
                
                if pagination['total_pages'] <= 1:
                    break
                
                nav = get_input("\n操作: n下一页, p上一页, g第x页, q退出: ", required=False)
                if not nav or nav.lower() == 'q':
                    break
                elif nav.lower() == 'n' and pagination['has_next']:
                    page += 1
                elif nav.lower() == 'p' and pagination['has_prev']:
                    page -= 1
                elif nav.lower().startswith('g'):
                    try:
                        target_page = int(nav[1:])
                        if 1 <= target_page <= pagination['total_pages']:
                            page = target_page
                    except:
                        pass
            
            pause()
        
        elif choice == 6:
            print_header("高级筛选查询")
            print("请输入筛选条件（直接回车跳过）:")
            print()
            
            keyword = get_input("  关键词 (姓名/电话/编号): ", required=False)
            status = get_input("  状态 (active正常/inactive停用): ", required=False)
            
            print(f"\n会员等级选项:")
            levels = member_manager.get_member_level_config()
            for level in levels:
                print(f"  {level['level_name']} (累计消费≥¥{level['min_consume']})")
            member_level = get_input("  会员等级: ", required=False)
            
            print(f"\n余额范围:")
            min_balance = get_input("  最小余额: ", required=False, input_type=float)
            max_balance = get_input("  最大余额: ", required=False, input_type=float)
            
            print(f"\n积分范围:")
            min_points = get_input("  最小积分: ", required=False, input_type=int)
            max_points = get_input("  最大积分: ", required=False, input_type=int)
            
            print(f"\n注册日期范围 (YYYY-MM-DD):")
            join_date_from = get_input("  开始日期: ", required=False)
            join_date_to = get_input("  结束日期: ", required=False)
            
            result = member_manager.search_members(
                keyword=keyword,
                status=status,
                member_level=member_level,
                min_balance=min_balance,
                max_balance=max_balance,
                min_points=min_points,
                max_points=max_points,
                join_date_from=join_date_from,
                join_date_to=join_date_to,
                page_size=100
            )
            
            members = result["members"]
            if members:
                print(f"\n找到 {result['pagination']['total_count']} 个匹配的会员:")
                print(f"\n{'编号':<14} {'姓名':<10} {'等级':<10} {'余额':<12} {'积分':<8}")
                print("-" * 60)
                for m in members:
                    level = m.get('member_level', '普通会员')[:8]
                    print(f"{m['member_code']:<14} {m['name']:<10} {level:<10} ¥{m['balance']:<10.2f} {m['points']:<8}")
            else:
                print("\n没有找到匹配的会员。")
            pause()
        
        elif choice == 7:
            print_header("会员等级管理")
            
            levels = member_manager.get_member_level_config()
            print(f"\n【会员等级配置】")
            for level in levels:
                print(f"\n  等级名称: {level['level_name']}")
                print(f"  升级条件: 累计消费 ≥ ¥{level['min_consume']:.0f}")
                print(f"  消费折扣: {level['discount_rate'] * 10 if level['discount_rate'] < 1 else '无'}折")
                print(f"  积分倍率: {level['points_multiplier']}倍")
                print(f"  说明: {level['description']}")
            
            print(f"\n{'='*60}")
            print("1. 查看某会员等级详情")
            print("2. 手动调整会员等级")
            print("0. 返回")
            
            sub_choice = get_input("\n请选择: ", input_type=int)
            
            if sub_choice == 1:
                member_code = get_input("请输入会员编号: ")
                member = member_manager.get_member_by_code(member_code)
                if member:
                    level_benefits = member_manager.get_member_level_benefits(member['id'])
                    print_member_level_info(level_benefits)
                else:
                    print("\n✗ 会员不存在。")
            
            elif sub_choice == 2:
                member_code = get_input("请输入会员编号: ")
                member = member_manager.get_member_by_code(member_code)
                if member:
                    print(f"\n当前等级: {member.get('member_level', '普通会员')}")
                    print(f"\n可选等级:")
                    for i, level in enumerate(levels, 1):
                        print(f"  {i}. {level['level_name']}")
                    
                    level_choice = get_input("请选择新等级: ", input_type=int)
                    if 1 <= level_choice <= len(levels):
                        new_level = levels[level_choice - 1]['level_name']
                        result = member_manager.update_member(member['id'], member_level=new_level)
                        if result["success"]:
                            print(f"\n✓ 会员等级已调整为: {new_level}")
                        else:
                            print(f"\n✗ 调整失败: {result['error']}")
                else:
                    print("\n✗ 会员不存在。")
            
            pause()
        
        elif choice == 8:
            print_header("会员统计")
            
            stats = member_manager.get_member_statistics()
            
            print(f"\n【总体统计】")
            print(f"  总会员数: {stats['total_members']}")
            print(f"  活跃会员: {stats['active_members']}")
            print(f"  停用会员: {stats['inactive_members']}")
            print(f"  会员总余额: ¥{stats['total_balance']:.2f}")
            print(f"  会员总积分: {stats['total_points']}")
            
            print(f"\n【等级分布】")
            level_stats = stats['level_statistics']
            for level_name, count in level_stats.items():
                print(f"  {level_name}: {count} 人")
            
            pause()
        
        elif choice == 9:
            print_header("批量操作")
            print_menu([
                "批量停用会员",
                "批量启用会员",
                "按条件批量操作"
            ])
            
            sub_choice = get_input("请选择: ", input_type=int)
            
            if sub_choice in [1, 2]:
                status = "inactive" if sub_choice == 1 else "active"
                action = "停用" if sub_choice == 1 else "启用"
                
                print(f"\n请输入要{action}的会员ID（多个用逗号分隔，如: 1,2,3）")
                ids_input = get_input("会员ID列表: ")
                
                try:
                    member_ids = [int(id.strip()) for id in ids_input.split(",") if id.strip()]
                    if member_ids:
                        confirm = get_input(f"确认{action} {len(member_ids)} 个会员? (y/n): ", required=False)
                        if confirm.lower() == 'y':
                            result = member_manager.batch_update_status(member_ids, status)
                            if result["success"]:
                                print(f"\n✓ 已成功{action} {result['updated_count']} 个会员")
                            else:
                                print(f"\n✗ 操作失败: {result['error']}")
                except ValueError:
                    print("\n✗ 输入格式不正确，请输入数字ID用逗号分隔。")
            
            elif sub_choice == 3:
                print("\n按条件批量操作功能开发中...")
            
            pause()
        
        elif choice == 10:
            print_header("停用/启用会员")
            member_code = get_input("请输入会员编号: ")
            member = member_manager.get_member_by_code(member_code)
            
            if member:
                current_status = "正常" if member['status'] == 'active' else "已停用"
                print(f"\n当前状态: {current_status}")
                
                if member['status'] == 'active':
                    confirm = get_input("确认停用此会员? (y/n): ", required=False)
                    if confirm.lower() == 'y':
                        result = member_manager.deactivate_member(member['id'])
                        if result["success"]:
                            print("\n✓ 会员已停用。")
                else:
                    confirm = get_input("确认启用此会员? (y/n): ", required=False)
                    if confirm.lower() == 'y':
                        result = member_manager.activate_member(member['id'])
                        if result["success"]:
                            print("\n✓ 会员已启用。")
            else:
                print("\n✗ 会员不存在。")
            pause()

def transaction_menu():
    while True:
        print_header("充值消费管理")
        print_menu([
            "会员充值",
            "会员消费",
            "交易记录查询",
            "交易统计"
        ])
        
        choice = get_input("请选择操作: ", input_type=int)
        
        if choice == 0:
            break
        elif choice == 1:
            print_header("会员充值")
            member_code = get_input("请输入会员编号: ")
            member = member_manager.get_member_by_code(member_code)
            
            if member:
                print(f"\n会员信息:")
                print(f"  姓名: {member['name']}")
                print(f"  当前余额: ¥{member['balance']:.2f}")
                print(f"  当前积分: {member['points']}")
                
                amount = get_input("请输入充值金额: ¥", input_type=float)
                description = get_input("备注 (可选): ", required=False) or "会员充值"
                
                result = transaction_manager.recharge(member['id'], amount, description)
                if result["success"]:
                    print(f"\n✓ 充值成功！")
                    print(f"  充值金额: ¥{amount:.2f}")
                    print(f"  新余额: ¥{result['new_balance']:.2f}")
                else:
                    print(f"\n✗ 充值失败: {result['error']}")
            else:
                print("\n✗ 会员不存在。")
            pause()
        
        elif choice == 2:
            print_header("会员消费")
            member_code = get_input("请输入会员编号: ")
            member = member_manager.get_member_by_code(member_code)
            
            if member:
                print(f"\n会员信息:")
                print(f"  姓名: {member['name']}")
                print(f"  当前余额: ¥{member['balance']:.2f}")
                print(f"  当前积分: {member['points']}")
                
                amount = get_input("请输入消费金额: ¥", input_type=float)
                description = get_input("消费项目 (可选): ", required=False) or "会员消费"
                
                use_coupon = get_input("是否使用优惠券? (y/n): ", required=False)
                coupon_id = None
                
                if use_coupon.lower() == 'y':
                    coupons = coupon_manager.get_member_coupons(member['id'], status='active')
                    if coupons:
                        print(f"\n可用优惠券:")
                        for c in coupons:
                            if c['coupon_type'] == 'fixed':
                                discount = f"减{c['discount_amount']}元"
                            else:
                                discount = f"{c['discount_amount']}折"
                            print(f"  ID:{c['coupon_id']} - {c['coupon_code']}: {discount} (有效期至{c['valid_to']})")
                        
                        coupon_id = get_input("请输入要使用的优惠券ID (直接回车不使用): ", required=False, input_type=int)
                    else:
                        print("\n该会员暂无可用优惠券。")
                
                result = transaction_manager.consume(member['id'], amount, description, coupon_id)
                if result["success"]:
                    print(f"\n✓ 消费成功！")
                    print(f"  原始金额: ¥{result['original_amount']:.2f}")
                    print(f"  实付金额: ¥{result['final_amount']:.2f}")
                    print(f"  获得积分: {result['points_earned']}")
                    print(f"  新余额: ¥{result['new_balance']:.2f}")
                    print(f"  新积分: {result['new_points']}")
                else:
                    print(f"\n✗ 消费失败: {result['error']}")
            else:
                print("\n✗ 会员不存在。")
            pause()
        
        elif choice == 3:
            print_header("交易记录查询")
            print_menu(["按会员查询", "全部交易记录", "充值记录", "消费记录"])
            sub_choice = get_input("请选择: ", input_type=int)
            
            if sub_choice == 1:
                member_code = get_input("请输入会员编号: ")
                member = member_manager.get_member_by_code(member_code)
                if member:
                    transactions = transaction_manager.get_transactions_by_member(member['id'], limit=20)
                    if transactions:
                        print(f"\n{member['name']} 的最近20笔交易:")
                        for t in transactions:
                            trans_type = "充值" if t['transaction_type'] == 'recharge' else "消费"
                            print(f"  [{t['transaction_date']}] {trans_type}: ¥{t['amount']:.2f} - {t['description']}")
                    else:
                        print("\n暂无交易记录。")
                else:
                    print("\n✗ 会员不存在。")
            
            elif sub_choice == 2:
                transactions = transaction_manager.get_all_transactions()
                if transactions:
                    print(f"\n共 {len(transactions)} 条交易记录 (最近20条):")
                    for t in transactions[:20]:
                        trans_type = "充值" if t['transaction_type'] == 'recharge' else "消费"
                        print(f"  [{t['transaction_date']}] 会员{t['member_id']} {trans_type}: ¥{t['amount']:.2f}")
                else:
                    print("\n暂无交易记录。")
            
            elif sub_choice == 3:
                transactions = transaction_manager.get_all_transactions(transaction_type='recharge')
                if transactions:
                    print(f"\n充值记录 (最近20条):")
                    for t in transactions[:20]:
                        print(f"  [{t['transaction_date']}] 会员{t['member_id']} 充值: ¥{t['amount']:.2f}")
                else:
                    print("\n暂无充值记录。")
            
            elif sub_choice == 4:
                transactions = transaction_manager.get_all_transactions(transaction_type='consume')
                if transactions:
                    print(f"\n消费记录 (最近20条):")
                    for t in transactions[:20]:
                        print(f"  [{t['transaction_date']}] 会员{t['member_id']} 消费: ¥{t['amount']:.2f} (+{t['points_earned']}积分)")
                else:
                    print("\n暂无消费记录。")
            
            pause()
        
        elif choice == 4:
            print_header("交易统计")
            days = get_input("请输入统计天数 (默认30天): ", required=False, input_type=int) or 30
            end_date = datetime.now()
            start_date = end_date.strftime("%Y-%m-%d")
            
            stats = transaction_manager.get_transaction_statistics(start_date=start_date)
            
            print(f"\n最近 {days} 天交易统计:")
            print(f"  总充值金额: ¥{stats['total_recharge']:.2f}")
            print(f"  充值次数: {stats['recharge_count']}")
            print(f"  总消费金额: ¥{stats['total_consume']:.2f}")
            print(f"  消费次数: {stats['consume_count']}")
            print(f"  总发放积分: {stats['total_points_earned']}")
            pause()

def coupon_menu():
    while True:
        print_header("优惠券管理")
        print_menu([
            "创建优惠券",
            "发放优惠券",
            "查看优惠券列表",
            "查看会员优惠券",
            "使用优惠券"
        ])
        
        choice = get_input("请选择操作: ", input_type=int)
        
        if choice == 0:
            break
        elif choice == 1:
            print_header("创建优惠券")
            print("优惠券类型:")
            print("  1. 固定金额减免")
            print("  2. 折扣券")
            type_choice = get_input("请选择类型: ", input_type=int)
            
            coupon_type = "fixed" if type_choice == 1 else "percentage"
            
            if coupon_type == "fixed":
                discount_amount = get_input("请输入减免金额: ¥", input_type=float)
            else:
                discount_amount = get_input("请输入折扣 (如8.5表示8.5折): ", input_type=float)
            
            minimum_spend = get_input("最低消费金额 (0表示无限制): ¥", required=False, input_type=float) or 0.0
            quantity = get_input("发放数量: ", input_type=int)
            valid_days = get_input("有效天数 (默认30天): ", required=False, input_type=int) or 30
            
            today = datetime.now()
            valid_from = today.strftime("%Y-%m-%d")
            valid_to = (today + timedelta(days=valid_days)).strftime("%Y-%m-%d")
            
            description = get_input("优惠券描述 (可选): ", required=False)
            
            result = coupon_manager.create_coupon(
                coupon_type, discount_amount, valid_from, valid_to,
                minimum_spend, quantity, description
            )
            
            if result["success"]:
                print(f"\n✓ 优惠券创建成功！")
                print(f"  优惠券代码: {result['coupon_code']}")
            else:
                print(f"\n✗ 创建失败: {result['error']}")
            pause()
        
        elif choice == 2:
            print_header("发放优惠券")
            member_code = get_input("请输入会员编号: ")
            member = member_manager.get_member_by_code(member_code)
            
            if member:
                print(f"\n会员: {member['name']} ({member['phone']})")
                
                coupons = coupon_manager.get_all_coupons(status='active')
                if coupons:
                    print(f"\n可发放的优惠券:")
                    for c in coupons:
                        remaining = c['quantity'] - c['issued_count']
                        if c['coupon_type'] == 'fixed':
                            discount = f"减{c['discount_amount']}元"
                        else:
                            discount = f"{c['discount_amount']}折"
                        print(f"  ID:{c['id']} - {c['coupon_code']}: {discount} (剩余{remaining}张)")
                    
                    coupon_id = get_input("请输入要发放的优惠券ID: ", input_type=int)
                    result = coupon_manager.issue_coupon_to_member(member['id'], coupon_id)
                    
                    if result["success"]:
                        print(f"\n✓ 优惠券发放成功！")
                    else:
                        print(f"\n✗ 发放失败: {result['error']}")
                else:
                    print("\n暂无可用优惠券。")
            else:
                print("\n✗ 会员不存在。")
            pause()
        
        elif choice == 3:
            print_header("优惠券列表")
            coupons = coupon_manager.get_all_coupons()
            
            if coupons:
                print(f"\n{'代码':<12} {'类型':<8} {'优惠':<10} {'最低消费':<10} {'剩余':<8} {'状态'}")
                print("-" * 65)
                for c in coupons:
                    type_name = "固定金额" if c['coupon_type'] == 'fixed' else "折扣"
                    if c['coupon_type'] == 'fixed':
                        discount = f"¥{c['discount_amount']}"
                    else:
                        discount = f"{c['discount_amount']}折"
                    remaining = c['quantity'] - c['issued_count']
                    print(f"{c['coupon_code']:<12} {type_name:<8} {discount:<10} ¥{c['minimum_spend']:<9} {remaining:<8} {c['status']}")
            else:
                print("\n暂无优惠券。")
            pause()
        
        elif choice == 4:
            print_header("会员优惠券")
            member_code = get_input("请输入会员编号: ")
            member = member_manager.get_member_by_code(member_code)
            
            if member:
                coupons = coupon_manager.get_member_coupons(member['id'])
                if coupons:
                    print(f"\n{member['name']} 的优惠券:")
                    for c in coupons:
                        if c['coupon_type'] == 'fixed':
                            discount = f"减{c['discount_amount']}元"
                        else:
                            discount = f"{c['discount_amount']}折"
                        status_name = "可用" if c['status'] == 'active' else ("已使用" if c['status'] == 'used' else "已过期")
                        print(f"  {c['coupon_code']}: {discount} (有效期至{c['valid_to']}) - {status_name}")
                else:
                    print("\n该会员暂无优惠券。")
            else:
                print("\n✗ 会员不存在。")
            pause()
        
        elif choice == 5:
            print_header("使用优惠券")
            member_code = get_input("请输入会员编号: ")
            member = member_manager.get_member_by_code(member_code)
            
            if member:
                coupons = coupon_manager.get_member_coupons(member['id'], status='active')
                if coupons:
                    print(f"\n可用优惠券:")
                    for c in coupons:
                        if c['coupon_type'] == 'fixed':
                            discount = f"减{c['discount_amount']}元"
                        else:
                            discount = f"{c['discount_amount']}折"
                        print(f"  ID:{c['coupon_id']} - {c['coupon_code']}: {discount}")
                    
                    coupon_id = get_input("请输入要使用的优惠券ID: ", input_type=int)
                    result = coupon_manager.use_coupon(member['id'], coupon_id)
                    
                    if result["success"]:
                        print(f"\n✓ 优惠券使用成功！")
                    else:
                        print(f"\n✗ 使用失败: {result['error']}")
                else:
                    print("\n该会员暂无可用优惠券。")
            else:
                print("\n✗ 会员不存在。")
            pause()

from datetime import timedelta

def points_menu():
    while True:
        print_header("积分管理")
        print_menu([
            "查询会员积分",
            "积分兑换",
            "赠送积分",
            "积分兑换记录",
            "查看兑换规则"
        ])
        
        choice = get_input("请选择操作: ", input_type=int)
        
        if choice == 0:
            break
        elif choice == 1:
            print_header("查询会员积分")
            member_code = get_input("请输入会员编号: ")
            member = member_manager.get_member_by_code(member_code)
            
            if member:
                print(f"\n会员: {member['name']}")
                print(f"当前积分: {member['points']}")
                print(f"当前余额: ¥{member['balance']:.2f}")
            else:
                print("\n✗ 会员不存在。")
            pause()
        
        elif choice == 2:
            print_header("积分兑换")
            member_code = get_input("请输入会员编号: ")
            member = member_manager.get_member_by_code(member_code)
            
            if member:
                print(f"\n当前积分: {member['points']}")
                print(f"\n可兑换项目:")
                
                rules = points_manager.get_exchange_rules()
                for key, rule in rules.items():
                    print(f"  {key}: {rule['description']} (需要{rule['points']}积分)")
                
                rule_key = get_input("请输入兑换项目代码: ")
                result = points_manager.exchange_points(member['id'], rule_key)
                
                if result["success"]:
                    print(f"\n✓ 兑换成功！")
                    print(f"  兑换项目: {result['exchange_value']}")
                    print(f"  使用积分: {result['points_used']}")
                    print(f"  剩余积分: {result['remaining_points']}")
                else:
                    print(f"\n✗ 兑换失败: {result['error']}")
            else:
                print("\n✗ 会员不存在。")
            pause()
        
        elif choice == 3:
            print_header("赠送积分")
            member_code = get_input("请输入会员编号: ")
            member = member_manager.get_member_by_code(member_code)
            
            if member:
                print(f"\n当前积分: {member['points']}")
                points = get_input("请输入赠送积分数: ", input_type=int)
                description = get_input("赠送原因 (可选): ", required=False) or "积分赠送"
                
                result = points_manager.grant_points(member['id'], points, description)
                if result["success"]:
                    print(f"\n✓ 积分赠送成功！")
                    print(f"  赠送积分: {points}")
                    print(f"  新积分: {result['new_points']}")
                else:
                    print(f"\n✗ 赠送失败: {result['error']}")
            else:
                print("\n✗ 会员不存在。")
            pause()
        
        elif choice == 4:
            print_header("积分兑换记录")
            member_code = get_input("请输入会员编号 (直接回车查看所有): ", required=False)
            
            if member_code:
                member = member_manager.get_member_by_code(member_code)
                if member:
                    exchanges = points_manager.get_member_exchange_history(member['id'])
                    if exchanges:
                        print(f"\n{member['name']} 的兑换记录:")
                        for e in exchanges:
                            print(f"  [{e['exchange_date']}] 兑换类型: {e['exchange_type']}, 使用积分: {e['points_used']}")
                    else:
                        print("\n暂无兑换记录。")
                else:
                    print("\n✗ 会员不存在。")
            else:
                exchanges = points_manager.get_all_exchanges()
                if exchanges:
                    print(f"\n共 {len(exchanges)} 条兑换记录 (最近20条):")
                    for e in exchanges[:20]:
                        print(f"  [{e['exchange_date']}] 会员{e['member_id']}: 兑换类型: {e['exchange_type']}, 使用积分: {e['points_used']}")
                else:
                    print("\n暂无兑换记录。")
            pause()
        
        elif choice == 5:
            print_header("积分兑换规则")
            rules = points_manager.get_exchange_rules()
            print("\n当前积分兑换规则:")
            for key, rule in rules.items():
                print(f"\n  代码: {key}")
                print(f"  描述: {rule['description']}")
                print(f"  所需积分: {rule['points']}")
                print(f"  兑换类型: {rule['type']}")
                print(f"  兑换价值: {rule['value']}")
            pause()

def garment_menu():
    while True:
        print_header("衣物护理记录")
        print_menu([
            "登记衣物",
            "查询衣物记录",
            "更新衣物状态",
            "交付衣物",
            "查看逾期衣物",
            "衣物统计"
        ])
        
        choice = get_input("请选择操作: ", input_type=int)
        
        if choice == 0:
            break
        elif choice == 1:
            print_header("登记衣物")
            member_code = get_input("请输入会员编号: ")
            member = member_manager.get_member_by_code(member_code)
            
            if member:
                print(f"\n会员: {member['name']} ({member['phone']})")
                
                print(f"\n衣物类型: {', '.join(garment_manager.garment_types)}")
                garment_type = get_input("请输入衣物类型: ")
                
                garment_name = get_input("请输入衣物名称: ")
                color = get_input("颜色 (可选): ", required=False)
                fabric = get_input("面料 (可选): ", required=False)
                
                print(f"\n服务类型: {', '.join(garment_manager.service_types.keys())}")
                service_type = get_input("请输入服务类型: ")
                
                service_price = get_input("请输入服务价格: ¥", input_type=float)
                delivery_days = get_input("预计交付天数 (默认3天): ", required=False, input_type=int) or 3
                notes = get_input("备注 (可选): ", required=False)
                
                result = garment_manager.add_garment_record(
                    member['id'], garment_type, garment_name, service_type,
                    service_price, color, fabric, delivery_days, notes
                )
                
                if result["success"]:
                    print(f"\n✓ 衣物登记成功！")
                    print(f"  记录ID: {result['record_id']}")
                    print(f"  预计交付日期: {(datetime.now() + timedelta(days=delivery_days)).strftime('%Y-%m-%d')}")
                else:
                    print(f"\n✗ 登记失败: {result['error']}")
            else:
                print("\n✗ 会员不存在。")
            pause()
        
        elif choice == 2:
            print_header("查询衣物记录")
            print_menu(["按会员查询", "按状态查询", "按记录ID查询"])
            sub_choice = get_input("请选择: ", input_type=int)
            
            if sub_choice == 1:
                member_code = get_input("请输入会员编号: ")
                member = member_manager.get_member_by_code(member_code)
                if member:
                    garments = garment_manager.get_member_garments(member['id'])
                    if garments:
                        print(f"\n{member['name']} 的衣物记录:")
                        for g in garments:
                            print(f"\n  ID: {g['id']}")
                            print(f"  衣物: {g['garment_name']} ({g['garment_type']})")
                            print(f"  服务: {g['service_type']} - ¥{g['service_price']:.2f}")
                            print(f"  状态: {g['status_name']}")
                            print(f"  接收日期: {g['received_date']}")
                            if g['expected_delivery_date']:
                                print(f"  预计交付: {g['expected_delivery_date']}")
                    else:
                        print("\n暂无衣物记录。")
                else:
                    print("\n✗ 会员不存在。")
            
            elif sub_choice == 2:
                print(f"\n状态选项: {', '.join(garment_manager.status_names.values())}")
                status_name = get_input("请输入状态名称: ")
                status_map = {v: k for k, v in garment_manager.status_names.items()}
                status = status_map.get(status_name)
                
                if status:
                    garments = garment_manager.get_garments_by_status(status)
                    if garments:
                        print(f"\n{status_name} 的衣物 ({len(garments)}件):")
                        for g in garments[:20]:
                            print(f"  ID:{g['id']} - {g['member_name']}: {g['garment_name']} (¥{g['service_price']:.2f})")
                    else:
                        print(f"\n暂无{status_name}的衣物。")
                else:
                    print("\n✗ 无效的状态。")
            
            elif sub_choice == 3:
                record_id = get_input("请输入记录ID: ", input_type=int)
                garment = garment_manager.get_garment_record(record_id)
                if garment:
                    print(f"\n衣物详情:")
                    print(f"  ID: {garment['id']}")
                    print(f"  会员: {garment['member_name']} ({garment['member_phone']})")
                    print(f"  衣物: {garment['garment_name']} ({garment['garment_type']})")
                    if garment['color']:
                        print(f"  颜色: {garment['color']}")
                    if garment['fabric']:
                        print(f"  面料: {garment['fabric']}")
                    print(f"  服务: {garment['service_type']} - ¥{garment['service_price']:.2f}")
                    print(f"  状态: {garment['status_name']}")
                    print(f"  接收日期: {garment['received_date']}")
                    if garment['expected_delivery_date']:
                        print(f"  预计交付: {garment['expected_delivery_date']}")
                    if garment['actual_delivery_date']:
                        print(f"  实际交付: {garment['actual_delivery_date']}")
                    if garment['notes']:
                        print(f"  备注: {garment['notes']}")
                else:
                    print("\n✗ 记录不存在。")
            
            pause()
        
        elif choice == 3:
            print_header("更新衣物状态")
            record_id = get_input("请输入记录ID: ", input_type=int)
            garment = garment_manager.get_garment_record(record_id)
            
            if garment:
                print(f"\n当前状态: {garment['status_name']}")
                print(f"\n可选状态:")
                for i, status in enumerate(garment_manager.status_options):
                    print(f"  {i+1}. {garment_manager.status_names[status]}")
                
                status_choice = get_input("请选择新状态: ", input_type=int)
                if 1 <= status_choice <= len(garment_manager.status_options):
                    new_status = garment_manager.status_options[status_choice - 1]
                    notes = get_input("备注 (可选): ", required=False)
                    
                    result = garment_manager.update_garment_status(record_id, new_status, notes)
                    if result["success"]:
                        print(f"\n✓ 状态更新成功！")
                        print(f"  从: {result['old_status']} -> {result['new_status']}")
                    else:
                        print(f"\n✗ 更新失败: {result['error']}")
                else:
                    print("\n✗ 无效的选择。")
            else:
                print("\n✗ 记录不存在。")
            pause()
        
        elif choice == 4:
            print_header("交付衣物")
            record_id = get_input("请输入记录ID: ", input_type=int)
            garment = garment_manager.get_garment_record(record_id)
            
            if garment:
                if garment['status'] == 'delivered':
                    print("\n✗ 该衣物已交付。")
                else:
                    print(f"\n衣物信息:")
                    print(f"  会员: {garment['member_name']}")
                    print(f"  衣物: {garment['garment_name']}")
                    print(f"  服务价格: ¥{garment['service_price']:.2f}")
                    print(f"  当前状态: {garment['status_name']}")
                    
                    member = member_manager.get_member_by_id(garment['member_id'])
                    print(f"  会员余额: ¥{member['balance']:.2f}")
                    
                    use_balance = get_input("是否从会员余额扣款? (y/n): ", required=False)
                    use_balance = use_balance.lower() == 'y' if use_balance else True
                    
                    coupon_id = None
                    if use_balance:
                        use_coupon = get_input("是否使用优惠券? (y/n): ", required=False)
                        if use_coupon.lower() == 'y':
                            coupons = coupon_manager.get_member_coupons(member['id'], status='active')
                            if coupons:
                                print(f"\n可用优惠券:")
                                for c in coupons:
                                    if c['coupon_type'] == 'fixed':
                                        discount = f"减{c['discount_amount']}元"
                                    else:
                                        discount = f"{c['discount_amount']}折"
                                    print(f"  ID:{c['coupon_id']} - {c['coupon_code']}: {discount}")
                                
                                coupon_id = get_input("请输入优惠券ID (直接回车不使用): ", required=False, input_type=int)
                    
                    result = garment_manager.deliver_garment(record_id, use_balance, coupon_id)
                    if result["success"]:
                        print(f"\n✓ 衣物交付成功！")
                        if 'consume_details' in result:
                            cd = result['consume_details']
                            print(f"  原始金额: ¥{cd['original_amount']:.2f}")
                            print(f"  实付金额: ¥{cd['final_amount']:.2f}")
                            print(f"  获得积分: {cd['points_earned']}")
                    else:
                        print(f"\n✗ 交付失败: {result['error']}")
            else:
                print("\n✗ 记录不存在。")
            pause()
        
        elif choice == 5:
            print_header("逾期衣物")
            overdue = garment_manager.get_overdue_garments()
            
            if overdue:
                print(f"\n逾期未交付的衣物 ({len(overdue)}件):")
                for g in overdue:
                    print(f"\n  ID: {g['id']}")
                    print(f"  会员: {g['member_name']} ({g['member_phone']})")
                    print(f"  衣物: {g['garment_name']}")
                    print(f"  预计交付: {g['expected_delivery_date']}")
                    print(f"  当前状态: {g['status_name']}")
            else:
                print("\n暂无逾期衣物。")
            pause()
        
        elif choice == 6:
            print_header("衣物统计")
            days = get_input("请输入统计天数 (默认30天): ", required=False, input_type=int) or 30
            
            start_date = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
            stats = garment_manager.get_statistics(start_date=start_date)
            
            print(f"\n最近 {days} 天统计:")
            print(f"  总衣物数: {stats['total_garments']} 件")
            print(f"  总营收: ¥{stats['total_revenue']:.2f}")
            
            print(f"\n状态分布:")
            for status, data in stats['status_statistics'].items():
                print(f"  {data['name']}: {data['count']} 件 (¥{data['revenue']:.2f})")
            
            if stats['service_statistics']:
                print(f"\n热门服务:")
                for s in stats['service_statistics'][:5]:
                    print(f"  {s['service_type']}: {s['count']} 件 (¥{s['revenue']:.2f})")
            pause()

def birthday_menu():
    while True:
        print_header("生日提醒管理")
        print_menu([
            "查看即将过生日的会员",
            "发送生日提醒",
            "查看提醒记录",
            "创建生日提醒"
        ])
        
        choice = get_input("请选择操作: ", input_type=int)
        
        if choice == 0:
            break
        elif choice == 1:
            print_header("即将过生日的会员")
            days = get_input("查询未来几天 (默认7天): ", required=False, input_type=int) or 7
            
            members = birthday_reminder.check_upcoming_birthdays(days)
            
            if members:
                print(f"\n未来 {days} 天内过生日的会员 ({len(members)}人):")
                for m in members:
                    days_until = m.get('days_until_birthday', 0)
                    if days_until == 0:
                        day_text = "今天"
                    elif days_until == 1:
                        day_text = "明天"
                    else:
                        day_text = f"{days_until}天后"
                    print(f"\n  姓名: {m['name']}")
                    print(f"  手机: {m['phone']}")
                    print(f"  生日: {m['birthday']} ({day_text})")
                    print(f"  余额: ¥{m['balance']:.2f}")
            else:
                print(f"\n未来 {days} 天内没有过生日的会员。")
            pause()
        
        elif choice == 2:
            print_header("发送生日提醒")
            days = get_input("发送未来几天生日提醒 (默认0天即今天): ", required=False, input_type=int) or 0
            
            result = birthday_reminder.send_reminders(days)
            
            print(f"\n发送结果:")
            print(f"  待发送总数: {result['total_count']}")
            print(f"  成功发送: {result['sent_count']}")
            print(f"  发送失败: {result['failed_count']}")
            pause()
        
        elif choice == 3:
            print_header("提醒记录")
            status = get_input("状态筛选 (pending/sent，直接回车查看所有): ", required=False)
            
            reminders = birthday_reminder.get_all_reminders(status if status else None)
            
            if reminders:
                print(f"\n共 {len(reminders)} 条提醒记录:")
                for r in reminders:
                    status_name = "待发送" if r['status'] == 'pending' else "已发送"
                    print(f"\n  ID: {r['id']}")
                    print(f"  会员: {r['member_name']} ({r['member_phone']})")
                    print(f"  提醒日期: {r['reminder_date']}")
                    print(f"  状态: {status_name}")
            else:
                print("\n暂无提醒记录。")
            pause()
        
        elif choice == 4:
            print_header("创建生日提醒")
            member_code = get_input("请输入会员编号: ")
            member = member_manager.get_member_by_code(member_code)
            
            if member:
                if not member['birthday']:
                    print("\n✗ 该会员未设置生日。")
                else:
                    reminder_date = get_input("提醒日期 (YYYY-MM-DD，直接回车使用生日当天): ", required=False)
                    
                    result = birthday_reminder.create_reminder(member['id'], reminder_date)
                    
                    if result["success"]:
                        print(f"\n✓ 提醒创建成功！")
                        print(f"  提醒日期: {result['reminder_date']}")
                    else:
                        print(f"\n✗ 创建失败: {result['error']}")
            else:
                print("\n✗ 会员不存在。")
            pause()

def analytics_menu():
    while True:
        print_header("消费分析报表")
        print_menu([
            "总体概览",
            "销售趋势",
            "会员分析",
            "服务分析",
            "月度对比",
            "生成完整报告"
        ])
        
        choice = get_input("请选择操作: ", input_type=int)
        
        if choice == 0:
            break
        elif choice == 1:
            print_header("总体概览")
            days = get_input("统计天数 (默认30天): ", required=False, input_type=int) or 30
            
            overview = analytics.get_overview(days)
            
            print(f"\n{'='*60}")
            print(f"              总体概览报告")
            print(f"{'='*60}")
            print(f"\n统计周期: {overview['start_date']} 至 {overview['end_date']}")
            
            print(f"\n【财务数据】")
            print(f"  总充值金额: ¥{overview['finance']['total_recharge']:.2f}")
            print(f"  总消费金额: ¥{overview['finance']['total_consume']:.2f}")
            print(f"  充值次数: {overview['finance']['recharge_count']}")
            print(f"  消费次数: {overview['finance']['consume_count']}")
            print(f"  总发放积分: {overview['finance']['total_points_earned']}")
            
            print(f"\n【衣物数据】")
            print(f"  总衣物数: {overview['garments']['total_garments']} 件")
            print(f"  总营收: ¥{overview['garments']['total_revenue']:.2f}")
            
            print(f"\n【会员数据】")
            print(f"  总会员数: {overview['members']['total_members']}")
            print(f"  活跃会员数: {overview['members']['active_members']}")
            print(f"  活跃率: {overview['members']['active_rate']}%")
            pause()
        
        elif choice == 2:
            print_header("销售趋势")
            days = get_input("趋势天数 (默认30天): ", required=False, input_type=int) or 30
            
            trend = analytics.get_sales_trend(days)
            
            print(f"\n销售趋势 ({days}天):")
            print(f"  总充值: ¥{trend['summary']['total_recharge']:.2f}")
            print(f"  总消费: ¥{trend['summary']['total_consume']:.2f}")
            print(f"  日均充值: ¥{trend['summary']['avg_daily_recharge']:.2f}")
            print(f"  日均消费: ¥{trend['summary']['avg_daily_consume']:.2f}")
            
            print(f"\n最近7天数据:")
            for d in trend['daily_trend'][-7:]:
                print(f"  {d['date']}: 充值¥{d['recharge']:.2f}, 消费¥{d['consume']:.2f} ({d['transaction_count']}笔)")
            pause()
        
        elif choice == 3:
            print_header("会员分析")
            member_analysis = analytics.get_member_analysis()
            
            print(f"\n会员分析报告:")
            print(f"  总会员数: {member_analysis['total_members']}")
            print(f"  高价值会员 (累计消费≥500元): {member_analysis['high_value_members']['count']} 人")
            print(f"  休眠会员 (90天未消费): {member_analysis['inactive_members']['count']} 人")
            
            if member_analysis['top_spenders']:
                print(f"\n【消费TOP 10会员】")
                for i, m in enumerate(member_analysis['top_spenders'][:10], 1):
                    print(f"  {i}. {m['name']} ({m['phone']}): 累计消费¥{m['total_consume']:.2f}")
            pause()
        
        elif choice == 4:
            print_header("服务分析")
            days = get_input("统计天数 (默认30天): ", required=False, input_type=int) or 30
            
            service_analysis = analytics.get_service_analysis(days)
            
            print(f"\n服务分析报告 (最近{days}天):")
            print(f"  总服务量: {service_analysis['total_services']} 单")
            print(f"  总营收: ¥{service_analysis['total_revenue']:.2f}")
            
            if service_analysis['service_breakdown']:
                print(f"\n【服务类型分布】")
                for s in service_analysis['service_breakdown']:
                    print(f"\n  服务类型: {s['service_type']}")
                    print(f"    订单数: {s['count']}")
                    print(f"    营收: ¥{s['revenue']:.2f}")
                    print(f"    客单价: ¥{s['avg_price']:.2f}")
                    print(f"    占比: {s['percentage']}%")
            pause()
        
        elif choice == 5:
            print_header("月度对比")
            months = get_input("对比月数 (默认6个月): ", required=False, input_type=int) or 6
            
            monthly = analytics.get_monthly_comparison(months)
            
            print(f"\n月度对比分析 (最近{months}个月):")
            print(f"\n{'月份':<10} {'充值':<12} {'消费':<12} {'净收入':<12}")
            print("-" * 50)
            for m in monthly['monthly_comparison']:
                print(f"{m['month']:<10} ¥{m['total_recharge']:<10.2f} ¥{m['total_consume']:<10.2f} ¥{m['net_income']:<10.2f}")
            pause()
        
        elif choice == 6:
            print_header("生成完整报告")
            days = get_input("报告天数 (默认30天): ", required=False, input_type=int) or 30
            
            overview = analytics.get_overview(days)
            trend = analytics.get_sales_trend(days)
            member_analysis = analytics.get_member_analysis()
            service_analysis = analytics.get_service_analysis(days)
            
            report_file = f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            
            with open(report_file, 'w', encoding='utf-8') as f:
                f.write("=" * 70 + "\n")
                f.write("                    干洗店会员系统运营报告\n")
                f.write("=" * 70 + "\n")
                f.write(f"\n生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"统计周期: 最近 {days} 天\n\n")
                
                f.write("-" * 70 + "\n")
                f.write("一、总体概览\n")
                f.write("-" * 70 + "\n")
                f.write(f"\n1. 财务数据\n")
                f.write(f"   总充值金额: ¥{overview['finance']['total_recharge']:.2f}\n")
                f.write(f"   总消费金额: ¥{overview['finance']['total_consume']:.2f}\n")
                f.write(f"   充值次数: {overview['finance']['recharge_count']}\n")
                f.write(f"   消费次数: {overview['finance']['consume_count']}\n")
                
                f.write(f"\n2. 衣物数据\n")
                f.write(f"   总衣物数: {overview['garments']['total_garments']} 件\n")
                f.write(f"   总营收: ¥{overview['garments']['total_revenue']:.2f}\n")
                
                f.write(f"\n3. 会员数据\n")
                f.write(f"   总会员数: {overview['members']['total_members']}\n")
                f.write(f"   活跃会员数: {overview['members']['active_members']}\n")
                f.write(f"   活跃率: {overview['members']['active_rate']}%\n")
                
                f.write("\n" + "-" * 70 + "\n")
                f.write("二、销售趋势\n")
                f.write("-" * 70 + "\n")
                f.write(f"\n   总充值: ¥{trend['summary']['total_recharge']:.2f}\n")
                f.write(f"   总消费: ¥{trend['summary']['total_consume']:.2f}\n")
                f.write(f"   日均充值: ¥{trend['summary']['avg_daily_recharge']:.2f}\n")
                f.write(f"   日均消费: ¥{trend['summary']['avg_daily_consume']:.2f}\n")
                
                f.write("\n" + "-" * 70 + "\n")
                f.write("三、会员分析\n")
                f.write("-" * 70 + "\n")
                f.write(f"\n   总会员数: {member_analysis['total_members']}\n")
                f.write(f"   高价值会员: {member_analysis['high_value_members']['count']} 人\n")
                f.write(f"   休眠会员: {member_analysis['inactive_members']['count']} 人\n")
                
                f.write("\n" + "-" * 70 + "\n")
                f.write("四、服务分析\n")
                f.write("-" * 70 + "\n")
                f.write(f"\n   总服务量: {service_analysis['total_services']} 单\n")
                f.write(f"   总营收: ¥{service_analysis['total_revenue']:.2f}\n")
                
                if service_analysis['service_breakdown']:
                    f.write(f"\n   服务类型分布:\n")
                    for s in service_analysis['service_breakdown']:
                        f.write(f"   - {s['service_type']}: {s['count']}单, ¥{s['revenue']:.2f}, {s['percentage']}%\n")
                
                f.write("\n" + "=" * 70 + "\n")
                f.write("报告结束\n")
                f.write("=" * 70 + "\n")
            
            print(f"\n✓ 报告已生成: {report_file}")
            pause()

def main_menu():
    while True:
        print_header("干洗店会员管理系统")
        print(f"  当前时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print()
        print_menu([
            "会员管理",
            "充值消费",
            "优惠券管理",
            "积分管理",
            "衣物护理记录",
            "生日提醒",
            "消费分析报表"
        ])
        
        choice = get_input("请选择功能模块 (0退出): ", input_type=int)
        
        if choice == 0:
            print("\n感谢使用干洗店会员管理系统，再见！")
            sys.exit(0)
        elif choice == 1:
            member_management_menu()
        elif choice == 2:
            transaction_menu()
        elif choice == 3:
            coupon_menu()
        elif choice == 4:
            points_menu()
        elif choice == 5:
            garment_menu()
        elif choice == 6:
            birthday_menu()
        elif choice == 7:
            analytics_menu()

def initialize_system():
    print_header("系统初始化")
    print("正在检查系统组件...")
    
    try:
        from upgrade_db import upgrade_database
        result = upgrade_database()
        print("  ✓ 数据库检查完成")
    except Exception as e:
        print(f"  ⚠ 数据库升级警告: {e}")
    
    try:
        from member_manager import member_manager
        stats = member_manager.get_member_statistics()
        print(f"  ✓ 会员管理模块就绪 (总会员: {stats['total_members']})")
    except Exception as e:
        print(f"  ✗ 会员管理模块失败: {e}")
        return False
    
    try:
        from transaction_manager import transaction_manager
        print("  ✓ 交易管理模块就绪")
    except Exception as e:
        print(f"  ✗ 交易管理模块失败: {e}")
        return False
    
    try:
        from coupon_manager import coupon_manager
        print("  ✓ 优惠券管理模块就绪")
    except Exception as e:
        print(f"  ✗ 优惠券管理模块失败: {e}")
        return False
    
    try:
        from points_manager import points_manager
        print("  ✓ 积分管理模块就绪")
    except Exception as e:
        print(f"  ✗ 积分管理模块失败: {e}")
        return False
    
    try:
        from garment_manager import garment_manager
        print("  ✓ 衣物管理模块就绪")
    except Exception as e:
        print(f"  ✗ 衣物管理模块失败: {e}")
        return False
    
    try:
        from birthday_reminder import birthday_reminder
        print("  ✓ 生日提醒模块就绪")
    except Exception as e:
        print(f"  ✗ 生日提醒模块失败: {e}")
        return False
    
    try:
        from analytics import analytics
        print("  ✓ 分析报表模块就绪")
    except Exception as e:
        print(f"  ✗ 分析报表模块失败: {e}")
        return False
    
    print("\n✓ 系统初始化完成！")
    pause()
    return True

def system_info_menu():
    while True:
        print_header("系统信息")
        
        try:
            stats = member_manager.get_member_statistics()
            levels = member_manager.get_member_level_config()
            
            print(f"\n【系统状态】")
            print(f"  当前时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"  数据库: dry_cleaning.db")
            
            print(f"\n【会员统计】")
            print(f"  总会员数: {stats['total_members']}")
            print(f"  活跃会员: {stats['active_members']}")
            print(f"  停用会员: {stats['inactive_members']}")
            print(f"  会员总余额: ¥{stats['total_balance']:.2f}")
            print(f"  会员总积分: {stats['total_points']}")
            
            print(f"\n【会员等级分布】")
            for level_name, count in stats['level_statistics'].items():
                print(f"  {level_name}: {count} 人")
            
            print(f"\n【会员等级配置】")
            for level in levels:
                discount = f"{level['discount_rate'] * 10}折" if level['discount_rate'] < 1 else "无折扣"
                print(f"  {level['level_name']}: 消费≥¥{level['min_consume']:.0f}, {discount}, 积分{level['points_multiplier']}倍")
            
            upcoming = birthday_reminder.check_upcoming_birthdays(7)
            if upcoming:
                print(f"\n【即将过生日的会员 ({len(upcoming)}人)】")
                for m in upcoming[:5]:
                    days_text = "今天" if m['days_until_birthday'] == 0 else f"{m['days_until_birthday']}天后"
                    print(f"  - {m['name']} ({m['phone']}): {days_text}")
            
            overdue = garment_manager.get_overdue_garments()
            if overdue:
                print(f"\n【逾期未取衣物 ({len(overdue)}件)】")
                for g in overdue[:5]:
                    print(f"  - {g['member_name']}: {g['garment_name']} (预计{g['expected_delivery_date']})")
                    
        except Exception as e:
            print(f"\n获取系统信息失败: {e}")
        
        print()
        print_menu(["刷新", "数据库升级检查"])
        
        choice = get_input("请选择 (0返回): ", input_type=int)
        
        if choice == 0:
            break
        elif choice == 1:
            continue
        elif choice == 2:
            print_header("数据库升级检查")
            try:
                from upgrade_db import upgrade_database
                upgrade_database()
            except Exception as e:
                print(f"升级失败: {e}")
            pause()

def main_menu():
    while True:
        print_header("干洗店会员管理系统")
        print(f"  当前时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print()
        print_menu([
            "会员管理",
            "充值消费",
            "优惠券管理",
            "积分管理",
            "衣物护理记录",
            "生日提醒",
            "消费分析报表",
            "系统信息"
        ])
        
        try:
            choice = get_input("请选择功能模块 (0退出): ", input_type=int)
            
            if choice == 0:
                print("\n感谢使用干洗店会员管理系统，再见！")
                sys.exit(0)
            elif choice == 1:
                member_management_menu()
            elif choice == 2:
                transaction_menu()
            elif choice == 3:
                coupon_menu()
            elif choice == 4:
                points_menu()
            elif choice == 5:
                garment_menu()
            elif choice == 6:
                birthday_menu()
            elif choice == 7:
                analytics_menu()
            elif choice == 8:
                system_info_menu()
            else:
                print("\n无效的选择，请重新输入。")
                pause()
        except Exception as e:
            print(f"\n发生错误: {e}")
            import traceback
            traceback.print_exc()
            pause()

if __name__ == "__main__":
    try:
        if not initialize_system():
            print("\n系统初始化失败，无法启动。")
            sys.exit(1)
        
        main_menu()
    except KeyboardInterrupt:
        print("\n\n程序已退出。")
    except Exception as e:
        print(f"\n发生未知错误: {e}")
        import traceback
        traceback.print_exc()
        input("按回车键退出...")
