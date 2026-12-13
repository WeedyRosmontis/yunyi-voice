# 云依 C1 · 本地配音室

[听一句云依](https://raw.githubusercontent.com/WeedyRosmontis/yunyi-voice/main/preview.wav)　·　[下载配音室](https://github.com/WeedyRosmontis/yunyi-voice/releases/latest/download/Yunyi-Studio.zip)　·　[只下载音色](https://github.com/WeedyRosmontis/yunyi-voice/releases/latest/download/Yunyi-C1.zip)

> 每天打开新对话，她都在这里等我。

这是[《千千工作台篇》](https://www.bilibili.com/video/BV1C8yPz5EcF)里的普通话配音。上面这句用本仓库重新合成，保留干声，方便判断是否适合你的文案。

## 第一次配音

1. 下载 **Yunyi-Studio.zip**，完整解压到可写目录。Windows 推荐解压到路径较短的位置。
2. Windows 10/11 x64 双击 **Start.cmd**。Linux x86_64 在解压目录运行 `bash start.sh`，需要 curl、tar 和 sha256sum。启动脚本优先用已有的 uv，否则从 GitHub 下载并校验本地副本。uv 会准备 Python 3.12 和独立环境。
3. 保留启动窗口，等待浏览器打开。若未自动打开，复制窗口里以 `http://127.0.0.1` 开头的网址到浏览器。
4. 在左侧输入台词，点 **生成配音**。右侧可试听并下载 WAV。每次生成也会在 **outputs** 文件夹留下独立文件。用完在启动窗口按 Ctrl+C 退出。

首次启动和首次合成需要联网。模型约 2.5 GB，另需下载 Python 和依赖，建议预留 10 GB 磁盘空间。默认使用 CPU，无需显卡或 API Key。模型和依赖缓存齐全后可离线使用。配音稿在本机处理，界面只监听本机地址。

## 已有语音合成工具

下载 **Yunyi-C1.zip**，解压后选择支持参考音频的 [Qwen3-TTS Base](https://huggingface.co/Qwen/Qwen3-TTS-12Hz-0.6B-Base)，打开 Voice Clone。不同软件的字段名称可能有差异。

| 字段 | 填什么 |
| --- | --- |
| 参考音频 / Reference audio | `reference.wav`，7.2 秒、48 kHz、单声道 |
| 参考文本 / Reference text | 窗外的雨已经停了。你若还记得那首歌，今晚，我想再轻轻唱给你听。 |
| 合成文本 / Text | 自己希望云依说的话 |
| 语言 | 中文 |
| 仅声纹 / x-vector only | 关闭 |

`voice.json` 记录了本工具的参数。其他软件可以手动填写上表，无需导入 JSON。音色包不含模型权重。

## 怎样读得更自然

每行写一个意思完整的短句，建议 15 至 30 字。逗号控制句内节奏，换行添加段间停顿。默认 350 毫秒。单次最多 1200 字，超过 36 字的行会自动拆分。数字、特殊符号和英文缩写可以改成希望听到的读法。遇到尾音截断，先把那句单独拆短重试。

例如，把下面两行直接粘进配音稿。

```text
每天打开新对话，她都在这里等我。
点一下输入框，光点就从四周慢慢亮起来。
```

## 命令行和本地模型

已安装 uv 时，在项目目录运行以下命令。Windows 也可以在首次启动成功后直接用 `.venv\Scripts\python.exe yunyi.py --file example.txt`。

```sh
uv run --frozen --python 3.12 python yunyi.py --text "下次见啦。"
uv run --frozen --python 3.12 python yunyi.py --file example.txt --pause 450
```

- **模型下载中断**　恢复网络后重新点生成。已经缓存完整的文件会复用。若无法访问 Hugging Face，可在其他机器下载[指定模型版本](https://huggingface.co/Qwen/Qwen3-TTS-12Hz-0.6B-Base/tree/5d83992436eae1d760afd27aff78a71d676296fc)，保留 speech_tokenizer 子目录。
- **指定模型目录**　Windows 在解压目录的命令提示符执行 `set "YUNYI_MODEL=D:\Models\Qwen3-TTS-12Hz-0.6B-Base"` 后运行 `Start.cmd`。Linux 使用 `YUNYI_MODEL=/path/to/model bash start.sh`。请换成实际路径。
- **安装卡住**　检查能否访问 GitHub、PyPI 和 PyTorch 下载站。已装 uv 时可直接运行 `uv run --frozen --python 3.12 python yunyi.py`。CPU 模式下没有 flash-attn 属正常情况。Linux 测试中即使显示缺少 SoX，仍可用这份 WAV 完成合成。
- **校验**　运行 `python -m unittest` 可检查参考音频、台词和分段。运行时还会核对两份模型权重的 SHA-256。

## 音色来源

云依 C1 是用 VoxCPM2 设计的合成角色音色。参考音频已完成音高处理，无需再调高。视频配音使用 [Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS) 的 0.6B Base 模型、FP32、种子 42。不同硬件与依赖版本的结果可能略有不同。

欢迎用云依生成自己的旁白、视频或个人项目配音。建议在作品说明中标注「AI 配音 · 云依 C1」。本项目由 WeedyRosmontis 分享，与上游官方无隶属关系。模型和依赖遵循各自的许可。

相关项目　[千千 · Qwen Code 主题](https://github.com/WeedyRosmontis/qianqian-for-qwen-code)
