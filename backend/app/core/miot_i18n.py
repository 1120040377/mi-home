"""MIoT Spec English-to-Chinese translation dictionary.

Covers common service names, property names, action names, and enum values
from miot-spec.org. Used by spec_manager to provide Chinese labels in the UI.
"""

# Service descriptions
SERVICES: dict[str, str] = {
    "Device Information": "设备信息",
    "Air Conditioner": "空调",
    "Fan Control": "风扇控制",
    "Fan": "风扇",
    "Light": "灯光",
    "Curtain": "窗帘",
    "Robot Cleaner": "扫地机器人",
    "Battery": "电池",
    "Alarm": "闹钟",
    "Environment": "环境",
    "Indicator Light": "指示灯",
    "Filter": "滤芯",
    "Main Cleaning Brush": "主刷",
    "Side Cleaning Brush": "边刷",
    "Dryer": "烘干",
    "Heater": "加热器",
    "Identify": "识别",
    "Light Extension Feature": "灯光扩展",
}

# Property descriptions
PROPERTIES: dict[str, str] = {
    # Common
    "Switch Status": "开关",
    "Status": "状态",
    "Mode": "模式",
    "Device Fault": "设备故障",
    "Device Manufacturer": "制造商",
    "Device Model": "设备型号",
    "Device ID": "设备 ID",
    "Device Name": "设备名称",
    "Device Serial Number": "序列号",
    "Serial Number": "序列号",
    "Current Firmware Version": "固件版本",
    # Temperature & Humidity
    "Temperature": "温度",
    "Target Temperature": "目标温度",
    "Relative Humidity": "相对湿度",
    "Target Humidity": "目标湿度",
    # Light
    "Brightness": "亮度",
    "Color": "颜色",
    "Color Temperature": "色温",
    # Fan / AC
    "Fan Level": "风速",
    "Horizontal Swing": "水平摆风",
    "Vertical Swing": "垂直摆风",
    "Vertical Swing Included Angle": "垂直摆风角度",
    # Curtain
    "Motor Control": "电机控制",
    "Motor Reverse": "电机反转",
    "Current Position": "当前位置",
    "Target Position": "目标位置",
    "Wake Up Mode": "唤醒模式",
    # Robot Cleaner
    "Battery Level": "电池电量",
    "Charging State": "充电状态",
    "Brush Left Time": "刷子剩余时间",
    "Brush Life Level": "刷子寿命",
    "Filter Left Time": "滤芯剩余时间",
    "Filter Life Level": "滤芯寿命",
    "Room IDs": "房间 ID",
    "Sleep Mode": "睡眠模式",
    # Misc
    "Indicator Light": "指示灯",
    "Flex Switch": "柔性开关",
}

# Enum value descriptions
ENUMS: dict[str, str] = {
    # On/Off
    "On": "开",
    "Off": "关",
    "Toggle": "切换",
    "Enable": "启用",
    "Disable": "禁用",
    # Motor
    "Pause": "暂停",
    "Open": "打开",
    "Close": "关闭",
    "Auto": "自动",
    "Forward": "正转",
    "Reverse": "反转",
    # Status
    "Stop": "停止",
    "Opening": "打开中",
    "Closing": "关闭中",
    "Idle": "空闲",
    "Paused": "已暂停",
    "Error": "错误",
    "Pairing": "配对中",
    # AC Mode
    "Cool": "制冷",
    "Heat": "制热",
    "Dry": "除湿",
    "ECO": "节能",
    # Fan
    "Silent": "静音",
    "Low": "低",
    "Medium": "中",
    "High": "高",
    "Strong": "强",
    "Full Speed": "全速",
    "Soft Wind": "柔风",
    "Surround The Wind": "环绕风",
    "Slow": "慢",
    "Slowest": "最慢",
    "Fast": "快",
    "Fastest": "最快",
    # Charging
    "Charging": "充电中",
    "Not Charging": "未充电",
    # Curtain limit
    "ClearPoint": "清除限位",
    "SetPointOpen": "设定开限位",
    "SetPointClose": "设定关限位",
    # Robot
    "Sweeping": "清扫中",
    "Mopping": "拖地中",
    "Go Charging": "回充",
    "Start Sweep": "开始清扫",
    "Start Room Sweep": "开始分区清扫",
    "Start Charge": "开始充电",
    "Stop Sweeping": "停止清扫",
    # Fault
    "No Faults": "无故障",
    "No Failure": "无故障",
    "None": "无",
    "Failed": "失败",
    "Succeed": "成功",
    "Exist": "存在",
    "Exited": "已退出",
    "Enter": "进入",
    "Exit": "退出",
    # Light
    "Day": "日间",
    "Night": "夜间",
    "High Light": "高亮",
    "Middle Light": "中亮",
    # AC swing
    "Top Rating": "最上",
    "Middle Top": "中上",
    "Middle Down": "中下",
    "Lower Rating": "最下",
    "Freeze Top": "上固定",
    "Freeze Down": "下固定",
    "Rating Left": "最左",
    # Levels
    "Level1": "1 档",
    "Level2": "2 档",
    "Level3": "3 档",
    "Level4": "4 档",
    "Level5": "5 档",
    "Level6": "6 档",
    "Level7": "7 档",
    "Level8": "8 档",
    # Clean
    "Default": "默认",
    "Basic": "基础",
    "enhance": "增强",
    "clean": "清洁",
}

# Action descriptions
ACTIONS: dict[str, str] = {
    "Identify": "识别设备",
    "Start Sweep": "开始清扫",
    "Stop Sweeping": "停止清扫",
    "Start Room Sweep": "开始分区清扫",
    "Start Charge": "开始充电",
    "Go Charging": "回充",
    "Reset Brush Life": "重置刷子寿命",
    "Reset Filter Life": "重置滤芯寿命",
    "Adjust brightness": "调节亮度",
}

# kebab-case service/property names (vendor-specific extensions)
KEBAB: dict[str, str] = {
    "curtain-cfg": "窗帘配置",
    "curtain-manual": "手动控制",
    "set-limit-point": "设置限位",
    "limit-point-num": "限位点数",
    "curtain-range-flag": "窗帘范围标志",
    "break-point-restart": "断点续传",
    "remote-cfg": "遥控器配置",
    "remote-pair": "遥控器配对",
    "remote-pair-status": "配对状态",
    "remote-delete": "删除遥控器",
    "remote-identify": "遥控器识别",
    "remote-list": "遥控器列表",
    "remote-state": "遥控器状态",
    "remote-button": "遥控按键",
    "remote-button-click": "遥控按键点击",
    "sleep-diy": "自定义睡眠",
    "run-dark-sleep": "暗夜模式",
    "fan-percent": "风扇百分比",
    "motor-speed": "电机转速",
    "light-off-time-range": "关灯时间范围",
    "lightactivated-level": "光感等级",
    "humidity-range": "湿度范围",
    "adjust-value": "调节值",
    "timer-clean": "定时清扫",
    "clean-process": "清洁进度",
    "clean-rags-tip": "清洁抹布提醒",
    "keep-sweeper-time": "保持清扫时间",
    "other-control": "其他控制",
    "off-flag": "关闭标志",
    "single-smart-scene": "智能场景",
    "en-night-tip-light": "夜间提示灯",
    "mosquito-repellent": "驱蚊",
    "mosquito-life": "驱蚊片寿命",
    "mosquito-life-rest": "驱蚊片剩余",
    "maintenance": "维护",
    "aging-test": "老化测试",
    "aging-progress": "老化进度",
    "electricity": "用电量",
    "run-time": "运行时间",
    "running-duration": "运行时长",
    "time-count": "计时",
    "timer": "定时器",
    "faults": "故障",
    "fault-value": "故障值",
    "examine": "检测",
    "error": "错误",
    "result-code": "结果代码",
    "version": "版本",
    "machine-state": "设备状态",
    "robot-time": "机器人时间",
    "room-size": "房间大小",
    "total-battery": "总电量",
    "flag-bit": "标志位",
    "carpet-press": "地毯增压",
    "auto-cooling": "自动制冷",
    "auto-dry": "自动干燥",
    "automatic-heating": "自动加热",
    "real-heater-switch": "辅热开关",
    "compressor-frequency": "压缩机频率",
    "indoor-fan-speed": "室内风速",
    "indoor-pipe-temp": "室内管温",
    "outdoor-temp": "室外温度",
    "outdoor-pipe-temp": "室外管温",
    "outdoor-exhaust-temp": "室外排气温度",
    "outdoor-fan-lever": "室外风机档位",
    "outdoor-mach-current": "室外机电流",
    "outdoor-mach-voltage": "室外机电压",
    "expansion-valve": "膨胀阀",
    "fourway-valve-switch": "四通阀",
    "dew-point-temper": "露点温度",
    "secondpart-of-hswing": "水平摆风分段",
    "air-fresh-fan-speed": "新风风速",
    "tp-and-humidity": "温湿度",
    "serial-number": "序列号",
    "delete-timer": "删除定时",
    "longitude-latitude": "经纬度",
}

# Units
UNITS: dict[str, str] = {
    "percentage": "百分比",
    "celsius": "摄氏度",
    "kelvin": "开尔文",
    "seconds": "秒",
    "minutes": "分钟",
    "hours": "小时",
    "days": "天",
    "lux": "勒克斯",
    "watt": "瓦",
    "none": "",
}


def translate(text: str) -> str:
    """Translate a MIoT spec description to Chinese.

    Checks all dictionaries in priority order. Returns original text if no
    translation is found.
    """
    if not text:
        return text
    # Check all dicts
    for d in (SERVICES, PROPERTIES, ACTIONS, ENUMS, KEBAB):
        if text in d:
            return d[text]
    return text


def translate_unit(unit: str) -> str:
    """Translate a MIoT unit string to Chinese."""
    return UNITS.get(unit, unit)
