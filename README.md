# 3+ · TikTok Shop SKU 上架助手

给 Codex 一个 SKU，由技能在妙手 ERP 准备美国站新商品，填好后保留编辑页，由使用者检查并手动发布。

## 一条命令安装

在 Windows PowerShell 中执行（需要 Git）：

```powershell
$skillHome = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $HOME '.codex' }; git clone https://github.com/jaychou805/3-plus.git (Join-Path $skillHome 'skills/3-plus')
```

已有同名目录时 Git 会停止，避免覆盖个人配置。安装后新开一个 Codex 对话，输入：

```text
使用 $3-plus，先帮我配置资料来源，然后准备 SKU 23418819，填完给我检查，我手动发布。
```

## 首次配置

将 `config.example.json` 复制为 `config.local.json`，或让 Codex 协助配置。填写钉钉产品表链接、图片目录、ai定价.xlsx 路径及每日完整库存快照目录；核实店铺、店铺编号、SKU后缀和仓库映射。JSON 中 Windows 路径可用正斜杠；反斜杠需写成双反斜杠。

`config.local.json` 只留本机，不上传。公开仓库不包含内部表格ID、个人路径、价格表、库存快照、商品图片或登录凭据。

## 使用条件

- 使用支持技能和内置浏览器操作的 Codex；当前会话须提供可用的浏览器工具。
- 自己登录妙手并获得目标店铺权限；连接钉钉读取工具并有产品表权限。
- 电脑能访问配置的共享盘；价格表有保存的公式计算结果；库存来源提供当天完整快照。
- 辅助脚本需要 Python 3，仅使用标准库。安装技能不会自动获得账号、共享盘或数据权限。

## 已整理的规则

- 默认新建链接，按店铺使用 `源SKU-aN/bN/cN`，先查已占用编号。
- 无品牌、两个英文关键词、已知属性译成英文；客户文案使用美区单位，后台固定公制字段按标签填。
- 售价读取 **TikTok 25%列**，并非把价格乘0.25；库存按对应仓库分别填。
- 选择9张本品图片，首张主图、末张尺寸图；同款再次上架尽量变化标题、描述和图片。
- 标题参考 [us-title-optimizer](https://github.com/jaychou805/us-title-optimizer)，五点描述参考 [wu-dian](https://github.com/jaychou805/wu-dian)。
- 默认满2件5%折扣；化学物质、致癌物质默认否，其他申报按事实。新品页缺折扣设置时交用户发布后处理。
- 不确定类目和未知字段交使用者补充。完成后交接编辑页，默认不提交、不发布、不另存纯草稿。

## 更新

```powershell
$skillHome = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $HOME '.codex' }; git -C (Join-Path $skillHome 'skills/3-plus') pull --ff-only
```

本地修改了技能文件导致更新冲突时先保留自己的修改，再人工处理；不要强制重置。
