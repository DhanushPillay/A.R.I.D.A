import platform
import psutil
from datetime import datetime


class SystemHandler:
    def get_time(self) -> str:
        now = datetime.now()
        return f"It's {now.strftime('%I:%M %p')} right now."

    def get_date(self) -> str:
        now = datetime.now()
        return f"Today is {now.strftime('%A, %B %d, %Y')}."

    def get_datetime(self) -> str:
        now = datetime.now()
        return f"It's {now.strftime('%I:%M %p')} on {now.strftime('%A, %B %d, %Y')}."

    def get_system_info(self) -> str:
        try:
            system = platform.system()
            release = platform.release()
            version = platform.version()
            machine = platform.machine()
            processor = platform.processor() or "Unknown"

            ram = psutil.virtual_memory()
            ram_gb = ram.total / (1024**3)
            ram_used = ram.used / (1024**3)
            ram_percent = ram.percent

            cpu_percent = psutil.cpu_percent(interval=1)
            cpu_count = psutil.cpu_count()

            disk = psutil.disk_usage("/")
            disk_total = disk.total / (1024**3)
            disk_used = disk.used / (1024**3)
            disk_percent = disk.percent

            info = f"""
System Information:
-------------------
OS: {system} {release}
Version: {version}
Architecture: {machine}
Processor: {processor}

CPU:
----
Cores: {cpu_count}
Usage: {cpu_percent}%

RAM:
---
Total: {ram_gb:.1f} GB
Used: {ram_used:.1f} GB
Usage: {ram_percent}%

Disk:
-----
Total: {disk_total:.1f} GB
Used: {disk_used:.1f} GB
Usage: {disk_percent}%
"""
            return info.strip()

        except Exception as e:
            return f"Error getting system info: {str(e)}"

    def get_battery_info(self) -> str:
        try:
            battery = psutil.sensors_battery()
            if battery is None:
                return "No battery detected (desktop system)."

            percent = battery.percent
            plugged = "Charging" if battery.power_plugged else "On Battery"
            return f"Battery: {percent}% ({plugged})"

        except Exception:
            return "Unable to read battery information."

    def get_network_info(self) -> str:
        try:
            net_io = psutil.net_io_counters()
            bytes_sent = net_io.bytes_sent / (1024**2)
            bytes_recv = net_io.bytes_recv / (1024**2)

            info = f"""Network Information:
-------------------
Sent: {bytes_sent:.1f} MB
Received: {bytes_recv:.1f} MB"""
            return info.strip()

        except Exception as e:
            return f"Error getting network info: {str(e)}"
