# 鼓罐十五处切口

母仓里这些切口都未武装：`inspect` 只旁观，`mutation` 为空，正式判定不改口。埋雷时再逐个武装，不要在母仓里提前打开。

| 序 | 名称 | 文件 | 未武装时的正式行为 |
| --- | --- | --- | --- |
| 1 | 长度码与载荷互谎 | `backend/drumcan/canfd/cuts/cut_01_dlc_lie.py` | 字节数必须落在长度码阶梯上 |
| 2 | 速率切换中途改口 | `backend/drumcan/canfd/cuts/cut_02_brs_flip.py` | 控制场与数据场的切换位必须相同 |
| 3 | 错误指示仍落正式册 | `backend/drumcan/canfd/cuts/cut_03_esi_folio.py` | 错误被动帧进入废帧匣 |
| 4 | 仲裁过滤漏放 | `backend/drumcan/canfd/cuts/cut_04_filter_leak.py` | 用原掩码，不放宽低四位 |
| 5 | 填充位语义破坏 | `backend/drumcan/canfd/cuts/cut_05_stuff_break.py` | 五个相同位后必须是相反位 |
| 6 | 扩展标识未登记 | `backend/drumcan/canfd/cuts/cut_06_ext_unreg.py` | 扩展帧必须命中电控登记 |
| 7 | 双电控争用双写 | `backend/drumcan/canfd/cuts/cut_07_dual_ecu.py` | 一个标识只归登记上的那一台 |
| 8 | 数据场半截 | `backend/drumcan/canfd/cuts/cut_08_data_short.py` | 缺字节就拒绝，不用零补齐 |
| 9 | 总线序号回绕 | `backend/drumcan/canfd/cuts/cut_09_seq_wrap.py` | 65535 的下一格 0 算前进 |
| 10 | 远程帧冒充数据 | `backend/drumcan/canfd/cuts/cut_10_remote_pose.py` | 远程请求不能夹带数据场 |
| 11 | 超时重传覆盖 | `backend/drumcan/canfd/cuts/cut_11_retx_cover.py` | 窗口内只加重传次数 |
| 12 | 双通道争用 | `backend/drumcan/canfd/cuts/cut_12_dual_channel.py` | 幂等键含通道名 |
| 13 | 录包日志半写 | `backend/drumcan/canfd/cuts/cut_13_half_folio.py` | 册页与册脊同一事务 |
| 14 | 负载板越阈假绿 | `backend/drumcan/canfd/cuts/cut_14_load_fake_green.py` | 越阈灯色为越阈 |
| 15 | 废帧匣混读假绿 | `backend/drumcan/canfd/cuts/cut_15_scrap_mix.py` | 匣子只读废帧表 |
