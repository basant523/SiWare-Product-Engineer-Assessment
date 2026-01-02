import sys, json, socket, collections
from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
from PyQt6.QtGui import *
import pyqtgraph as pg
from plyer import notification 

class SensorWorker(QThread):
    data_signal = pyqtSignal(dict)
    def run(self):
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.connect(('127.0.0.1', 65432))
                buffer = ""
                while True:
                    data = s.recv(1024).decode()
                    if not data: break
                    buffer += data
                    while "\n" in buffer:
                        line, buffer = buffer.split("\n", 1)
                        self.data_signal.emit(json.loads(line))
        except Exception as e: print(f"Connection Error: {e}")

class Dashboard(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Si-Ware Production Monitor")
        self.resize(1100, 700)
        self.limits = {"High": 90.0, "Low": 10.0}
        self.history = collections.defaultdict(lambda: collections.deque(maxlen=30))
        
        # UI Setup
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QHBoxLayout(central)
        
        # Table & Log
        left_layout = QVBoxLayout()
        self.table = QTableWidget(5, 4)
        self.table.setHorizontalHeaderLabels(["Sensor", "Value", "Time", "Status"])
        self.sensor_map = {"Temperature": 0, "Pressure": 1, "Vibration": 2, "Speed": 3, "Optical": 4}
        left_layout.addWidget(QLabel("Live Sensor Table"))
        left_layout.addWidget(self.table)
        
        self.log = QListWidget()
        left_layout.addWidget(QLabel("Alarm Log"))
        left_layout.addWidget(self.log)
        
        # Plotting
        self.plot_widget = pg.PlotWidget(title="Real-Time Data (Last 15s)")
        self.curves = {name: self.plot_widget.plot(pen=pg.mkPen(width=2)) for name in self.sensor_map}
        
        main_layout.addLayout(left_layout, 1)
        main_layout.addWidget(self.plot_widget, 1)

        # Worker
        self.worker = SensorWorker()
        self.worker.data_signal.connect(self.update_ui)
        self.worker.start()

    def update_ui(self, data):
        row = self.sensor_map[data['name']]
        val = data['value']
        
        # Table Updates [cite: 27-33]
        self.table.setItem(row, 0, QTableWidgetItem(data['name']))
        self.table.setItem(row, 1, QTableWidgetItem(str(val)))
        self.table.setItem(row, 2, QTableWidgetItem(data['timestamp']))
        
        # Alarm Logic [cite: 44-52]
        is_alarm = val > self.limits["High"] or data['status'] == "Faulty"
        color = QColor(255, 0, 0, 100) if is_alarm else QColor(255, 255, 255)
        
        for i in range(4):
            item = self.table.item(row, i)
            if item: item.setBackground(color)
            
        if is_alarm:
            self.log.insertItem(0, f"[{data['timestamp']}] {data['name']} ALARM: {val}")
            notification.notify(title="Process Alert", message=f"{data['name']} critical!")

        # Plot Update [cite: 34]
        self.history[data['name']].append(val)
        self.curves[data['name']].setData(list(self.history[data['name']]))

if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = Dashboard()
    win.show()
    sys.exit(app.exec())