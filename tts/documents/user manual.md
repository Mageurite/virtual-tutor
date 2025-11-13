# **Virtual Tutor: Personalised AI Teaching Assistant**

## **项目简介（Project Overview）**

Virtual Tutor 是一个面向 COMP9331/3331 网络课程的 AI 教学助手，支持文本和语音交互，并具备同步嘴型的视频反馈功能。它基于大型语言模型（LLM）、检索增强生成（RAG）、语音识别（ASR）、语音合成（TTS）和唇形同步技术，提供随时随地的个性化教学支持。

### Scope

The project will provide a customizable AI teaching assistant software driven by RAG and multimodal interaction to provide students with personalized and adaptive learning support. This project will start on June 21, 2025, and end on August 7, 2025. The software will include student interface supports interaction with the virtual tutor (AI avatar) via text and voice; admin interface supports uploading course materials and managing virtual tutors; LLM model that integrates RAG functions; interactive module that supports TTS, ASR & 3D avatar; complete backed module with documentation. This project will only include the development of the software.

## **Quick Start**

### 系统要求

| **项目** | **要求**                              |
| -------- | ------------------------------------- |
| 操作系统 | 任意现代浏览器（Web）                 |
| 浏览器   | Chrome / Edge / Firefox（推荐最新版） |
| 网络连接 | 稳定网络，访问后端服务                |
| 其他     | 麦克风（用于语音输入）                |

### 访问方式

打开浏览器访问：[1234567]()

### 界面介绍（UI Overview）

#### 1. 用户主页

【截图】

| **区域**     | **功能描述**                                      |
| ------------ | ------------------------------------------------- |
| 输入框       | 支持键入问题或命令                                |
| chat区域     | 查看当前会话与虚拟tutor对话的内容                 |
| 语音按钮     | 长按或点击启用语音识别输入                        |
| 视频区域     | 显示 AI 助教同步嘴型的视频回应，进行tutor形象选择 |
| 聊天记录窗口 | 显示历史对话，手动置顶对话                        |
| 设置菜单     | 切换模式（语音/文本）、语言选择、个人信息管理等   |

#### 2. 管理员主页

【截图】

| **区域**   | **功能描述**                        |
| ---------- | ----------------------------------- |
| 用户管理   | 管理所有的用户数据                  |
| 知识库管理 | 修改RAG背景知识库                   |
| 模型管理   | 管理或切换TTS/ASR/Lip-sync/LLMs模型 |
|            |                                     |

## **How to Use**

### 文本交互

1.  在输入框输入问题，如：“who are the tutors”
2.  点击发送按钮或按 Enter
3.  系统返回文本回答，并同步显示嘴型视频（如启用）

### 语音交互（可选）

1.  点击麦克风图标，开始说话
2.  语音自动转换为文字，并由 AI 回答
3.  回答以文字+语音或视频方式呈现

### 视频输出（可选）

-   如果开启了视频模式，回答将使用唇形同步技术生成带口型动画的 AI 助教视频。
-   AI 助教将朗读右侧chat区域的问题回复

## **Example Cases**

### 示例 1：文本问答

（用户文本）：Explain TCP 3-way handshake.
（文字回应 + 视频）：The TCP 3-way handshake involves SYN, SYN-ACK, and ACK packets to establish a connection...

### 示例 2：语音问答

（用户语音）：“What is packet loss?”
（文字回应 + 视频）：“Packet loss occurs when packets are dropped in transit due to congestion or errors.”

### 示例 3：上下文相关提问

（用户文本）：What is the purpose of sliding window in TCP?
（文字回应 + 视频，结合上下文）：“The sliding window allows multiple packets to be sent before receiving acknowledgements…”

## **常见问题（FAQ）**

| **问题**                | **解答**                                                   |
| ----------------------- | ---------------------------------------------------------- |
| Q: 麦克风无法使用？     | 请确保浏览器授权麦克风访问，并检查系统设置。               |
| Q: 回答不准确或不相关？ | 本系统仅基于导入课程知识库，如未涵盖相关内容会影响准确性。 |
| Q: 视频口型对不上？     | 有时语音生成和动画渲染不同步，刷新页面或等待数秒可解决。   |

## **限制与注意事项（Known Limitations）**

-   回答仅基于课程资料构建的知识库（COMP9331/9331），不适合通用知识问答；
-   语音识别受限于环境噪音，可能导致识别错误；
-   响应时间受后端模型推理速度影响，首次调用可能稍慢；
-   视频嘴型同步属于增强体验模块，如未启用不影响使用核心功能。

## **联系与反馈（Feedback & Support）**

-   项目团队邮箱：virtualtutor-support@example.com
-   GitHub Issues（如开源）：https://github.com/yourrepo/virtual-tutor/issues
-   提交反馈表单：https://forms.gle/your-form-link

## **附录（Optional）**

### **演示视频**

-   观看地址：[点击观看](https://your-demo-video-url.com)