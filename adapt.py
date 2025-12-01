import psutil
import platform
import os
import json
from datetime import datetime
import socket
import threading
import time
from pathlib import Path

class SystemMonitor:
    def __init__(self, log_dir="system_logs"):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(exist_ok=True)
        self.setup_logging()
        
    def setup_logging(self):
        """Set up logging directory and initial log file"""
        self.log_file = self.log_dir / f"system_monitor_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
        self.log("System monitoring started")
        
    def log(self, message, level="INFO"):
        """Log messages with timestamp"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] {level.upper()}: {message}\n"
        
        with open(self.log_file, 'a') as f:
            f.write(log_entry)
            
    def get_system_info(self):
        """Collect basic system information"""
        try:
            info = {
                "timestamp": datetime.now().isoformat(),
                "system": {
                    "hostname": socket.gethostname(),
                    "os": f"{platform.system()} {platform.release()}",
                    "version": platform.version(),
                    "machine": platform.machine(),
                    "processor": platform.processor(),
                },
                "cpu": {
                    "cores": psutil.cpu_count(logical=False),
                    "threads": psutil.cpu_count(logical=True),
                    "usage": psutil.cpu_percent(interval=1, percpu=True)
                },
                "memory": {
                    "total": round(psutil.virtual_memory().total / (1024 ** 3), 2),  # GB
                    "available": round(psutil.virtual_memory().available / (1024 ** 3), 2),
                    "used": round(psutil.virtual_memory().used / (1024 ** 3), 2),
                    "percent": psutil.virtual_memory().percent
                },
                "disk": {
                    "total": round(psutil.disk_usage('/').total / (1024 ** 3), 2),
                    "used": round(psutil.disk_usage('/').used / (1024 ** 3), 2),
                    "free": round(psutil.disk_usage('/').free / (1024 ** 3), 2),
                    "percent": psutil.disk_usage('/').percent
                },
                "network": {
                    "hostname": socket.gethostname(),
                    "ip": socket.gethostbyname(socket.gethostname()),
                    "connections": self.get_active_connections()
                }
            }
            return info
        except Exception as e:
            self.log(f"Error collecting system info: {str(e)}", "ERROR")
            return None

    def get_active_connections(self):
        """Get active network connections"""
        try:
            connections = []
            for conn in psutil.net_connections(kind='inet'):
                if conn.status == 'ESTABLISHED':
                    connections.append({
                        "local": f"{conn.laddr.ip}:{conn.laddr.port}",
                        "remote": f"{getattr(conn.raddr, 'ip', '')}:{getattr(conn.raddr, 'port', '')}",
                        "status": conn.status,
                        "pid": conn.pid
                    })
            return connections
        except Exception as e:
            self.log(f"Error getting connections: {str(e)}", "ERROR")
            return []

    def monitor_resources(self, interval=60):
        """Monitor system resources at specified interval"""
        try:
            while True:
                info = self.get_system_info()
                if info:
                    self.log(json.dumps(info, indent=2))
                    print(f"System monitoring active. Next update in {interval} seconds...")
                time.sleep(interval)
        except KeyboardInterrupt:
            self.log("Monitoring stopped by user")
        except Exception as e:
            self.log(f"Monitoring error: {str(e)}", "ERROR")

def main():
    print("=== System Monitoring Tool ===")
    print("This tool collects system information for monitoring purposes.")
    print("All data is stored locally and requires user consent.")
    print("Press Ctrl+C to stop monitoring\n")
    
    monitor = SystemMonitor()
    
    try:
        # Initial system info
        print("Collecting initial system information...")
        info = monitor.get_system_info()
        print(f"Monitoring system: {info['system']['hostname']} ({info['system']['os']})")
        print(f"CPU Cores: {info['cpu']['cores']} | Memory: {info['memory']['total']}GB")
        print(f"Log file: {monitor.log_file.absolute()}")
        print("\nStarting continuous monitoring...")
        
        # Start monitoring
        monitor.monitor_resources(interval=300)  # 5 minutes interval
        
    except Exception as e:
        monitor.log(f"Fatal error: {str(e)}", "CRITICAL")
        print(f"An error occurred. Check the log file for details: {monitor.log_file}")

if __name__ == "__main__":
    main()