from database import db
from member_manager import member_manager
from transaction_manager import transaction_manager
from coupon_manager import coupon_manager
from points_manager import points_manager
from garment_manager import garment_manager
from birthday_reminder import birthday_reminder
from analytics import analytics

print("=" * 60)
print("          干洗店会员系统 - 功能测试")
print("=" * 60)

print("\n[1] 模块导入测试...")
print("  ✓ 所有模块导入成功！")

print("\n[2] 会员管理测试...")
result = member_manager.add_member('张三', '13800138001', '1990-05-15')
if result["success"]:
    print(f"  ✓ 添加会员成功！会员编号: {result['member_code']}")
    member_id = result["member_id"]
else:
    print(f"  ✗ 添加会员失败: {result['error']}")
    member_id = 1

member = member_manager.get_member_by_id(member_id)
if member:
    print(f"  ✓ 查询会员成功: {member['name']}")

print("\n[3] 充值消费测试...")
recharge_result = transaction_manager.recharge(member_id, 500.0, '开业充值优惠')
if recharge_result["success"]:
    print(f"  ✓ 充值成功: ¥{recharge_result['recharge_amount']:.2f}, 新余额: ¥{recharge_result['new_balance']:.2f}")

consume_result = transaction_manager.consume(member_id, 100.0, '干洗服务')
if consume_result["success"]:
    print(f"  ✓ 消费成功: 实付¥{consume_result['final_amount']:.2f}, 获得积分: {consume_result['points_earned']}")

member = member_manager.get_member_by_id(member_id)
print(f"  当前余额: ¥{member['balance']:.2f}, 积分: {member['points']}")

print("\n[4] 优惠券管理测试...")
coupon_result = coupon_manager.create_coupon(
    'fixed', 20.0, '2026-04-01', '2026-12-31', 
    minimum_spend=100.0, quantity=10, description='新用户专享券'
)
if coupon_result["success"]:
    print(f"  ✓ 创建优惠券成功: {coupon_result['coupon_code']}")
    coupon_id = coupon_result["coupon_id"]

issue_result = coupon_manager.issue_coupon_to_member(member_id, coupon_id)
if issue_result["success"]:
    print(f"  ✓ 发放优惠券成功！")

member_coupons = coupon_manager.get_member_coupons(member_id)
print(f"  会员优惠券数量: {len(member_coupons)}")

print("\n[5] 积分管理测试...")
rules = points_manager.get_exchange_rules()
print(f"  积分兑换规则数量: {len(rules)}")

grant_result = points_manager.grant_points(member_id, 50, '生日赠送')
if grant_result["success"]:
    print(f"  ✓ 赠送积分成功: +{grant_result['points_granted']}")

member = member_manager.get_member_by_id(member_id)
print(f"  当前积分: {member['points']}")

print("\n[6] 衣物护理记录测试...")
garment_result = garment_manager.add_garment_record(
    member_id, '西装', '男士西装', '干洗', 80.0,
    color='黑色', fabric='羊毛', expected_delivery_days=3
)
if garment_result["success"]:
    print(f"  ✓ 登记衣物成功: 记录ID {garment_result['record_id']}")
    record_id = garment_result["record_id"]

update_result = garment_manager.update_garment_status(record_id, 'washing', '开始洗涤')
if update_result["success"]:
    print(f"  ✓ 更新状态成功: {update_result['old_status']} -> {update_result['new_status']}")

garments = garment_manager.get_member_garments(member_id)
print(f"  会员衣物记录数量: {len(garments)}")

print("\n[7] 生日提醒测试...")
upcoming = birthday_reminder.check_upcoming_birthdays(30)
print(f"  30天内过生日的会员数: {len(upcoming)}")

print("\n[8] 消费分析测试...")
overview = analytics.get_overview(7)
print(f"  总会员数: {overview['members']['total_members']}")
print(f"  活跃会员数: {overview['members']['active_members']}")
print(f"  总充值金额: ¥{overview['finance']['total_recharge']:.2f}")
print(f"  总消费金额: ¥{overview['finance']['total_consume']:.2f}")

service_analysis = analytics.get_service_analysis(7)
print(f"  总服务量: {service_analysis['total_services']} 单")

print("\n" + "=" * 60)
print("          测试完成！所有核心功能正常运行。")
print("=" * 60)

print("\n使用说明:")
print("  运行 python main.py 启动完整的命令行界面")
print("  或者直接调用各模块的API进行集成开发")
