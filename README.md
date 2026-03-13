# RESP2 Gaussian GJF Generator
 
RESP2 是一个面向 Windows 用户的桌面工具，用于把 SMILES 结构快速转换为 Gaussian `.gjf` 输入文件。当前稳定版本为 **v1.3**，支持单分子生成、Excel 批处理、参数化输出，以及 RESP2 所需的 `--link1--` 单点步骤生成。 
 
## 快速下载 
 
- 最新发布页：https://github.com/Dravencent/SMILES2RESP/releases/latest 
- v1.3 下载页：https://github.com/Dravencent/SMILES2RESP/releases/tag/v1.3 
- 直接下载 zip：https://github.com/Dravencent/SMILES2RESP/releases/download/v1.3/RESP2_v130_20260310_1855.zip 
 
下载后解压，运行发布包中的 `RESP2_v130_portable.exe` 即可。 
 
## 这个软件能做什么 
 
- 从单个 `SMILES` 生成 Gaussian `.gjf` 文件 
- 自动写入优化步骤和后续两个 `--link1--` 单点步骤 
- 支持 Excel 批量导入，适合一次处理多种分子 
- 支持设置输出路径、核数、内存、基组、泛函、溶剂、电荷、自旋多重度等参数 
- 批处理中遇到错误行时不会整批中断，会在结果表中保留失败原因 
 
## 三步上手 
 
1. 从 Release 页面下载并解压 `RESP2_v130_20260310_1855.zip`。 
2. 打开 `RESP2_v130_portable.exe`。 
3. 在 `Generate` 页面输入单个 SMILES，或在 `Batch` 页面导入 Excel 开始批处理。 
 
## Excel 批处理格式 
 
批处理导入的 Excel 只需要前两列： 
 
| 列号 | 内容 | 示例 | 
| --- | --- | --- | 
| 第 1 列 | `SMILES` 结构 | `O=C1OCC(F)O1` | 
| 第 2 列 | 输出文件名 | `FEC` | 
 
软件会读取每一行并逐个生成结果；某一行失败时，其余行仍会继续执行。 
 
## 主要功能 
 
- `Generate`：单分子生成与实时 GJF 预览 
- `Batch Lab`：Excel 批处理、统一参数配置、结果表汇总 
- `History`：查看最近生成记录 
- `Release`：查看当前版本和发布构建信息 
- `About`：软件简介、团队信息、版本信息 
 
## 输出说明 
 
生成的 `.gjf` 文件包含： 
 
- 一个优化步骤 
- 一个气相单点 `--link1--` 步骤 
- 一个溶剂相单点 `--link1--` 步骤 
 
`v1.3` 中还修正了两个关键输出问题： 
 
- Gaussian 指令行现在使用单个百分号，例如 `%chk`、`%mem`、`%nprocshared`、`%oldchk` 
- 文件末尾空行行为已修正，适配当前生成格式要求 
 
## 本地运行 (给需要看源码的人) 
 
依赖环境：Python、RDKit、PySide6、openpyxl 
 
```bat 
python -m pip install -r requirements.txt 
python resp2_gui.py 
``` 
 
如果你要重新打包发布版本： 
 
```bat 
python build_release.py --tag v130 
```

## License

This project is licensed under the MIT License. See the `LICENSE` file for details.
