# OpenWrt 一机一 IP（DHCP + PBR + WireGuard）参考配置

> 物理架构原则：**USB 数据线（经工业级独立供电 HUB）负责 ADB / scrcpy 控制，WiFi（接入 OpenWrt 软路由）负责上网流量**，控制面与业务网络分离。

## 1. DHCP 绑定 MAC 固定内网 IP (`/etc/config/dhcp`)
```uci
config host
    option name 'phone-01'
    option mac 'AA:BB:CC:DD:EE:01'
    option ip '192.168.10.101'

config host
    option name 'phone-02'
    option mac 'AA:BB:CC:DD:EE:02'
    option ip '192.168.10.102'
```

## 2. 策略路由 PBR 分流 (`/etc/config/pbr`)
将每台手机的固定内网 IP 绑定到对应的独立出口接口（如 `wg_us_01`、`wg_us_02`）：
```uci
config policy
    option name 'phone-01-exit'
    option src_addr '192.168.10.101/32'
    option interface 'wg_us_01'

config policy
    option name 'phone-02-exit'
    option src_addr '192.168.10.102/32'
    option interface 'wg_us_02'
```

## 3. 设备入库对应
在管理后台「设备集群」中为每台手机填写对应的 `lan_ip`（固定内网 IP）和 `exit_ip`（出口 IP），便于运维排查与账号绑定审计。
