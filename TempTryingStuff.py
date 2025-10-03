from version3 import Data_Interpretation as Data
import pyqtgraph as pg
from PyQt6 import QtGui, QtCore,QtWidgets
from PyQt6.QtGui import QAction, QKeySequence
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QMainWindow, QApplication
import sys

class App(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()

        #UI setup
        self.plot_graph = pg.PlotWidget()
        self.setFixedSize(1000,600)
        self.setCentralWidget(self.plot_graph)
        self.plot_graph.setBackground("k")
        pen = pg.mkPen(color = (255,0,0))

        #Title and Labels
        self.plot_graph.setTitle("Real-Time Potential", color = "w", size = "20pt")
        style = {"color" : "green" , "font-size" : "18px"}
        self.plot_graph.setLabel("left", "Voltage(V)", **style)
        self.plot_graph.setLabel("bottom", "Time(s)", **style)
        self.plot_graph.addLegend()
        self.plot_graph.showGrid(x = True, y = True)

        #initialize x and y axis
        self.time = [0] * Data.LENGTH
        self.voltage = [0] * Data.LENGTH
        #counters for updating list
        self.initialYcounter = 0
        self.initialXcounter = 0

        #Line reference
        self.line = self.plot_graph.plot(
        self.time, # x axis
        self.voltage, # y axis
        name="avg dt", #name of line        
        pen=pen,    #color of line
        symbol="o",  # symbol of each point
        symbolSize=5, 
        symbolBrush="b",
        )

        #Range of y axis
        self.plot_graph.setYRange(0,5)

        #Updating rate setup
        self.timer = QtCore.QTimer()
        self.timer.setInterval(Data.updatingTimePeriod)
        self.timer.timeout.connect(self.loop)
        self.timer.start()

        #Time measurement
        self.clock = QtCore.QElapsedTimer()
        self.clock.start()
        self.previous_time = self.clock.elapsed()


        #Different Action Keys
        self.exit_action = QAction("Exit", self)
        self.pause_action = QAction("Pause", self)
        #Key-Shortcuts
        self.exit_action.setShortcut(QKeySequence(Qt.Key.Key_Escape)) #Esc to Escape
        self.pause_action.setShortcut(QKeySequence(Qt.Key.Key_Space)) # Space to pause
        #Action Triggered
        self.exit_action.triggered.connect(self.close)
        self.pause_action.triggered.connect(self.pause)
        #Add them
        self.addAction(self.exit_action)
        self.addAction(self.pause_action)

        

    def loop(self):
        time = self.clock.elapsed()
        dt = time - self.previous_time
        previous_time = self.previous_time
        self.previous_time = time
        #Update the list
        counter = 0
        while(Data.check_buffer()):
            voltage = Data.read()
            self.update_Yaxis(voltage)
            counter += 1
        if counter > 0:
            for i in range(0,counter):
                time = previous_time + i * dt /(counter)
                self.update_Xaxis(time/1000)

        #Update plot
        self.line.setData(self.time, self.voltage)

        
        




    def pause(self):
        if self.timer.isActive():
            self.timer.stop()
        else:
            self.timer.start()

    def update_Yaxis(self,voltage):
        if self.initialYcounter < Data.LENGTH:
            self.voltage[self.initialYcounter] = voltage
            self.initialYcounter += 1
        else:
            self.voltage = self.voltage[1:]
            self.voltage.append(voltage)
    def update_Xaxis(self,time):
        if self.initialXcounter < Data.LENGTH:
            self.time[self.initialXcounter] = time
            self.initialXcounter += 1
        else:
            self.time = self.time[1:]
            self.time.append(time)

app = QtWidgets.QApplication(sys.argv)
main= App()
main.show()
sys.exit(app.exec())