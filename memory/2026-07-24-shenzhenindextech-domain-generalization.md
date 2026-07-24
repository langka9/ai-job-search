# 2026-07-24: ShenzhenIndexTech.md 领域词泛化（电气→业务）

## Task/Requirement
用户要求对 `documents/references/internship_work/ShenzhenIndexTech.md` 进一步保密：将 SYS 和 REVER 里"电气"等专业描述改为"业务"等通用描述。

## Files Changed
- `documents/references/internship_work/ShenzhenIndexTech.md` — 6 处替换
- `docs/solutions/conventions/confidential-summary-rewrite.md` — Guidance 第 2 条追加"边界可随用户最新指令收紧"的跟进说明
- `memory/2026-07-24-shenzhenindextech-domain-generalization.md` — 本记录
- `memory/INDEX.md` — 追加本记录行

## Code Logic

### 替换清单（6 处）
1. 工作背景：`面向电气/硬件设计领域的AI辅助平台` → `AI辅助设计平台`；`对电气文件进行规则校验` → `对业务文件进行规则校验`
2. SYS 步骤 3：`电气规则假设` → `业务规则假设`；`满足特定的电气关系` → `满足特定的业务约束关系`；`基于合理的电气规则生成` → `基于合理的业务规则生成`
3. REVER 标题：`电气文件规则校验` → `业务文件规则校验`
4. REVER 定位段：`对电气文件进行规则校验` → `对业务文件…`；`部分电气合规性规则` → `部分业务合规性规则`
5. REVER 步骤 6：`输入的电气文件一般非常大` → `输入的业务文件…`
6. REVER 步骤 7：`电气文件改版后` → `业务文件改版后`；`识别出被修改的元器件，以修改部分为中心` → `识别出被修改的部分，以其为中心`

### 验证
Grep 领域词清单零匹配：`电气|硬件|元器件|原理图|PCB|电路|芯片|信号|电压|电流|功耗|EDA|KiCad|器件`

## Key Decisions
1. **保留"拓扑关系/位置关系"**：属通用工程/数学词，不泄露行业；删除会损伤增量检查的逻辑表达。
2. **"电气关系"译为"业务约束关系"而非"业务关系"**：保留"参数须满足特定约束"的逻辑含义。
3. **用户最新指令覆盖此前边界判定**：上一任务中"用户自撰文本即安全边界"被本次收紧取代——边界以用户最后一次确认为准。已把该教训补进 docs/solutions/conventions/confidential-summary-rewrite.md。
4. **不再跑完整 /ce-compound**：本次是既有学习文档（同日创建）所覆盖场景的直接应用，无新增可复用知识；以补充说明方式更新该文档代替新建。
