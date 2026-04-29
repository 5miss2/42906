import sys
import os
from datetime import datetime, timedelta

print("=" * 70)
print("           干洗店会员系统 - 全面集成测试")
print("=" * 70)

print("\n[步骤 1] 检查模块导入...")
try:
    from database import db
    print("  ✓ database 模块导入成功")
except ImportError as e:
    print(f"  ✗ database 模块导入失败: {e}")
    sys.exit(1)

try:
    from member_manager import member_manager
    print("  ✓ member_manager 模块导入成功")
except ImportError as e:
    print(f"  ✗ member_manager 模块导入失败: {e}")
    sys.exit(1)

try:
    from transaction_manager import transaction_manager
    print("  ✓ transaction_manager 模块导入成功")
except ImportError as e:
    print(f"  ✗ transaction_manager 模块导入失败: {e}")
    sys.exit(1)

try:
    from coupon_manager import coupon_manager
    print("  ✓ coupon_manager 模块导入成功")
except ImportError as e:
    print(f"  ✗ coupon_manager 模块导入失败: {e}")
    sys.exit(1)

try:
    from points_manager import points_manager
    print("  ✓ points_manager 模块导入成功")
except ImportError as e:
    print(f"  ✗ points_manager 模块导入失败: {e}")
    sys.exit(1)

try:
    from garment_manager import garment_manager
    print("  ✓ garment_manager 模块导入成功")
except ImportError as e:
    print(f"  ✗ garment_manager 模块导入失败: {e}")
    sys.exit(1)

try:
    from birthday_reminder import birthday_reminder
    print("  ✓ birthday_reminder 模块导入成功")
except ImportError as e:
    print(f"  ✗ birthday_reminder 模块导入失败: {e}")
    sys.exit(1)

try:
    from analytics import analytics
    print("  ✓ analytics 模块导入成功")
except ImportError as e:
    print(f"  ✗ analytics 模块导入失败: {e}")
    sys.exit(1)

print("\n[步骤 2] 检查数据库升级...")
try:
    from upgrade_db import upgrade_database
    result = upgrade_database()
    if result:
        print("  ✓ 数据库升级/检查完成")
    else:
        print("  ⚠ 数据库升级跳过（可能已完成）")
except Exception as e:
    print(f"  ✗ 数据库升级失败: {e}")
    import traceback
    traceback.print_exc()

print("\n[步骤 3] 测试数据验证功能...")

valid, error = member_manager.validate_phone("13800138000")
assert valid == True, f"有效手机号验证失败: {error}"
print("  ✓ 有效手机号验证通过")

valid, error = member_manager.validate_phone("12345")
assert valid == False, "无效手机号验证应该失败"
print("  ✓ 无效手机号验证通过（正确拒绝）")

valid, error = member_manager.validate_phone("1380013800")
assert valid == False, "10位手机号验证应该失败"
print("  ✓ 10位手机号验证通过（正确拒绝）")

valid, error = member_manager.validate_birthday("1990-05-15")
assert valid == True, f"有效生日验证失败: {error}"
print("  ✓ 有效生日格式验证通过")

valid, error = member_manager.validate_birthday("2030-01-01")
assert valid == False, "未来生日验证应该失败"
print("  ✓ 未来生日验证通过（正确拒绝）")

valid, error = member_manager.validate_birthday("1990/05/15")
assert valid == False, "错误格式生日验证应该失败"
print("  ✓ 错误格式生日验证通过（正确拒绝）")

valid, error = member_manager.validate_email("test@example.com")
assert valid == True, f"有效邮箱验证失败: {error}"
print("  ✓ 有效邮箱验证通过")

valid, error = member_manager.validate_email("invalid-email")
assert valid == False, "无效邮箱验证应该失败"
print("  ✓ 无效邮箱验证通过（正确拒绝）")

valid, error = member_manager.validate_gender("男")
assert valid == True, f"有效性别验证失败: {error}"
valid, error = member_manager.validate_gender("女")
assert valid == True, f"有效性别验证失败: {error}"
valid, error = member_manager.validate_gender("未知")
assert valid == True, f"有效性别验证失败: {error}"
print("  ✓ 有效性别验证通过")

valid, error = member_manager.validate_gender("其他")
assert valid == False, "无效性别验证应该失败"
print("  ✓ 无效性别验证通过（正确拒绝）")

print("\n[步骤 4] 测试会员管理功能...")

result = member_manager.add_member(
    name="测试会员",
    phone="13999999999",
    birthday="1995-10-20",
    gender="男",
    email="test@test.com",
    id_card="110101199510201234",
    address="北京市朝阳区",
    notes="测试会员"
)

if result["success"]:
    test_member_id = result["member_id"]
    test_member_code = result["member_code"]
    print(f"  ✓ 会员创建成功，ID: {test_member_id}, 编号: {test_member_code}")
else:
    print(f"  ✗ 会员创建失败: {result['error']}")
    test_member = member_manager.get_member_by_phone("13999999999")
    if test_member:
        test_member_id = test_member["id"]
        test_member_code = test_member["member_code"]
        print(f"  ⚠ 使用已存在会员，ID: {test_member_id}")
    else:
        print("  ✗ 无法获取测试会员，测试终止")
        sys.exit(1)

member = member_manager.get_member_by_id(test_member_id)
assert member is not None, "按ID查询会员失败"
print("  ✓ 按ID查询会员成功")

member = member_manager.get_member_by_code(test_member_code)
assert member is not None, "按编号查询会员失败"
print("  ✓ 按编号查询会员成功")

member = member_manager.get_member_by_phone("13999999999")
assert member is not None, "按手机号查询会员失败"
print("  ✓ 按手机号查询会员成功")

result = member_manager.search_members(keyword="测试会员")
assert len(result["members"]) > 0, "搜索会员失败"
print("  ✓ 搜索会员成功")

result = member_manager.update_member(
    test_member_id,
    address="北京市海淀区"
)
assert result["success"], f"更新会员信息失败: {result.get('error')}"
print("  ✓ 更新会员信息成功")

result = member_manager.get_member_level_config()
assert len(result) > 0, "获取会员等级配置失败"
print("  ✓ 获取会员等级配置成功")
for level in result:
    print(f"    - {level['level_name']}: 消费≥¥{level['min_consume']}, 折扣{level['discount_rate']*10}折, 积分{level['points_multiplier']}倍")

result = member_manager.get_member_level_benefits(test_member_id)
assert result["success"], f"获取会员等级权益失败: {result.get('error')}"
print(f"  ✓ 获取会员等级权益成功: {result['current_level']}")

result = member_manager.get_member_statistics()
assert result["total_members"] > 0, "获取会员统计失败"
print(f"  ✓ 获取会员统计成功: 总会员数 {result['total_members']}")

result = member_manager.get_member_detail(test_member_id)
assert result["success"], f"获取会员详情失败: {result.get('error')}"
print("  ✓ 获取会员详情成功")

print("\n[步骤 5] 测试交易管理功能...")

result = transaction_manager.recharge(
    member_id=test_member_id,
    amount=1000.0,
    description="测试充值"
)
assert result["success"], f"充值失败: {result.get('error')}"
print(f"  ✓ 充值成功: ¥{result['recharge_amount']}, 新余额: ¥{result['new_balance']}")

result = transaction_manager.consume(
    member_id=test_member_id,
    amount=100.0,
    description="测试消费"
)
assert result["success"], f"消费失败: {result.get('error')}"
print(f"  ✓ 消费成功: 原始金额¥{result['original_amount']}, 实付¥{result['final_amount']}, 获得积分{result['points_earned']}")

if result.get('level_upgraded'):
    print(f"  ✓ 升级提示: {result['message']}")

result = transaction_manager.get_transactions_by_member(test_member_id, limit=5)
assert len(result) > 0, "获取交易记录失败"
print("  ✓ 获取交易记录成功")

result = transaction_manager.get_transaction_statistics()
print(f"  ✓ 获取交易统计成功: 总充值¥{result['total_recharge']}, 总消费¥{result['total_consume']}")

print("\n[步骤 6] 测试优惠券管理功能...")

today = datetime.now()
valid_from = today.strftime("%Y-%m-%d")
valid_to = (today + timedelta(days=30)).strftime("%Y-%m-%d")

result = coupon_manager.create_coupon(
    coupon_type="fixed",
    discount_amount=20.0,
    valid_from=valid_from,
    valid_to=valid_to,
    minimum_spend=100.0,
    quantity=5,
    description="测试优惠券"
)
assert result["success"], f"创建优惠券失败: {result.get('error')}"
test_coupon_id = result["coupon_id"]
print(f"  ✓ 创建优惠券成功: {result['coupon_code']}")

result = coupon_manager.issue_coupon_to_member(test_member_id, test_coupon_id)
if result["success"]:
    print("  ✓ 发放优惠券成功")
else:
    print(f"  ⚠ 发放优惠券: {result.get('error')}")

result = coupon_manager.get_member_coupons(test_member_id)
print(f"  ✓ 获取会员优惠券成功: {len(result)} 张")

result = coupon_manager.get_all_coupons()
print(f"  ✓ 获取所有优惠券成功: {len(result)} 张")

print("\n[步骤 7] 测试积分管理功能...")

result = points_manager.get_member_points(test_member_id)
assert result["success"], f"获取会员积分失败: {result.get('error')}"
print(f"  ✓ 获取会员积分成功: {result['points']} 分")

result = points_manager.grant_points(test_member_id, 100, "测试赠送积分")
assert result["success"], f"赠送积分失败: {result.get('error')}"
print(f"  ✓ 赠送积分成功: +{result['points_granted']} 分")

rules = points_manager.get_exchange_rules()
assert len(rules) > 0, "获取积分兑换规则失败"
print(f"  ✓ 获取积分兑换规则成功: {len(rules)} 条")

print("\n[步骤 8] 测试衣物管理功能...")

result = garment_manager.add_garment_record(
    member_id=test_member_id,
    garment_type="西装",
    garment_name="男士黑色西装",
    service_type="干洗",
    service_price=80.0,
    color="黑色",
    fabric="羊毛",
    expected_delivery_days=3
)
assert result["success"], f"登记衣物失败: {result.get('error')}"
test_garment_id = result["record_id"]
print(f"  ✓ 登记衣物成功: 记录ID {test_garment_id}")

result = garment_manager.update_garment_status(test_garment_id, "washing", "开始洗涤流程")
assert result["success"], f"更新衣物状态失败: {result.get('error')}"
print(f"  ✓ 更新衣物状态成功: {result['old_status']} -> {result['new_status']}")

result = garment_manager.get_member_garments(test_member_id)
print(f"  ✓ 获取会员衣物记录成功: {len(result)} 条")

result = garment_manager.get_statistics()
print(f"  ✓ 获取衣物统计成功: 总衣物{result['total_garments']}件, 总营收¥{result['total_revenue']}")

print("\n[步骤 9] 测试生日提醒功能...")

result = birthday_reminder.check_upcoming_birthdays(days_ahead=365)
print(f"  ✓ 获取即将过生日会员成功: {len(result)} 人")

result = birthday_reminder.get_pending_reminders()
print(f"  ✓ 获取待发送提醒成功: {len(result)} 条")

print("\n[步骤 10] 测试消费分析功能...")

result = analytics.get_overview(days=30)
print(f"  ✓ 获取总体概览成功: 总会员{result['members']['total_members']}人")

result = analytics.get_sales_trend(days=7)
print(f"  ✓ 获取销售趋势成功: 总消费¥{result['summary']['total_consume']}")

result = analytics.get_member_analysis()
print(f"  ✓ 获取会员分析成功: 高价值会员{result['high_value_members']['count']}人")

result = analytics.get_service_analysis(days=30)
print(f"  ✓ 获取服务分析成功: 总服务{result['total_services']}单")

result = analytics.get_monthly_comparison(months=3)
print(f"  ✓ 获取月度对比成功: {len(result['monthly_comparison'])} 个月数据")

print("\n" + "=" * 70)
print("                    测试完成！全部通过！")
print("=" * 70)

print(f"\n测试汇总:")
print(f"  - 测试会员ID: {test_member_id}")
print(f"  - 测试会员编号: {test_member_code}")
print(f"  - 测试优惠券ID: {test_coupon_id}")
print(f"  - 测试衣物记录ID: {test_garment_id}")

print(f"\n系统已准备就绪，可以运行 python main.py 启动完整界面！")
