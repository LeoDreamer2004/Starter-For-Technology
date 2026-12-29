<p align="center">
  <img src="https://raw.githubusercontent.com/LeoDreamer2004/SFTCore/c46b28a39f2578077c66047bece08f50e8663f4e/src/main/resources/assets/sftcore/textures/gui/title/logo.png" width="540" alt="Starter For Technology">
</p>

<p align="center">
  <b>Minecraft 1.21.1　/　NeoForge　/　Java 21</b><br>
  <a href="https://github.com/LeoDreamer2004/Starter-For-Technology/releases">下载整合包</a>　·　
  <a href="https://github.com/LeoDreamer2004/Starter-For-Technology/issues/new/choose">反馈问题</a>　·　
  <a href="https://github.com/LeoDreamer2004/SFTCore">核心模组</a>　·　
  <a href="CONTRIBUTING.md">参与开发</a>
</p>

## 从第一只水车到聚变反应堆

**Starter For Technology（SFT）** 是一个写给科技模组新手的整合包。你可以从河边的一台水车开始，用机械动力搭出第一条产线，再让通用机械接手矿物处理，最后把格雷科技的工厂接入应用能源网络。

<p align="center">
  <img src="https://raw.githubusercontent.com/LeoDreamer2004/SFTCore/c46b28a39f2578077c66047bece08f50e8663f4e/src/main/resources/assets/sftcore/textures/gui/title/background/rivercamp/panorama_0.jpg" width="32%" alt="河边营地">
  <img src="https://raw.githubusercontent.com/LeoDreamer2004/SFTCore/c46b28a39f2578077c66047bece08f50e8663f4e/src/main/resources/assets/sftcore/textures/gui/title/background/ironworks/panorama_0.jpg" width="32%" alt="工业园里的高炉与 ME 网络">
  <img src="https://raw.githubusercontent.com/LeoDreamer2004/SFTCore/c46b28a39f2578077c66047bece08f50e8663f4e/src/main/resources/assets/sftcore/textures/gui/title/background/riverworks/panorama_0.jpg" width="32%" alt="河湾重工的聚变反应堆">
  <br><sub>同一处河湾，三个发展阶段。推进任务时，主菜单里的风景也会随之改变。</sub>
</p>

第一台车床为什么会断电？两个能源仓能让高炉跑更高一级的配方吗？铂族金属的副产物又该送到哪儿去？

- **不知道下一步做什么**：从任务书的「欢迎」开始。主线从机械动力、通用机械一路延伸到格雷科技的 UHV，旁边还有应用能源等支线。
- **看不懂一台机器**：鼠标移到带「思索」提示的物品上，按住 `W`，看看线缆怎么接、仓口怎么放、生产线怎么运转。
- **想把工厂交给 ME 网络**：从一张加工样板开始，逐步搭出能按需备料、加工、回收副产物的产线。

## 开始游戏

1. 到 [Releases](https://github.com/LeoDreamer2004/Starter-For-Technology/releases) 下载附件 `Starter-For-Technology-版本号.zip`。不要下载 GitHub 自动生成的 **Source code**。首个版本发布前，可按[本地构建说明](CONTRIBUTING.md)生成导入包。
2. 在 Prism Launcher 选择「添加实例 → 导入」，选中 ZIP，无需解压。首次安装需要联网下载清单中的模组。
3. 使用 **Java 21** 启动。整合包默认使用简体中文和浅色 AE 界面；偏好深色时，在资源包设置里把 AE Light UI 换成 AE Dark UI，二选一即可。

更新前请备份存档。开发中的 GTM 快照与 SFTCore 配套使用，不建议只替换其中一个。

## 仓库导航

[任务书](config/ftbquests/quests) · [游戏配置](config) · [模组清单](mods) · [资源包](resourcepacks) · [构建流程](.github/workflows/pack.yml) · [致谢与来源](CREDITS.md)

本仓库管理整合包本身。机器、配方、思索场景与性能优化的源码在 [SFTCore](https://github.com/LeoDreamer2004/SFTCore)。
