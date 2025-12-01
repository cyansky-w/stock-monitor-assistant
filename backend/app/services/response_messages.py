"""API响应消息管理（中文）"""

MESSAGES = {
    # 认证相关
    "AUTH": {
        "REGISTER_SUCCESS": "注册成功",
        "REGISTER_FAILED": "注册失败",
        "EMAIL_ALREADY_EXISTS": "该邮箱已被注册",
        "LOGIN_SUCCESS": "登录成功",
        "LOGIN_FAILED": "用户名或密码错误",
        "LOGOUT_SUCCESS": "登出成功",
        "TOKEN_INVALID": "Token无效或已过期",
        "TOKEN_EXPIRED": "Token已过期，请重新登录",
        "UNAUTHORIZED": "未授权，请先登录",
        "PASSWORD_TOO_SHORT": "密码长度至少6位",
        "EMAIL_INVALID": "邮箱格式不正确",
    },
    
    # 用户相关
    "USER": {
        "NOT_FOUND": "用户不存在",
        "UPDATE_SUCCESS": "更新成功",
        "UPDATE_FAILED": "更新失败",
        "DELETE_SUCCESS": "删除成功",
    },
    
    # 自选股相关
    "WATCHLIST": {
        "ADD_SUCCESS": "添加自选股成功",
        "ADD_FAILED": "添加自选股失败",
        "ALREADY_EXISTS": "该股票已在自选列表中",
        "DELETE_SUCCESS": "删除自选股成功",
        "DELETE_FAILED": "删除自选股失败",
        "NOT_FOUND": "自选股不存在",
        "UPDATE_SUCCESS": "更新自选股成功",
    },
    
    # 预警相关
    "ALERT": {
        "CREATE_SUCCESS": "创建预警规则成功",
        "CREATE_FAILED": "创建预警规则失败",
        "UPDATE_SUCCESS": "更新预警规则成功",
        "DELETE_SUCCESS": "删除预警规则成功",
        "NOT_FOUND": "预警规则不存在",
        "TRIGGER": "预警触发",
    },
    
    # AI相关
    "AI": {
        "ANALYSIS_SUCCESS": "分析完成",
        "ANALYSIS_FAILED": "分析失败",
        "INVALID_STOCK_CODE": "无效的股票代码",
        "NO_DATA": "暂无数据",
    },
    
    # 配置相关
    "CONFIG": {
        "UPDATE_SUCCESS": "配置更新成功",
        "UPDATE_FAILED": "配置更新失败",
    },
    
    # 通用消息
    "COMMON": {
        "SUCCESS": "操作成功",
        "FAILED": "操作失败",
        "BAD_REQUEST": "请求参数错误",
        "SERVER_ERROR": "服务器错误",
        "NOT_FOUND": "资源不存在",
        "FORBIDDEN": "没有权限访问",
    },
}


def get_message(category: str, key: str) -> str:
    """获取消息文本
    
    Args:
        category: 消息分类（如 AUTH, USER等）
        key: 消息键名
        
    Returns:
        消息文本
    """
    return MESSAGES.get(category, {}).get(key, "未知错误")

