#Its printing too fast so that the graph isnt even possible.
#So now we ggotta scale the x axis properly according to input

from random import randint
import pyqtgraph as pg
from PyQt6 import QtWidgets, QtGui, QtCore
from PyQt6.QtGui import QAction,QKeySequence
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QMainWindow, QApplication
import sys
from version3 import Data_Interpretation as Data

class App(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        #print(pg.Qt.QT_LIB)

        #UI Setup
        self.plot_graph = pg.PlotWidget()
        self.setFixedSize(1000,600)
        self.setCentralWidget(self.plot_graph)
        self.plot_graph.setBackground("w")
        pen = pg.mkPen(color=(255, 0, 0))

        # Escape key to exit 
        self.exit_action = QAction("Exit", self)
        self.exit_action.setShortcut(QKeySequence(Qt.Key.Key_Escape))
        self.exit_action.triggered.connect(self.close)
        self.addAction(self.exit_action)

        # Space key to Pause
        self.pause = False
        self.pause_action = QAction("Pause", self)
        self.pause_action.setShortcut(QKeySequence(Qt.Key.Key_Space))
        self.pause_action.triggered.connect(self.pauseFunc)
        self.addAction(self.pause_action)
        
        #Plot Title and Labels
        self.plot_graph.setTitle("Potential vs Time", color="b", size="20pt")
        styles = {"color": "red", "font-size": "18px"}
        self.plot_graph.setLabel("left", "Voltage (V)", **styles)
        self.plot_graph.setLabel("bottom", "Time (sec)", **styles)
        self.plot_graph.addLegend()
        self.plot_graph.showGrid(x=True, y=True)
        
        
        #Range of Y-axis
        self.plot_graph.setYRange(0, 5)
        
        
        #y-axis initial data
        self.voltage = [0 for i in range(Data.LENGTH)]
        #self.data2 = [0] * Data.LENGTH
        #X-axis initial data
        self.time = [0] * Data.LENGTH
        self.initialCounterX = 0
        self.initialCounterY = 0
        
        

        # Get a line reference
        self.line = self.plot_graph.plot(
        self.time,
        self.voltage,
        name="avg dt",        
        pen=pen,
        symbol="o",
        symbolSize=5,
        symbolBrush="b",
        )

        #self.line2 = self.plot_graph.plot(
        #self.time,
        #self.data2,
        #name="dt",        
        ##pen=pen,
        #symbol="d",
        #symbolSize=5,
        #symbolBrush="b",
        #)
        
        
        #baiscally runs the update_plot function once in the samplingTimePeriod
        self.timer = QtCore.QTimer()
        self.timer.setInterval(int(Data.updatingTimePeriod)) #Convert to millisecond
        self.timer.timeout.connect(self.update_plot)
        self.timer.start()
        self.lastupdate = QtCore.QTime.currentTime()
        

        #Debug Measurements
        self.startTime = QtCore.QTime.currentTime()
        self.counter = 0
        self.avgdt = 0 

        #Setting the scale of x-axis using user input
        self.time_scale = Data.LENGTH
        #Increase scale by right key
        self.time_scaleUp = QAction("Increase Time Scale", self)
        self.time_scaleUp.setShortcut(QKeySequence(Qt.Key.Key_Right))
        self.time_scaleUp.triggered.connect(self.increaseTimeScale)
        self.addAction(self.time_scaleUp)

        #Decrease scale by left key
        self.time_scaleDown = QAction("Decrease Time Scale", self)
        self.time_scaleDown.setShortcut(QKeySequence(Qt.Key.Key_Left))
        self.time_scaleDown.triggered.connect(self.decreaseTimeScale)
        self.addAction(self.time_scaleDown)

    def update_plot(self):
        #Pause if space is pressed
        if self.pause:
            return
        #Using Time Scale
        Data.LENGTH = self.time_scale

        #Some Time values 
        now = QtCore.QTime.currentTime()
        dt = self.lastupdate.msecsTo(now)
        timeer = self.startTime.secsTo(now)
        self.lastupdate = now
        
        #Calculate FPS
        self.avgdt =  (self.avgdt * self.counter + dt )/(self.counter + 1)
        self.counter += 1
        tx = f"{int(self.avgdt)} {dt} average FPS : {float(1000/(self.avgdt)):.3f} AND instantaneous FPS : {float(1000/dt):.3f}"
        print(f"{timeer}  [PART CalculateFPS]")

        
        #print(self.time)
        
        #Update Y-axis data
        counter2 = 0
        while Data.ser.in_waiting >= 2:
            print("LoopBEGIN")
            voltage = Data.Interpret()
            print(voltage)
            if voltage > 5.0:
                Data.ser.read(1)
            voltage = Data.Interpret()
            if self.initialCounterY < Data.LENGTH - 1:
                self.voltage[self.initialCounterY] = voltage
                self.initialCounterY += 1
                print(self.initialCounterY)
            elif voltage == None:
                continue
            else:
                self.voltage = self.voltage[1:]
                self.voltage.append(voltage)
            print(self.voltage)
            #Update X-axis data (Do it inside so that we can update many values at once)
            #Since we might be taking multiple values and the internal clock will be displaying the same value for that
            #if its the 2nd or 3rd value in the buffer we gotta chnange the value of timeer on our own
            #if self.counter2 > 0:
            #    timeer += Data.samplingTimePeriod / 1000
            #    round(timeer,4)
            #if self.initialCounterX < Data.LENGTH - 1:
            #    self.time[self.initialCounterX] = timeer
            #    self.initialCounterX += 1
            #    print(self.initialCounterX)
            #    print(self.time)
            #else:
            #    self.time = self.time[1:]
            #    self.time.append(timeer)
            #    print(self.time)
            counter2 += 1
            print("LoopEND")
        print("OUT OF LOOP [Before Print Counter]")
        if(counter2 > 0):
            print(counter2)
                #tx = f"{sample}"
                #self.plot_graph.setTitle(tx, color="b", size="20pt")
        #for i in range(990,1000):
        #    print(self.voltage[i], end = " ")
        #print("\nNextLine\n")
        #self.voltage = self.voltage[1:]
        #self.voltage.append(self.avgdt)



        if counter2 > 1:
            timeer = timeer - (dt/1000)
            for i in range(0,counter2):
                timeer += ((i * dt)/(counter2 - 1)) / 1000
                if self.initialCounterX < Data.LENGTH - 1:
                    self.time[self.initialCounterX] = timeer
                    self.initialCounterX += 1
                    print(self.initialCounterX)
                    print(self.time)
                else:
                    self.time = self.time[1:]
                    self.time.append(timeer)
                    print(self.time)
                print(f"LOG: [LINE 194]")
            print("LOG: LINE [195]")

        print(self.time)
        print(self.voltage)
        self.line.setData(self.time, self.voltage)

        
        #self.plot_graph.setTitle(tx, color="b", size="20pt")
        #if self.initialCounter < Data.LENGTH:
        #    self.data2[self.initialCounter] = 1000/dt
        #self.data2 = self.data2[1:]
        #self.data2.append(1000/dt)
        #self.line2.setData(self.time, self.data2)        

        #tx = f"{samples[-1]} , {samples[-2]} , {samples[-3]}"
        self.plot_graph.setTitle(tx, color="b", size="20pt")


    def increaseTimeScale(self):
        self.time_scale += 50
        print(f"TimeScale: {self.timeScale}") #Debug Option

    def decreaseTimeScale(self):
        self.time_scale -= 10
        print(f"TimeScale: {self.timeScale}") #Debug Option

    def pauseFunc(self):
        if self.pause == True:
            self.pause = False
        else:
            self.pause = True

