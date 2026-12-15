# 开源来源与许可证

本项目保留 SideStore 的 AGPL-3.0 许可证，见 LICENSE；定位 FFI 适配源于 StikDebug 3.1.13，见 Vendor/StikDebug-LICENSE。原作者声明保留在上游源码中。分发修改后的安装包时，同时向接收者提供对应源码及构建资料。

| 上游 | 固定提交 | 用途 |
|---|---|---|
| https://github.com/SideStore/SideStore | 613382511840fe3a8bcbb604eeb16edee492ce8e | iPadOS 27 系列兼容的账号、签名、自身刷新、数据库 |
| https://github.com/StikDebug/StikDebug | 4bdfc92aa7cebd7a534f1e1ef56415f5727402de | 定位 FFI 及 idevice 库 |
| https://github.com/SideStore/SideSign | 752d1ef602aa792a432ffa1e71646dc1ecf7363c | 签名与 Apple 开发者服务 |
| https://github.com/SideStore/minimuxer | f7799c48a95a09ec4c94a8df58b0a55e0d8bb2bb | 本机设备连接 |

依赖各自的许可证保留在下载后的源码中。Swift Package Manager 的间接依赖沿用上游 Package.resolved，具体版本以云端构建输出为准。完整来源记录在 upstream-lock.json。

公开仓库以固定版本下载脚本和修改覆盖文件组成，构建时还原完整源码。账号、真实 UDID、配对文件、位置收藏和开发者证书不属于公开源码。

0.2.1 对固定 SideSign 增加本地 WebSocket 截止与取消补丁，文件和摘要列入 upstream-lock.json；原始版权和 AGPL 声明保留。

## 0.2.2 DDI preparation

The DDI selection and mounting integration is adapted from pinned StikDebug 3.1.13 (AGPL-3.0); original author notices remain above. Apple developer image assets are obtained from doronz88/DeveloperDiskImage commit 6eae353ae694bda1c421d4a3eee5459ae59c99a1. Exact files, sizes and SHA-256 values are recorded in upstream-lock.json. These Apple-provided binary assets are not covered by this project's AGPL license. No DDI binaries or private pairing/account data are committed to this repository.

Starting with 0.2.5, the build downloads and verifies both pinned DDI sets and includes them unchanged in the IPA under AssistantDDI/personalized and AssistantDDI/cryptex. The installed app verifies their sizes and SHA-256 values again before use, so a device does not need to reach GitHub to prepare the image files. The source archive contains the pinned manifest and reproducible fetching/packaging scripts, not the binary images. Account authentication, Apple personalization services and the LocalDevVPN device tunnel remain separate operations.

Version 0.2.6 pins SideStore develop commit 6133825, SideSign 752d1ef, minimuxer f7799c4, and the SwiftPM Package.resolved SHA-256 recorded in upstream-lock.json. The CI workflow uses the project's established Xcode 26.4 build baseline. These source updates target iPadOS 27.2.1 renewal compatibility; they do not imply that device validation has passed.
