# 维护整合包

请使用独立的 Git 工作目录，不要直接在 Prism 的实例里初始化 Git。仓库根目录按游戏目录组织，`pack.toml` 记录游戏及加载器版本，`index.toml` 由 [Packwiz](https://packwiz.infra.link/) 维护。

## 本地检查与打包

基础检查需要 Git 和 Python 3.11 或更高版本，不下载模组：

```sh
python3 tools/pack.py check
```

导出 ZIP 还需要 Packwiz。已有 Go 时，可安装与 CI 一致的版本，并确保 Go 的二进制目录在 PATH 中：

```sh
go install github.com/packwiz/packwiz@v0.0.0-20261014010756-170b22d78595
python3 tools/pack.py build
```

结果在 `dist/`。脚本只将索引中的内容放入临时目录，导出后核对文件清单、加载器和附带的 JAR。导入时仍需联网。Prism 的本机 Java 参数、加载器补丁、光影与存档不属于该格式。

## 更新内容

- **任务与配置**：只同步需要改动的文件。FTB Quests 的章节、奖励表、语言文件在 `config/ftbquests/quests/`。不要复制整个实例，也不要用个人的 `options.txt` 覆盖仓库版本。
- **普通模组**：在仓库根目录运行 `packwiz curseforge add <项目名>` 或 `packwiz update <项目名>`。如果先在 Prism 更新，可用下面的导入命令预览并同步元数据。它不会复制模组、自动删除旧条目或同步个人配置。
- **GTM 与 SFTCore**：将配套的核心模组放入 `mods/`，只保留一个正式构建的 SFTCore JAR。更新 `mods/gtceu.pw.toml` 中的时间戳地址和文件摘要，同时更新 [来源说明](CREDITS.md)。不要把浮动的 SNAPSHOT 地址写进发布清单。
- **资源包**：文件名改变后同步调整 `options.txt` 中的启用顺序。不要同时启用两套 AE 界面。

```sh
python3 tools/import_prism.py "/path/to/instance/minecraft/mods"
python3 tools/import_prism.py "/path/to/instance/minecraft/mods" --write
```

修改打包内容后，更新索引、检查差异，并用新实例试装：

```sh
packwiz refresh
python3 tools/pack.py check
git status --short
git diff
python3 tools/pack.py build
```

## 发布

普通分支推送和 Pull Request 只运行检查，不导出 ZIP。确定需要发布时，从准备好的提交推送一个以 `v` 和数字开头的版本标签，例如：

```sh
git tag -a v1.0.0 -m "Starter For Technology 1.0.0"
git push origin v1.0.0
```

标签通过检查后，GitHub Actions 用去掉 `v` 的版本号写入 ZIP 文件名和 `manifest.json`，再创建 [GitHub Release](https://github.com/LeoDreamer2004/Starter-For-Technology/releases)。含连字符的标签（如 `v1.0.0-beta.1`）发布为预发布版。每次仅上传一个整合包 ZIP。
