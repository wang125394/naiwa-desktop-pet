# 奶蛙桌宠 (Naiwa Desktop Pet)

一只会走过来的黄色果冻小蛙桌宠，用 PyQt5 写的 Windows 桌面宠物程序。

## 功能

- 透明无边框、始终置顶的桌宠窗口，左键拖动，滚轮缩放，右键菜单可调大小 / 置顶 / 变色 / 退出
- 点击桌面上的文件：慢慢走过去 → 侧身用手指指住文件 → 弹框确认 → 张嘴把文件"吃掉"（文件移入回收站）→ 咀嚼 → 打饱嗝 → 大笑 → 跑着抛出桌面
- 点奶蛙本体：播放大笑并晃动
- 把文件拖到奶蛙身上：同样进入吃东西流程
- 每个动作配对应音效（脚步声 / 笑声 / 咀嚼 / 饱嗝 / 破空）

## 目录结构

```
src/pet.py            主程序（单文件）
src/assets/           打包进 exe 的姿态帧与音效
src/frames/           生成的原图（白底，可用 build/matte2.py 重新抠图）
src/ready/            matte2.py 抠图输出
build/                抠图、截图、流程测试等辅助脚本
```

## 运行 / 打包

```bash
pip install pyqt5 pyinstaller pillow numpy
python src/pet.py

python -m PyInstaller --noconfirm --onefile --windowed \
  --icon "src/assets/pet.ico" --add-data "src/assets;assets" \
  --name "奶蛙桌宠" src/pet.py
```

## 说明

桌面图标位置通过 Win32 LVM 接口读取；删除走 `SHFileOperationW`（回收站、可还原）；音效用 `winsound` 在独立线程里播放。
