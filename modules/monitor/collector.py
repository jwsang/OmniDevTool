import time
import paramiko
import threading
from PySide6.QtCore import QObject, Signal
from core.thread_pool import async_helper

class SystemCollector(QObject):
    """
    系统指标采集器
    通过 SSH 定期读取 /proc 文件系统，计算 CPU/内存/网络 指标。
    """
    # 信号: (cpu_percent, mem_percent, net_in_kb, net_out_kb)
    stats_received = Signal(float, float, float, float)
    error_occurred = Signal(str)
    
    def __init__(self):
        super().__init__()
        self.client = None
        self._is_running = False
        self._prev_cpu_total = 0
        self._prev_cpu_idle = 0
        self._prev_net_in = 0
        self._prev_net_out = 0
        self._last_time = 0

    def start(self, host, port, username, password):
        """启动采集任务"""
        self._is_running = True
        async_helper.run_async(
            self._collection_loop,
            host=host, port=port, username=username, password=password
        )

    def stop(self):
        """停止采集"""
        self._is_running = False
        if self.client:
            try:
                self.client.close()
            except:
                pass

    def _collection_loop(self, host, port, username, password):
        """采集主循环"""
        try:
            self.client = paramiko.SSHClient()
            self.client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            self.client.connect(host, port, username, password, timeout=5)
            
            while self._is_running:
                # 组合命令减少网络 RTT：一次性读取 stat, meminfo, net/dev
                cmd = "cat /proc/stat; echo '---'; cat /proc/meminfo; echo '---'; cat /proc/net/dev"
                stdin, stdout, stderr = self.client.exec_command(cmd)
                output = stdout.read().decode('utf-8')
                
                if output:
                    self._parse_and_emit(output)
                
                time.sleep(1) # 1秒采集一次
                
        except Exception as e:
            self.error_occurred.emit(str(e))
        finally:
            self.stop()

    def _parse_and_emit(self, output):
        """解析命令输出"""
        try:
            parts = output.split('---')
            if len(parts) < 3:
                return

            stat_raw = parts[0].strip()
            mem_raw = parts[1].strip()
            net_raw = parts[2].strip()

            # 1. 解析 CPU
            # cpu  234 12 342 54323 ...
            cpu_line = [line for line in stat_raw.split('\n') if line.startswith('cpu ')][0]
            fields = [float(x) for x in cpu_line.split()[1:]]
            total_time = sum(fields)
            idle_time = fields[3] # 第4列是 idle

            # 计算差值
            diff_total = total_time - self._prev_cpu_total
            diff_idle = idle_time - self._prev_cpu_idle
            
            cpu_usage = 0.0
            if diff_total > 0:
                cpu_usage = 100.0 * (1.0 - diff_idle / diff_total)
            
            self._prev_cpu_total = total_time
            self._prev_cpu_idle = idle_time

            # 2. 解析 Memory
            # MemTotal:        8000000 kB
            # MemAvailable:    4000000 kB (CentOS 7+)
            mem_map = {}
            for line in mem_raw.split('\n'):
                if ':' in line:
                    key, val = line.split(':')
                    mem_map[key] = int(val.split()[0]) # kB
            
            mem_total = mem_map.get('MemTotal', 1)
            # MemAvailable 比 MemFree 更准确，如果没有则回退到 MemFree
            mem_avail = mem_map.get('MemAvailable', mem_map.get('MemFree', 0))
            mem_usage = 100.0 * (1.0 - mem_avail / mem_total)

            # 3. 解析 Network (eth0 or ens*)
            # Inter-|   Receive ... |  Transmit
            #  face |bytes ...      |bytes ...
            #     lo: ...
            #   eth0: 1234 ...       5678 ...
            net_in = 0
            net_out = 0
            for line in net_raw.split('\n'):
                if ':' in line and 'lo' not in line: # 忽略 lo 回环
                    data = line.split(':')[1].split()
                    net_in += int(data[0])
                    net_out += int(data[8])
            
            # 计算速率 (KB/s)
            now = time.time()
            dt = now - self._last_time if self._last_time > 0 else 1.0
            
            rx_rate = (net_in - self._prev_net_in) / 1024.0 / dt
            tx_rate = (net_out - self._prev_net_out) / 1024.0 / dt
            
            if rx_rate < 0: rx_rate = 0 # 处理溢出或重启情况
            if tx_rate < 0: tx_rate = 0

            self._prev_net_in = net_in
            self._prev_net_out = net_out
            self._last_time = now

            # 发送信号
            self.stats_received.emit(cpu_usage, mem_usage, rx_rate, tx_rate)

        except Exception as e:
            print(f"Parse error: {e}")
