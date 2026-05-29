# 病历质控助手

电子病历质控助手，帮助病案室快速检查病历缺陷，生成整改清单，支持中式医院质控工作流。

## 功能特性

- **缺陷检测**：支持缺失项、冲突项、时间序等多种缺陷类型检测
- **规则引擎**：基于规则的检测逻辑，支持自定义规则配置
- **整改清单**：生成符合医院习惯的整改清单格式
- **多格式导出**：支持 Excel 和 JSON 格式导出

## 安装

```bash
pip install -r requirements.txt
```

## 使用方法

```bash
python -m src.cli --input <病历文件> --output <输出目录>
```

## 项目结构

```
medical-record-qc-helper/
├── data/              # 示例数据
├── templates/         # 报告模板
├── src/               # 源代码
│   ├── models.py     # 数据模型
│   ├── rules.py      # 规则引擎
│   ├── detectors/    # 检测器
│   ├── reports.py    # 报告生成
│   └── exporters/    # 导出器
└── tests/             # 测试
```

## 许可证

MIT License

---

## 支持作者

如果您觉得这个项目对您有帮助，欢迎打赏支持！
Wechat:gdgdmp
![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| 币种 | 地址 |
|------|------|
| BTC | `bc1qc0f5tv577z7yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |