基于 ROS2 与 YOLOv11 的 CARLA 自动驾驶系统

本项目是一个基于 ROS2 Humble 和 CARLA 模拟器的全栈自动驾驶原型系统。实现了从环境感知、定位到路径决策的闭环逻辑。
🛠️ 环境要求

    操作系统: Ubuntu 22.04 LTS

    ROS 版本: ROS2 Humble

    Python 版本: 系统原生 Python 3.10 (⚠️ 禁止使用 Conda 环境运行)

    模拟器: CARLA 0.9.16

    依赖库:
    Bash

    /usr/bin/python3 -m pip install ultralytics numpy==1.26.4 opencv-python carla

📦 项目模块说明

    manual_control.py: 核心数据桥接器，负责生成特斯拉 Model 3、挂载 RGB 相机并将图像发布至 ROS2 话题。

    perception_pkg: 使用 YOLOv11 进行实时目标检测，输出障碍物距离和位置特征。

    localization_pkg: 获取车辆在世界坐标系中的实时位姿。

    decision_pkg: 根据感知结果计算目标速度（遇障停车，无障巡航）。

    planning_pkg: 执行层，将决策指令转换为车辆控制信号。

🚀 运行指南
1. 启动 CARLA 模拟器

首先启动你的 CARLA 服务端。
2. 编译项目

在工作空间根目录下执行：
Bash

colcon build --symlink-install
source install/setup.bash

3. 依次启动各节点 (需开启多个终端)

    注意：每个终端运行前请确保已执行 conda deactivate 退出虚拟环境。

    终端 1: 数据桥接与车辆生成
    Bash

    python3 manual_control.py

    终端 2: 感知模块
    Bash

    ros2 run perception_pkg perception_node

    终端 3: 定位模块
    Bash

    ros2 run localization_pkg localization_node

    终端 4: 决策与规划模块
    Bash

    ros2 run decision_pkg decision_node
    ros2 run planning_pkg planning_node

🛠️ 踩坑记录与调试经验 (Troubleshooting)

在本项目开发过程中，遇到了典型的自动驾驶系统集成问题。以下是核心问题的复盘，这些经验对于处理 ROS2 环境下的多库冲突具有参考价值：
1. Python 环境冲突：Conda vs. 系统原生

问题描述： 运行感知节点时，报错 AttributeError: _ARRAY_API not found。

原因分析：

    版本不匹配：ROS2 Humble 是基于 Ubuntu 22.04 的原生 Python 3.10 编译的，而 Conda 环境使用了 Python 3.13。

    C++ 扩展冲突：cv_bridge 的底层 C++ 代码在编译时链接了特定版本的 NumPy 接口，当 Python 解释器在 Conda 路径下加载了不兼容的 NumPy 2.x 时，导致二进制接口失效。

解决方法：

    物理隔离：完全退出 Conda 环境 (conda deactivate)。

    版本对齐：强制将系统原生环境的 NumPy 降级至 1.26.4，以适配 cv_bridge 的 C++ 绑定。

    路径锁定：在运行节点时明确使用 /usr/bin/python3，确保加载正确的 site-packages。

2. YOLO 与 OpenCV 的依赖“死循环”

问题描述： 降级 NumPy 后，ultralytics (YOLO) 或最新版的 opencv-python 会因依赖关系强制将 NumPy 升回 2.x。

原因分析： 最新版 OpenCV 4.10+ 默认将 NumPy 2.x 设为硬性依赖。

解决方法：

    通过手动指定版本进行安装：pip install "numpy<2.0.0" "opencv-python<4.9.0"。

    这种“降级兼容”策略确保了深度学习模型能够运行，同时不破坏 ROS2 基础组件的稳定性。

3. 数据链路断路：感知节点“无响应”

问题描述： 节点启动后既不报错也不打印信息，且没有 YOLO 窗口。

原因分析：

    话题名称不一致：CARLA 模拟器发布的图像话题名为 /carla/camera/image，而代码中误写为 /carla/ego_vehicle/...。

    OpenCV 渲染机制：缺少 cv2.waitKey(1)，导致 GUI 线程无法刷新。

解决方法：

    使用 ros2 topic list 实时对比话题名。

    使用 ros2 topic hz 验证数据源频率。

    在 img_callback 中加入“心跳打印”日志，快速定位是数据源问题还是处理逻辑问题。

🌟 总结：我学到了什么？

    环境洁癖：在做机器人/自动驾驶项目时，环境一致性高于一切。不要轻易在 ROS 环境中使用 Conda，除非你对环境变量有极强的控制力。

    数据驱动调试：不要盲目猜 Bug。先看话题（Topic），再看频率（Hz），最后看代码逻辑。

    解耦思想：通过编写独立的 manual_control.py，我学会了如何将模拟器（数据源）与算法（处理端）解耦，这在实际工程开发中非常重要。

