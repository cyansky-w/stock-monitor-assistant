# UI设计系统文档

## 📋 概述

本文档定义了股票智能盯盘助手的UI设计系统，包括配色方案、文字样式、组件规范等。

## 🎨 配色方案

### 主题色
参考**东方财富**的橙红色风格，专业且醒目：

- **主色调（Primary）**：`#FF5722` - 橙红色
- **主色浅（Primary Light）**：`#FF7043`
- **主色深（Primary Dark）**：`#E64A19`
- **辅助色（Secondary）**：`#2196F3` - 蓝色
- **强调色（Accent）**：`#FFA726` - 橙色

### 涨跌颜色（符合中国市场习惯）

- **上涨（Up）**：`#FF3B30` - 红色
  - 浅色背景：`#FFF5F5`
- **下跌（Down）**：`#34C759` - 绿色
  - 浅色背景：`#F0FFF4`
- **平盘（Flat）**：`#8E8E93` - 灰色

### 中性色

- **文字主色**：`#1A1A1A`
- **文字次要**：`#666666`
- **文字三级**：`#999999`
- **文字禁用**：`#CCCCCC`
- **背景色**：`#FAFAFA`
- **表面色**：`#FFFFFF`
- **分割线**：`#EEEEEE`
- **边框**：`#E0E0E0`

### 功能色

- **成功（Success）**：`#34C759`
- **警告（Warning）**：`#FF9500`
- **错误（Error）**：`#FF3B30`
- **信息（Info）**：`#2196F3`

### 特殊标记色

- **涨停板**：`#FF0000`
- **跌停板**：`#00C853`
- **大单**：`#FFA726`
- **热门**：`#FF5722`

## ✏️ 文字样式

### 标题样式

```dart
// 大标题（页面标题）- 24px, Bold
AppTextStyles.titleLarge

// 中标题（卡片标题）- 18px, SemiBold
AppTextStyles.titleMedium

// 小标题（列表标题）- 16px, Medium
AppTextStyles.titleSmall
```

### 正文样式

```dart
// 正文大 - 16px, Normal
AppTextStyles.bodyLarge

// 正文中 - 14px, Normal
AppTextStyles.bodyMedium

// 正文小 - 12px, Normal
AppTextStyles.bodySmall
```

### 股票专用样式

```dart
// 股票名称 - 16px, SemiBold
AppTextStyles.stockName

// 股票代码 - 12px, Normal
AppTextStyles.stockCode

// 价格（大/中/小）- 28px/20px/16px, DIN字体
AppTextStyles.priceLarge/Medium/Small

// 涨跌幅（大/中/小）- 20px/16px/14px, DIN字体
AppTextStyles.changeLarge/Medium/Small
```

## 📐 尺寸规范

### 间距（Spacing）

- **XS**：`4px` - 极小间距
- **SM**：`8px` - 小间距
- **MD**：`16px` - 中等间距（默认）
- **LG**：`24px` - 大间距
- **XL**：`32px` - 超大间距
- **XXL**：`48px` - 极大间距

### 圆角（Radius）

- **XS**：`4px` - 小圆角（标签）
- **SM**：`8px` - 中小圆角（按钮）
- **MD**：`12px` - 中等圆角（卡片，默认）
- **LG**：`16px` - 大圆角（对话框）
- **XL**：`24px` - 超大圆角（输入框）
- **Full**：`9999px` - 全圆角（头像）

### 桌面端专用（2K+屏幕优化）

- **最大内容宽度**：`1600px` - 防止内容过宽
- **侧边栏宽度**：`240px`
- **主内容区最小宽度**：`800px`
- **两栏布局比例**：左侧65%，右侧35%

## 🧩 通用组件

### InfoCard - 信息卡片

```dart
InfoCard(
  title: '📊 市场概览',
  titleTrailing: Text('实时更新'),
  child: YourContent(),
)
```

**用途**：展示信息块，如市场概览、热点追踪等

### MarketIndexCard - 市场指数卡片

```dart
MarketIndexCard(
  name: '上证指数',
  value: '3245.67',
  change: '+27.54',
  changePercent: '+0.85%',
  isUp: true,
)
```

**用途**：展示市场指数的实时数据

### StockListItem - 股票列表项

```dart
StockListItem(
  stockCode: '002594',
  stockName: '比亚迪',
  price: '305.60',
  change: '+30.60',
  changePercent: '+10.01%',
  isUp: true,
  tags: ['涨停', '热门'],
  onTap: () {},
)
```

**用途**：展示股票列表，支持标签和点击事件

### EmptyPlaceholder - 空状态占位

```dart
EmptyPlaceholder(
  icon: Icons.star_outline,
  message: '还没有自选股，快去添加吧！',
  actionText: '添加自选股',
  onAction: () {},
)
```

**用途**：数据为空时的占位提示

### LoadingShimmer - 加载骨架屏

```dart
StockListShimmer(itemCount: 5)
```

**用途**：数据加载时的骨架屏动画

## 🎯 布局规范

### 响应式布局

- **宽屏（>1200px）**：双栏布局，左侧65%主内容，右侧35%信息栏
- **窄屏（≤1200px）**：单栏垂直布局

### 页面结构

```
AppBar (高度64px，橙红色背景)
├─ 标题 + Logo
├─ 快捷功能按钮
└─ 操作按钮

Body (最大宽度1600px，居中)
├─ 主内容区（卡片式布局）
└─ 侧边栏（可选）

BottomNavigationBar (高度64px)
├─ 首页
├─ 自选
├─ AI助手
└─ 我的
```

## 🎭 动画规范

使用 `flutter_animate` 库实现轻量级动画：

- **淡入淡出**：`300ms`
- **滑动**：`250ms`
- **缩放**：`200ms`
- **加载动画**：使用Shimmer效果

## 📱 平台适配

### 桌面端（Windows）- 主要场景

- 充分利用2K+屏幕空间
- 信息密度适中，不拥挤
- 鼠标悬停效果
- 右键菜单支持

### 移动端（Android）- 辅助场景

- 底部导航栏
- 手势操作（左滑删除、下拉刷新）
- 触摸友好的大按钮

## 🔧 使用指南

### 1. 引入主题

```dart
import 'theme/app_theme.dart';

MaterialApp(
  theme: AppTheme.lightTheme,
  darkTheme: AppTheme.darkTheme,
)
```

### 2. 使用颜色

```dart
import 'theme/app_colors.dart';

Container(
  color: AppColors.primary,
  child: Text('Hello', style: TextStyle(color: AppColors.textPrimary)),
)
```

### 3. 使用文字样式

```dart
import 'theme/app_text_styles.dart';

Text('标题', style: AppTextStyles.titleLarge)
Text('正文', style: AppTextStyles.bodyMedium)
```

### 4. 使用间距

```dart
import 'theme/app_dimensions.dart';

Padding(
  padding: EdgeInsets.all(AppDimensions.spacingMD),
  child: YourWidget(),
)
```

## 🎨 设计参考

本设计系统参考了以下应用的优秀设计：

- **东方财富**：橙红色主题、涨跌颜色、信息密度
- **同花顺**：卡片式布局、标签设计
- **雪球**：对话式AI界面、用户个人页

## 📝 更新日志

### v1.0.0 (2025-12-01)

- ✅ 创建统一的主题配色系统（参考东方财富）
- ✅ 定义文字样式规范（包含股票专用样式）
- ✅ 建立尺寸间距规范（桌面端优化）
- ✅ 实现通用UI组件（卡片、列表、空状态）
- ✅ 优化登录/注册页面（渐变背景、卡片式）
- ✅ 重构首页为桌面端宽屏布局（双栏设计）
- ✅ 优化自选股/AI助手/我的页面

## 📞 联系方式

如有UI设计建议或问题，请在项目中提Issue。

