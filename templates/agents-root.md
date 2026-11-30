# AGENTS.md — __PROJECT__ 项目总规则

## 项目定位
__PROJECT__。上游源码在 upstream\（只读参考），自定义功能在 mods\M*。

## 里程碑工作流（强制）
每个模块产出 5 份文档：
1. AGENTS.md —— 模块规则 + 开工流程
2. M<N>-REQUIREMENTS.md —— 需求、验收标准、不做什么
3. M<N>-IMPLEMENTATION.md —— 实现方案、协议、文件清单
4. M<N>-TEST-REPORT.md —— 构建 exit code、测试结果、截图/DB 证据
5. M<N>-HANDOVER.md —— 下一步执行清单 + 给新会话的提示词

## 工作规则
1. 一个会话只做一个模块（上下文超过约 200K tokens 就开新会话）
2. 开工先读本模块 AGENTS.md → HANDOVER 下一步 → REQUIREMENTS → IMPLEMENTATION
3. 只改本模块目录；改上游时源码放 server/ 或 client/，用 tools\apply-mod.ps1 同步
4. 构建必须独占，构建前停掉其它构建进程
5. 交付必须带：变更文件清单、构建 exit code、测试结果、真机截图路径
6. 禁止：手改生成文件、擅自改数据库迁移、删其它模块文件
7. 编译 0 error 不等于验证通过；必须有截图/DB 证据

## Token 纪律
1. 每个会话只读本模块的 HANDOVER + REQUIREMENTS + IMPLEMENTATION 三份文档
2. 不通读其它模块、不通读上游全部源码；按 IMPLEMENTATION 的文件清单直接打开
3. 同一文件读过后不重复读
4. 上下文约 150K tokens 时立即写 HANDOVER 并结束会话，换新会话继续

## Lead 审查门（强制）
1. 模块完成一项任务后向 Lead 报告：变更文件 / 构建 exit / 测试结果 / 截图路径 / DB 证据
2. 等待 Lead 审查通过后再做下一项
3. Lead 决定：继续本模块 / 开新会话 / 调整优先级 / 返工
4. 不自行扩大范围

## 构建命令
服务端：（填写）
客户端：（填写）
