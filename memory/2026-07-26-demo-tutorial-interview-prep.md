# 2026-07-26 MolScout 教程 + GRPO 讲透 + /interview 面试备战

## Task/Requirement

`LearnDemo.md` 第 5 条：为 `demo/`(MolScout,DP Technology 追光计划二期投递物）写一份教程到 `docs/tutorials.md`，让本人**完全熟悉** demo 全部知识点（能经受现场代码走查/白板追问）；本人追加要求 **GRPO 必须讲到能白板推导+手算+脱稿口述**；然后用 `/interview` 技能备战面试。

交付链：实跑验证 → 教程（13 章+附录）→ GRPO teach-back 验收 → `/interview` 备战包 → STAR 入库（本人批准）。

## Files Changed

| 文件 | 变更 |
|---|---|
| `docs/tutorials.md` | 新建：13 章+附录 A(GRPO 手算练习册），每章=教学目标→代码精读(file:line)→概念→面试追问→自测勾选 |
| `documents/applications/dp_technology_ai_agent/interview_prep_general.md` | 新建：/interview 备战包（23 高频题/STAR 映射+2 新起草/一致性红线/7 定制难题/6 反问/临阵清单/7 项已核验公司事实） |
| `.claude/skills/job-application-assistant/07-interview-prep.md` | 追加 STAR #7(MolScout RLVR demo)、#8（协作型研究交付）——本人明确批准，框架文件唯一允许的写操作 |
| `memory/2026-07-26-demo-tutorial-interview-prep.md` | 本记录 |
| `memory/INDEX.md` | 追加本行 |

## Code Logic

**1. 先验证再落笔（数字红线）**:`conda activate job` 后实跑双轨道，`diff` 对账 `data/*.json`。
- 坑：`run_demo.py --goal` 默认 `""`，而 `sample_output.json` 是带 `--goal "筛选 EGFR 潜在抑制剂"` 生成的——**复现实跑产物前先核对生成时的 CLI 参数**（用法就在文件 docstring 里）。补齐参数后 SCREEN/RLVR/CODE 三个 diff 全空。
- Windows Git Bash 控制台中文乱码是显示问题，`export PYTHONIOENCODING=utf-8` 解决；`/tmp` 解析为 `%LocalAppData%/Temp`。
- 拒识路径两次实跑：`--threshold 0.95` 强制拒识（0.90<0.95，回流一次后仍拒识）;`--target egfrxxx` 未知靶点自然拒识（0.591<0.6,Aspirin 被 mock 排第一——正是必须拒识的胡说八道，教学价值极高）。

**2. GRPO 手算 ground truth 用临时脚本取真值**：`/tmp/grpo_trace.py`（用完即删）import `grpo_trainer`，打印 it1/it2 真实采样组、奖励、优势、更新后 logits——教程手算例全部用真实轨迹而非构造数据。关键真值：it1 mean=0.375/std≈0.4841/A=±1.291,∓0.775,Δz_fluorinate=+0.4648;it2 A=±√3,∓1/√3,Δz_fluorinate≈+0.433 → z=0.8978（手算复现与实跑逐位一致）。
- 两个实现陷阱（面试区分度考点）:`_update` 先于 `_stat`(grpo_trainer.py:145-146,top_edits 是更新后策略）；信用归**采样动作**而非生效编辑（noop 进 it1 top3 的原因）。
- c3×c5 权衡实算：shorten_tail（保氯）mock 活性 0.956 全场最高但 reward=0（anti-reward-hacking 实跑演示）；最优候选 shorten+dechlor 0.685。
- 教程 7.6 曾把"top_edits 自第 3 轮稳定"误作冻结证据，已修正：3-8 轮 std>0 更新仍在（只是没改前三排序）,9-12 轮才是 std≈0 真冻结。

**3. teach-back 验收**：本人首次手算 0.2223（错因：采中/未采中项与符号配对错）→ 给 16 次抽取全表 → 本人自诊断并重算 Δz≈0.4329 通过。方法：错误不直接给答案，给全量数据和三个高频错点让其自查。

**4. /interview 执行**：无 tracker/archive → fallback(posting 本地 md + 已投 CV + proposal/demo 作一致性锚点，无 cover letter)；定位"首轮综合备战"（本人选择）；公司事实 7 项全部 WebSearch 独立核验（SciMaster arXiv:2507.05241、BohrClaw、Uni-Mol Docking V2 PoseBuster 77.6% 超 AF3、2025.12 C 轮 8 亿估值 60 亿、追光计划待遇与 posting 一致）；牛客 3 篇面经考点（项目深挖/RAG 八股/手撕）织入预测题。备战包写入 `documents/applications/`(gitignored)。Mock 面试本人选择暂缓（"先消化")。

## Key Decisions

1. **数字只引实跑**：教程/备战包全部数字出自 `data/*.json` 或当场重跑（命令随文给出）；预测数值一律带"(mock 推理）"限定，DUD-E AUC 0.99 标注为真实论文结果，两者永不混写。
2. **教程深度校准**：跳过 CNN/attention/SSM 基础（本人是专家）,RL/GRPO 全讲透（弱项+点名）;GRPO 给三章（RL 速成/原理推导/实战手算）+附录练习册+聊天 teach-back，验收标准=能白板+手算+2 分钟口述。
3. **诚实即加分**：教程主动教"蓝军发现"(rationale 对未知靶点过度声明+修法、空 `__builtins__`≠完整沙箱、demo 版 GRPO 省略 KL/clip)——能自曝瑕疵并给修法比背结论值钱。
4. **STAR #7/#8 入库需批准**：本人 2026-07-26 明确批准后追加；#8 用 ADHD 分工（Pei Liu/Kwun Sy Lee 部分实验部署绘图、本人主导框架/写作）+指数科技多服务协调，补"独立贡献者"画像缺口，与既有口径红线一致。
5. **Why DP 答案只用核验事实**:SciMaster interpret-invoke-verify 对齐、BohrClaw 自主科研、Uni-Mol V2 超 AF3、C 轮后规模化——posting 内信息不单独作数。
6. **时间承诺口径留本人确认**：备战包 Q5 给出建议口径（每周 3-4 天、导师知情支持）但标注需本人按真实情况调整，不替本人许诺。
