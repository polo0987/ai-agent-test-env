# 任务管理系统 (Task Manager) - 产品需求文档

## 1. 产品概述

任务管理系统是一个轻量级的Web应用，用于帮助用户创建、管理和跟踪日常任务。系统提供完整的任务CRUD功能、搜索筛选、状态管理等核心能力。

- **目标用户**：个人或小团队
- **技术栈**：FastAPI + Jinja2 + SQLite + Bootstrap 5
- **访问地址**：http://localhost:8000

---

## 2. 功能需求

### 2.1 用户登录

**页面路径**：`/login`

**页面元素**：
| 元素 | ID/定位 | 类型 | 说明 |
|------|---------|------|------|
| 登录标题 | `#login-title` | 文本 | 显示"Login" |
| 用户名输入框 | `#username` | input[text] | placeholder="Enter username"，必填 |
| 密码输入框 | `#password` | input[password] | placeholder="Enter password"，必填 |
| 登录按钮 | `#btn-login` | button[submit] | 文本"Login" |
| 错误提示 | `#login-error` | div.alert-danger | 登录失败时显示 |

**交互逻辑**：
1. 用户输入用户名和密码，点击"Login"按钮
2. 系统验证用户名和密码：
   - 验证通过：设置Cookie，跳转到任务列表页 `/tasks`
   - 验证失败：页面显示错误提示"Invalid username or password"
3. 用户名或密码为空时，浏览器HTML5 required属性阻止提交

**预置账号**：
| 用户名 | 密码 |
|--------|------|
| admin | admin123 |
| tester | test123 |

---

### 2.2 用户登出

**触发方式**：点击导航栏右侧"Logout"按钮（`#btn-logout`）

**交互逻辑**：
1. 点击Logout后，清除用户Cookie
2. 跳转到登录页 `/login`

---

### 2.3 导航栏

**位置**：页面顶部，仅登录后可见

**页面元素**：
| 元素 | ID/定位 | 说明 |
|------|---------|------|
| 品牌名 | `#nav-brand` | 文本"Task Manager"，点击跳转到任务列表 |
| 用户名显示 | `#nav-username` | 显示"Welcome, {username}" |
| 登出按钮 | `#btn-logout` | 文本"Logout" |

---

### 2.4 任务列表页

**页面路径**：`/tasks`（需登录，未登录自动跳转到 `/login`）

**页面元素**：
| 元素 | ID/定位 | 类型 | 说明 |
|------|---------|------|------|
| 页面标题 | `#page-title` | h2 | 显示"Task List" |
| 刷新按钮 | `#btn-refresh` | a.btn | 刷新当前页面 |
| 创建任务按钮 | `#btn-create-task` | a.btn-success | 跳转到创建任务页 |
| 搜索输入框 | `#search-input` | input[text] | placeholder包含"Search tasks"，支持按名称和描述搜索 |
| 状态筛选下拉框 | `#status-filter` | select | 选项：All Statuses / todo / in_progress / done |
| 搜索按钮 | `#btn-search` | button[submit] | 提交搜索表单 |
| 任务计数 | `#task-count` | p | 显示"Total: N task(s)" |
| 任务表格 | `#task-table` | table | 列：# / Name / Status / Priority / Due Date / Created At |
| 无任务提示 | `#no-tasks-message` | td | 无任务时显示"No tasks found." |
| 分页导航 | `#pagination` | nav | 总数超过10条时显示 |

**任务表格行**：
- 每行 class="task-row"，属性 data-task-id="{id}"
- 任务名称为链接，ID格式：`#task-link-{id}`，点击进入任务详情
- 状态徽章ID格式：`#task-status-{id}`（todo=灰色, in_progress=蓝色, done=绿色）
- 优先级徽章ID格式：`#task-priority-{id}`（high=红色, medium=黄色, low=蓝色）

**搜索功能**：
1. 在搜索框输入关键词，点击"Search"按钮
2. 系统按任务名称和描述模糊匹配
3. 可与状态筛选组合使用
4. 搜索结果实时更新任务计数

**筛选功能**：
1. 选择状态下拉框中的选项
2. 点击"Search"按钮提交
3. 按选中的状态筛选任务

**分页功能**：
- 每页显示10条任务
- 超过10条时底部显示分页导航
- 包含"Previous"和"Next"按钮
- 当前页高亮显示

---

### 2.5 创建任务页

**页面路径**：`/tasks/create`（需登录）

**面包屑导航**：Task List > Create Task

**页面元素**：
| 元素 | ID/定位 | 类型 | 说明 |
|------|---------|------|------|
| 页面标题 | `#page-title` | h4 | 显示"Create New Task" |
| 任务名称输入框 | `#task-name` | input[text] | 必填，最大200字符，placeholder="Enter task name" |
| 名称错误提示 | `#name-error` | div.invalid-feedback | 校验失败时显示 |
| 描述文本框 | `#task-description` | textarea | 选填，placeholder="Enter task description" |
| 优先级下拉框 | `#task-priority` | select | 选项：Low / Medium(默认) / High |
| 截止日期选择器 | `#task-due-date` | input[date] | 选填 |
| 创建按钮 | `#btn-submit` | button[submit] | 文本"Create Task" |
| 取消按钮 | `#btn-cancel` | a.btn-secondary | 文本"Cancel"，返回任务列表 |

**表单校验规则**：
1. 任务名称为空 → 显示"Task name is required"
2. 任务名称超过200字符 → 显示"Task name must be 200 characters or less"
3. 校验通过 → 创建任务，跳转到任务列表页

**创建成功后**：
- 跳转到任务列表页 `/tasks`
- 新任务默认状态为"todo"
- 新任务显示在列表顶部（按创建时间倒序）

---

### 2.6 任务详情页

**页面路径**：`/tasks/{id}`（需登录）

**面包屑导航**：Task List > {任务名称}

**页面元素**：
| 元素 | ID/定位 | 类型 | 说明 |
|------|---------|------|------|
| 页面标题 | `#page-title` | h4 | 显示"Task Detail" |
| 编辑按钮 | `#btn-edit` | a.btn-warning | 跳转到编辑页 |
| 删除按钮 | `#btn-delete` | button.btn-danger | 打开删除确认弹窗 |
| 任务ID | `#detail-id` | td | 显示任务ID |
| 任务名称 | `#detail-name` | td | 显示任务名称 |
| 任务描述 | `#detail-description` | td | 显示描述，无描述显示"-" |
| 任务状态 | `#detail-status` | span.badge | 带颜色徽章 |
| 任务优先级 | `#detail-priority` | span.badge | 带颜色徽章 |
| 截止日期 | `#detail-due-date` | td | 显示日期，无则显示"-" |
| 创建时间 | `#detail-created-at` | td | 格式"YYYY-MM-DD HH:MM:SS" |
| 更新时间 | `#detail-updated-at` | td | 格式"YYYY-MM-DD HH:MM:SS" |

---

### 2.7 编辑任务页

**页面路径**：`/tasks/{id}/edit`（需登录）

**面包屑导航**：Task List > {任务名称} > Edit

**页面元素**：
| 元素 | ID/定位 | 类型 | 说明 |
|------|---------|------|------|
| 页面标题 | `#page-title` | h4 | 显示"Edit Task" |
| 任务名称输入框 | `#task-name` | input[text] | 预填当前名称，必填 |
| 名称错误提示 | `#name-error` | div.invalid-feedback | 校验失败时显示 |
| 描述文本框 | `#task-description` | textarea | 预填当前描述 |
| 状态下拉框 | `#task-status` | select | 选项：todo / in_progress / done，预选当前状态 |
| 优先级下拉框 | `#task-priority` | select | 选项：Low / Medium / High，预选当前优先级 |
| 截止日期选择器 | `#task-due-date` | input[date] | 预填当前日期 |
| 更新按钮 | `#btn-submit` | button[submit] | 文本"Update Task" |
| 取消按钮 | `#btn-cancel` | a.btn-secondary | 文本"Cancel"，返回任务详情页 |

**表单校验规则**：
1. 任务名称为空 → 显示"Task name is required"
2. 任务名称超过200字符 → 显示"Task name must be 200 characters or less"
3. 校验通过 → 更新任务，跳转到任务详情页

**更新成功后**：
- 跳转到任务详情页 `/tasks/{id}`
- 更新时间自动刷新

---

### 2.8 删除任务

**触发方式**：在任务详情页点击"Delete"按钮

**删除确认弹窗元素**：
| 元素 | ID/定位 | 类型 | 说明 |
|------|---------|------|------|
| 弹窗标题 | `#delete-modal-title` | h5 | 显示"Confirm Delete" |
| 确认提示 | `#delete-confirm-hint` | strong | 显示要删除的任务名称 |
| 确认输入框 | `#confirm-name` | input[text] | placeholder="Type task name to confirm" |
| 取消按钮 | `#btn-delete-cancel` | button | 关闭弹窗 |
| 确认删除按钮 | `#btn-delete-confirm` | button.btn-danger | 提交删除表单 |
| 删除错误提示 | `#delete-error` | div.alert-danger | 名称不匹配时显示 |

**交互逻辑**：
1. 点击"Delete"按钮，弹出确认弹窗
2. 弹窗提示用户输入任务名称以确认删除
3. 输入的名称与任务名称一致 → 删除任务，跳转到任务列表页
4. 输入的名称不一致 → 显示错误提示"Task name does not match. Please type the exact task name to confirm deletion."

---

## 3. 非功能需求

### 3.1 认证与安全
- 使用Cookie进行简单的会话管理
- 未登录用户访问任何功能页面自动跳转到登录页
- API接口不要求认证（便于接口测试）

### 3.2 数据存储
- 使用SQLite数据库，文件位于项目根目录 `task_manager.db`
- 应用启动时自动创建表结构和预置用户数据

### 3.3 页面响应
- 使用Bootstrap 5响应式布局
- 关键UI元素均有唯一的id属性，便于自动化测试定位

### 3.4 RESTful API

系统同时提供RESTful API接口：

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/tasks` | 获取任务列表（支持search/status/page参数） |
| GET | `/api/tasks/{id}` | 获取任务详情 |
| POST | `/api/tasks` | 创建任务 |
| PUT | `/api/tasks/{id}` | 更新任务 |
| DELETE | `/api/tasks/{id}` | 删除任务 |

---

## 4. 页面原型说明

### 4.1 登录页
```
┌──────────────────────────────┐
│         [Login]              │
│  ┌────────────────────────┐  │
│  │ Username: [________]   │  │
│  │ Password: [________]   │  │
│  │ [    Login Button    ] │  │
│  └────────────────────────┘  │
└──────────────────────────────┘
```

### 4.2 任务列表页
```
┌─ Task Manager ─── Welcome, admin ── [Logout] ─┐
│                                                 │
│  Task List                    [Refresh] [+Create]│
│  [Search___________] [Status▼] [Search]         │
│  Total: 5 task(s)                               │
│  ┌───┬──────────┬────────┬────────┬─────┬──────┐│
│  │ # │ Name     │ Status │Priority│ Due │Created││
│  ├───┼──────────┼────────┼────────┼─────┼──────┤│
│  │ 1 │ Task A   │ todo   │ high   │ ... │ ...  ││
│  │ 2 │ Task B   │ done   │ medium │ ... │ ...  ││
│  └───┴──────────┴────────┴────────┴─────┴──────┘│
│           [<Prev] [1] [2] [Next>]               │
└─────────────────────────────────────────────────┘
```

### 4.3 创建任务页
```
┌─ Task List > Create Task ──────────────────────┐
│  Create New Task                                │
│  ┌──────────────────────────────────────────┐   │
│  │ Task Name*: [________________________]   │   │
│  │ Description: [________________________]  │   │
│  │              [________________________]  │   │
│  │ Priority: [Medium ▼]  Due: [____-__-__]  │   │
│  │ [Create Task] [Cancel]                   │   │
│  └──────────────────────────────────────────┘   │
└─────────────────────────────────────────────────┘
```

### 4.4 任务详情页
```
┌─ Task List > Task A ───────────────────────────┐
│  Task Detail                    [Edit] [Delete] │
│  ┌──────────────────────────────────────────┐   │
│  │ ID:          1                           │   │
│  │ Name:        Task A                      │   │
│  │ Description: Some description            │   │
│  │ Status:      [todo]                      │   │
│  │ Priority:    [high]                      │   │
│  │ Due Date:    2026-03-01                  │   │
│  │ Created At:  2026-02-22 10:00:00         │   │
│  │ Updated At:  2026-02-22 10:00:00         │   │
│  └──────────────────────────────────────────┘   │
└─────────────────────────────────────────────────┘
```

### 4.5 删除确认弹窗
```
┌────────────────────────────┐
│  Confirm Delete            │
│                            │
│  Are you sure you want to  │
│  delete this task?         │
│                            │
│  Please type "Task A"      │
│  to confirm:               │
│  [________________________]│
│                            │
│       [Cancel] [Delete]    │
└────────────────────────────┘
```
