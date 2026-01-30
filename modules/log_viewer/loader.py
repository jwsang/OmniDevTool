import mmap
import os
from PySide6.QtCore import QObject, Signal
from core.thread_pool import async_helper

class LogLoader(QObject):
    """
    大文件日志加载器
    使用 mmap 实现零拷贝读取，支持后台构建行索引。
    """
    # 进度信号: (current_lines, total_bytes_scanned)
    indexing_progress = Signal(int, int)
    # 索引完成信号: (total_lines)
    indexing_finished = Signal(int)
    
    def __init__(self):
        super().__init__()
        self.file_path = None
        self.file_obj = None
        self.mm = None
        self.line_offsets = [] # 存储每行的起始字节偏移量 [0, 120, 245, ...]
        self._is_indexing = False

    def load_file(self, path):
        """打开文件并开始建立索引"""
        self.close_file()
        
        if not os.path.exists(path):
            return False
            
        self.file_path = path
        self.file_obj = open(path, "rb")
        
        # 建立 mmap
        # Windows 下 access=mmap.ACCESS_READ
        try:
            self.mm = mmap.mmap(self.file_obj.fileno(), 0, access=mmap.ACCESS_READ)
        except ValueError:
            # 空文件处理
            self.mm = None
            
        # 异步构建索引
        self._is_indexing = True
        self.line_offsets = [0]
        async_helper.run_async(self._build_index)
        return True

    def _build_index(self):
        """后台构建行索引"""
        if not self.mm:
            self.indexing_finished.emit(0)
            return

        total_size = self.mm.size()
        current_pos = 0
        
        # 逐行扫描换行符
        # 优化: 每次读取 1MB 块进行 find 查找，比逐字节快得多
        while self._is_indexing and current_pos < total_size:
            pos = self.mm.find(b'\n', current_pos)
            if pos == -1:
                break
            
            next_start = pos + 1
            if next_start < total_size:
                self.line_offsets.append(next_start)
            
            current_pos = next_start
            
            # 每 10000 行发送一次进度
            if len(self.line_offsets) % 10000 == 0:
                self.indexing_progress.emit(len(self.line_offsets), current_pos)
                
        self.indexing_finished.emit(len(self.line_offsets))

    def get_line(self, line_idx):
        """获取指定行的原始字节内容"""
        if not self.mm or line_idx < 0 or line_idx >= len(self.line_offsets):
            return b""
            
        start = self.line_offsets[line_idx]
        
        if line_idx == len(self.line_offsets) - 1:
            # 最后一行
            end = self.mm.size()
        else:
            end = self.line_offsets[line_idx + 1]
            
        # 读取并去掉换行符
        line = self.mm[start:end]
        return line.rstrip(b'\r\n')

    def close_file(self):
        """关闭文件释放资源"""
        self._is_indexing = False
        if self.mm:
            self.mm.close()
            self.mm = None
        if self.file_obj:
            self.file_obj.close()
            self.file_obj = None
        self.line_offsets = []

    def get_line_count(self):
        return len(self.line_offsets)
