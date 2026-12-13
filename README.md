# BMW M4 Competition · G82

Brooklyn Grey BMW M4 Competition (G82) for Blender 5.3. Includes editable models, Python source and a 48-frame offline viewer.

[下载完整项目 · Download ZIP](https://github.com/hang0611-code/bmw-m4-g82-blender/archive/refs/heads/main.zip) · [建模源码 · Source](src) · [使用许可 · Licenses](LICENSE.md)

布鲁克林灰金属漆（C4P）双门轿跑的 Blender 外观模型。车身、玻璃与饰条、前脸、尾部和轮组分组管理，方便单独调整。

![布鲁克林灰 M4 前侧视角](M4-Front.webp)

## 打开项目

| 用途 | 文件 | 操作 |
| --- | --- | --- |
| 继续建模 | [G82-Car-Only.blend](G82-Car-Only.blend) | 最新纯车版。仅保留车辆，便于并入其他场景。 |
| 渲染静帧 | [G82-Brooklyn-Grey-Clean.blend](G82-Brooklyn-Grey-Clean.blend) | 用 Blender 5.3 打开，按 F12 渲染透明背景图。环境贴图已打包，场景包含 16 台相机。 |
| 360° 看车 | [G82-Clean-360.html](G82-Clean-360.html) | 下载文件后用浏览器打开。左右拖动查看 48 帧环视，选择 8 个静帧视角检查细节，双击放大。可离线使用。 |

整套下载可选 **Code → Download ZIP**，解压后打开对应文件。预览图与看车页来自渲染工程，单独编辑纯车版后，预览不会自动更新。

## 侧面与细节

![M4 正侧面](M4-Matched.webp)

| 前机盖曲面 | 后侧全车 |
| --- | --- |
| ![机盖与前标](M4-Bonnet.webp) | ![车尾与轮拱](M4-Rear.webp) |

## 从源码生成渲染工程

[src/clean.py](src/clean.py) 和 [src/geometry.py](src/geometry.py) 是渲染工程内嵌脚本的独立副本。使用 Blender 5.3，在项目根目录新建 `outputs/G82-Clean` 文件夹，再运行以下命令。脚本按本项目的 NVIDIA OptiX 环境配置，其他设备请先调整脚本中的 Cycles 设备设置。

```sh
blender --background --factory-startup --python src/clean.py -- --build-only
```

生成的工程保存在 `outputs/G82-Clean`，不包含纯车版后续的手动编辑。去掉 `--build-only` 会继续渲染静帧和环视序列。

## 使用许可

- 模型和渲染图（包括看车页内嵌图片）采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh-hans)。可修改、分享和商用。分享时请署名、附上来源和许可链接，改动过的作品请注明修改。
- Python 脚本和看车页代码采用 [MIT](LICENSE-MIT)。分发代码或其主要部分时，请保留版权及许可声明。

署名示例：[BMW M4 Competition · G82](https://github.com/hang0611-code/bmw-m4-g82-blender) 由 hang0611-code 制作，采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 许可。

授权仅涵盖作者有权许可的部分，不包含 BMW 商标、车标等第三方权利。详见 [LICENSE.md](LICENSE.md)。

## 参考与署名

模型依据 [BMW 公开资料](https://www.press.bmwgroup.com/asia/article/detail/T0324151EN/) 和照片制作，属于个人外观建模作品，未按原厂 CAD 数据校验。

环境光使用 Greg Zaal 的 [Portland Landing Pad](https://polyhaven.com/a/portland_landing_pad)（Poly Haven，CC0），通过 Blender 自带的 city.exr 打包进渲染工程。
