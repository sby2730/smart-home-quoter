"""
户型模板和房间数量估算
根据面积自动推断房间数量
"""

ROOM_TEMPLATES = {
    "50㎡以下": {
        "客厅": 1,
        "卧室": 1,
        "餐厅": 1,
        "厨房": 1,
        "卫生间": 1,
        "阳台": 1,
        "玄关": 1,
        "书房": 0,
    },
    "50-70㎡": {
        "客厅": 1,
        "卧室": 1,
        "餐厅": 1,
        "厨房": 1,
        "卫生间": 1,
        "阳台": 1,
        "玄关": 1,
        "书房": 0,
    },
    "70-90㎡": {
        "客厅": 1,
        "卧室": 2,
        "餐厅": 1,
        "厨房": 1,
        "卫生间": 1,
        "阳台": 1,
        "玄关": 1,
        "书房": 0,
    },
    "90-120㎡": {
        "客厅": 1,
        "卧室": 3,
        "餐厅": 1,
        "厨房": 1,
        "卫生间": 2,
        "阳台": 1,
        "玄关": 1,
        "书房": 0,
    },
    "120-150㎡": {
        "客厅": 1,
        "卧室": 3,
        "餐厅": 1,
        "厨房": 1,
        "卫生间": 2,
        "阳台": 2,
        "玄关": 1,
        "书房": 1,
    },
    "150-200㎡": {
        "客厅": 1,
        "卧室": 4,
        "餐厅": 1,
        "厨房": 1,
        "卫生间": 2,
        "阳台": 2,
        "玄关": 1,
        "书房": 1,
    },
    "200㎡以上(大平层/别墅)": {
        "客厅": 1,
        "卧室": 5,
        "餐厅": 1,
        "厨房": 1,
        "卫生间": 3,
        "阳台": 2,
        "玄关": 1,
        "书房": 1,
    },
}

AREA_OPTIONS = list(ROOM_TEMPLATES.keys())


def get_rooms_by_area(area_option: str) -> dict:
    """根据面积选项获取房间配置"""
    return ROOM_TEMPLATES.get(area_option, ROOM_TEMPLATES["90-120㎡"])


def estimate_installation(room_config: dict, module_name: str, module_rules: dict) -> list:
    """
    根据房间配置和功能模块规则，估算需要安装的产品数量
    返回列表：[{room_type, product_type, quantity}, ...]
    """
    if module_name not in module_rules:
        return []

    rules = module_rules[module_name]
    installations = []

    for room_type, count in room_config.items():
        if count == 0 or room_type not in rules:
            continue
        for product_type, qty_per_room in rules[room_type].items():
            total_qty = qty_per_room * count
            if total_qty > 0:
                installations.append({
                    "room_type": room_type,
                    "product_type": product_type,
                    "quantity": total_qty,
                })

    return installations
