from random import randint
import pyqtgraph as pg
from pyqtgraph.Qt import QtCore, QtWidgets
import sys
import Data_Interpretation_From_Arduino as Data

class App(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()

        #UI Setup
        self.plot_graph = pg.PlotWidget()
        self.setCentralWidget(self.plot_graph)
        self.plot_graph.setBackground("w")
        pen = pg.mkPen(color=(255, 0, 0))
        
        #Plot Title and Labels
        self.plot_graph.setTitle("Potential vs Time", color="b", size="20pt")
        styles = {"color": "red", "font-size": "18px"}
        self.plot_graph.setLabel("left", "Voltage (V)", **styles)
        self.plot_graph.setLabel("bottom", "Time (sec)", **styles)
        self.plot_graph.addLegend()
        
        self.plot_graph.showGrid(x=True, y=True)
        
        
        #Range of Y-axis
        self.plot_graph.setYRange(-5, 5)
        
        
        #X-axis initial data
        self.time = [0] * Data.LENGTH
        self.initialCounter = 0
        
        #y-axis initial data
        self.voltage = [0 for i in range(Data.LENGTH)]
        self.data2 = [0] * Data.LENGTH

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
        
        
        # Add a timer to simulate new voltage measurements
        #baiscally runs the update_plot function once in the samplingTimePeriod
        self.timer = QtCore.QTimer()
        self.timer.setInterval(int(Data.samplingTimePeriod* 1000)) #Convert to millisecond
        self.timer.timeout.connect(self.update_plot)
        self.timer.start()
        self.lastupdate = QtCore.QTime.currentTime()
        self.startTime = QtCore.QTime.currentTime()
        self.counter = 0
        self.avgdt = 0

        #text to display time
        #self.text = pg.TextItem(text="Hello World!", color='r', anchor=(0, 0))
        #self.plot_graph.addItem(self.text)
        #self.text.setPos(0, 0)  # Position in data coordinates   

    
    def update_plot(self):
        
        #Calculating the frame rate
        now = QtCore.QTime.currentTime()
        dt = self.lastupdate.msecsTo(now)
        self.lastupdate = now
        self.avgdt =  (self.avgdt * self.counter + dt )/(self.counter + 1)
        self.counter += 1
        tx = f" average FPS : {float(1000/(self.avgdt)):.3f} AND instantaneous FPS : {float(1000/dt):.3f}"
        timeer = self.startTime.msecsTo(now) / 1000

        #Update X-axis data
        if self.initialCounter < Data.LENGTH:
            self.time[self.initialCounter] = timeer
            self.initialCounter += 1
        else:
            self.time = self.time[1:]
            self.time.append(timeer)
        #print(self.time)
        
        #Update Y-axis data
        #if Data.ser.in_waiting > 0:
        #    raw = Data.ser.read(Data.ser.in_waiting)
        #    data = raw.decode('utf-8',errors = 'ignore')
        #    samples = data.split('\r\n')
        #    samples.pop(-1)
        #    for sample in samples:
        #        voltage = Data.voltageConversion(sample)
       # 
        #        if voltage == 15:
        #            continue
        #        self.voltage = self.voltage[1:]
        #        self.voltage.append(voltage)
                #tx = f"{sample}"
                #self.plot_graph.setTitle(tx, color="b", size="20pt")
        #for i in range(990,1000):
        #    print(self.voltage[i], end = " ")
        #print("\nNextLine\n")
        #self.voltage = self.voltage[1:]
        #self.voltage.append(self.avgdt)





        self.line.setData(self.time, self.voltage)



        #Updating time
        tx2 = f" Time: {timeer} s"
        self.plot_graph.setTitle(tx, color="b", size="20pt")        

        #self.data2 = self.data2[1:]
        #self.data2.append(dt)
        #self.line2.setData(self.time, self.data2)

        #tx = f"{samples[-1]} , {samples[-2]} , {samples[-3]}"
        #self.plot_graph.setTitle(tx, color="b", size="20pt")


app = QtWidgets.QApplication(sys.argv)
main = App()
main.show()
sys.exit(app.exec())