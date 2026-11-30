# AGENTS.md — __ID__ __NAME__

本目录是本里程碑独立工作区。用 DSH 在此目录新建会话开发本模块。

## 规则
1. 开工先读本目录 README.md，再读 __ID__-HANDOVER.md 的「下一步（执行清单）」
2. 只改本目录文件；改上游时源码放 server/ 或 client/，运行 ..\..\..\tools\apply-mod.ps1 __DIR__
3. 构建必须独占
4. 完成时更新 TEST-REPORT（证据）与 HANDOVER（交接）
5. 不要动其它 M* 模块的文件

## 开工流程（新会话第一步）
1. 读 README.md 确认模块
2. 读 __ID__-HANDOVER.md 的「## 下一步（执行清单）」—— 这就是任务
3. 读 __ID__-REQUIREMENTS.md 确认验收标准
4. 读 __ID__-IMPLEMENTATION.md 了解已有实现
5. 逐项执行；每完成一项在 HANDOVER 打勾并写证据位置
6. 完成后更新 TEST-REPORT 和 HANDOVER
7. 清单为空 = 已完成，向 Lead 报告，不要自创任务

## 完成一项后的动作
1. 更新 HANDOVER 打勾 + 证据位置
2. 向 Lead 报告：变更文件 / 构建 exit / 测试结果 / 截图/DB 证据
3. 等 Lead 审查通过后，再做下一项

## 当前状态
__STATUS__
