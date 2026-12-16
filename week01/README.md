# 第 1 周 · 命令行与 Git

截止：2026-12-09 23:59（北京时间）

## 要交什么

一个 shell 脚本：统计某个文件夹里有多少个 `.txt` 文件。

- 脚本文件放在这里，比如 `count_txt.sh`
- 在下面写清楚怎么运行、运行结果是什么

## 我的说明

### 1. 我做了什么
1. **搭建 WSL2 与 GitHub 命令行环境**：配置 WSL2 网络代理，安装 GitHub CLI（`gh`）并通过 `gh auth login` 完成账号授权，配置全局 Git 提交者信息后将 `trainee-homework` 仓库克隆至 WSL 原生目录（`~/projects`）。

   ![WSL2 与 GitHub 环境配置结果](./env_setup.png)

2. **编写文件统计脚本 `count_txt.sh`**：接收目标文件夹路径作为参数（未传参时默认统计当前目录 `.`），校验目录存在后使用 `find` 搭配 `wc -l` 统计第一层目录下的 `.txt` 文件数量。

### 2. 怎么运行
在仓库根目录（`trainee-homework`）下按顺序执行以下 3 步：

1. **创建测试目录并生成示例文件**（若统计已有目录可跳过此步）：
   ```bash
   mkdir -p /tmp/test_txt && touch /tmp/test_txt/{a,b,c}.txt /tmp/test_txt/note.md
   ```
2. **为脚本添加可执行权限**（首次运行执行一次即可）：
   ```bash
   chmod +x week01/count_txt.sh
   ```
3. **运行脚本并传入目标文件夹路径**：
   ```bash
   ./week01/count_txt.sh /tmp/test_txt
   ```

### 3. 运行结果
在包含 `a.txt`、`b.txt`、`c.txt` 和 `note.md` 的测试目录中运行，终端输出：
```text
目录 '/tmp/test_txt' 中共有 3 个 .txt 文件
```

![脚本运行结果](./result.png)

### 4. 遇到的问题与解决
- **WSL 无法访问 GitHub 与 SSL 握手中断**：最初安装 `gh` 时遇到连接中断，通过在 Windows 用户目录配置 `.wslconfig` 开启 `mirrored` 镜像网络与 `autoProxy=true` 让 WSL 继承本地代理，并改用 `curl` 配合 `sudo -E` 保留代理环境变量后成功安装。
- **WSL 终端无法自动唤起浏览器授权**：运行 `gh auth login` 时提示缺少 `xdg-open` / `wslview`，保持终端等待状态，手动在 Windows 浏览器访问 `https://github.com/login/device` 输入一次性验证码完成了绑定。
- **统计命令的边界情况**：使用 `find "$TARGET_DIR" -maxdepth 1 -type f -name "*.txt" | wc -l` 替代 `ls *.txt`，避免目标目录中没有 `.txt` 文件时命令报错。
