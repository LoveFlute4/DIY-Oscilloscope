import Data_Interpretation as Data
import pyqtgraph as pg
from PyQt6 import QtGui, QtCore,QtWidgets
from PyQt6.QtGui import QAction, QKeySequence
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QMainWindow, QApplication
import sys
import numpy as np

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
        self.time_stored = [0] * Data.MAX_LENGTH
        self.voltage_stored = [0] * Data.MAX_LENGTH
        self.time = [0] * Data.LENGTH
        self.voltage = [0] * Data.LENGTH
        

        #counters for updating list
        self.initialYcounter = 0
        self.initialXcounter = 0

        #Line reference
        self.line = self.plot_graph.plot(
        self.time_stored, # x axis
        self.voltage_stored, # y axis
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

        #FFT state variables
        self.show_fft = False
        self.freq_line = None
        self.MAX_FREQ = 1000 // Data.samplingTimePeriod
        self.freq_range = np.linspace(0, 500, self.MAX_FREQ//2)  # 0-500Hz range

        # Ensure we have a reference to the original plot widget
        self.time_plot = self.plot_graph  # Rename for clarity
        self.time_line = self.line  # Your existing line reference

        #Different Action Keys
        self.exit_action = QAction("Exit", self)
        self.pause_action = QAction("Pause", self)
        self.x_scale_high = QAction("X scale high", self)
        self.x_scale_low = QAction("X scale low", self)
        self.fft_action = QAction("FFT Toggle", self)
        #Key-Shortcuts
        self.exit_action.setShortcut(QKeySequence(Qt.Key.Key_Escape)) #Esc to Escape
        self.pause_action.setShortcut(QKeySequence(Qt.Key.Key_Space)) # Space to pause
        self.x_scale_high.setShortcut(QKeySequence(Qt.Key.Key_Up)) #Up to increase scale
        self.x_scale_low.setShortcut(QKeySequence(Qt.Key.Key_Down)) #Down to decrease scale
        self.fft_action.setShortcut(QKeySequence(Qt.Key.Key_F))  # F key to toggle
        #Action Triggered
        self.exit_action.triggered.connect(self.close)
        self.pause_action.triggered.connect(self.pause)
        self.x_scale_high.triggered.connect(self.Increase_X_Scale)
        self.x_scale_low.triggered.connect(self.Decrease_X_Scale)
        self.fft_action.triggered.connect(self.toggle_fft)
        #Add them
        self.addAction(self.exit_action)
        self.addAction(self.pause_action)
        self.addAction(self.x_scale_high)
        self.addAction(self.x_scale_low)
        self.addAction(self.fft_action)

        print("SETUP DONE")

        


        

    def loop(self):
        print("LOOP BEGIN")
        time = self.clock.elapsed()
        dt = time - self.previous_time
        previous_time = self.previous_time
        self.previous_time = time
        #Create Display List
        timeList = [1.] * Data.LENGTH
        voltageList = [1.] * Data.LENGTH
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
        # Always update the stored data
        if not self.show_fft:
            # Only update time display if we're in time domain mode
            self.update_time_display()
        elif self.freq_line is not None:
            # If in FFT mode, update the frequency plot
            self.enter_frequency_mode()

        
        




    def pause(self):
        if self.timer.isActive():
            self.timer.stop()
        else:
            self.timer.start()

    def update_Yaxis(self,voltage):
        if self.initialYcounter < Data.MAX_LENGTH:
            self.voltage_stored[self.initialYcounter] = voltage
            self.initialYcounter += 1
        else:
            self.voltage_stored = self.voltage_stored[1:]
            self.voltage_stored.append(voltage)
    def update_Xaxis(self,time):
        if self.initialXcounter < Data.MAX_LENGTH:
            self.time_stored[self.initialXcounter] = time
            self.initialXcounter += 1
        else:
            self.time_stored = self.time_stored[1:]
            self.time_stored.append(time)
    def re_reference_line(self,LENGTH):
        self.voltage = [0] * LENGTH
        self.time = [0] * LENGTH

        pen = pg.mkPen(color = (255,0,0))

        #Line reference
        self.line = self.plot_graph.plot(
        self.time_stored, # x axis
        self.voltage_stored, # y axis
        name="avg dt", #name of line        
        pen=pen,    #color of line
        symbol="o",  # symbol of each point
        symbolSize=5, 
        symbolBrush="b",
        )
    def Increase_X_Scale(self):
        if(Data.LENGTH * 1.3 <= Data.MAX_LENGTH):
            Data.LENGTH = int(Data.LENGTH*1.3)
            print(Data.LENGTH)
        else:
            Data.LENGTH = Data.MAX_LENGTH
            print(f"MAX LENGTH ACHIEVED {Data.LENGTH}")
        #self.re_reference_line(Data.LENGTH)
    def Decrease_X_Scale(self):
        if(Data.LENGTH * 0.9 >= Data.MIN_LENGTH):
            Data.LENGTH = int(Data.LENGTH * 0.9)
            print(Data.LENGTH)
        else:
            Data.LENGTH = Data.MIN_LENGTH
            print(f"MIN LENGTH ACHIEVED {Data.LENGTH}")
        #self.re_reference_line(Data.LENGTH)

    def toggle_fft(self):
        """Toggle between time and frequency domains"""
        self.show_fft = not self.show_fft
        
        if self.show_fft:
            # Switch to frequency domain
            self.enter_frequency_mode()
        else:
            # Switch back to time domain
            self.exit_frequency_mode()
    def enter_frequency_mode(self):
        """Prepare and show frequency domain"""
        # Hide time domain line
        self.time_line.clear()
        
        # Calculate FFT from stored data
        voltage_data = np.array(self.voltage_stored[-Data.MAX_LENGTH:])
        n = len(voltage_data)
        
        if n > 1:
            # Compute FFT
            yf = np.fft.fft(voltage_data)
            magnitude = np.abs(yf[0:n//2]) / n
            
            # Create frequency line if it doesn't exist
            if self.freq_line is None:
                pen = pg.mkPen(color=(0, 255, 0))  # Green for frequency
                self.freq_line = self.time_plot.plot(
                    self.freq_range[:len(magnitude)],
                    magnitude,
                    pen=pen,
                    name="Frequency Spectrum"
                )
            else:
                # Update existing frequency line
                self.freq_line.setData(self.freq_range[:len(magnitude)], magnitude)
            self.time_plot.setYRange(0,1)
            # Adjust plot labels
            self.time_plot.setLabel('bottom', 'Frequency (Hz)')
            self.time_plot.setLabel('left', 'Magnitude')
    def exit_frequency_mode(self):
        """Return to time domain view"""
        # Remove frequency line if it exists
        if self.freq_line is not None:
            self.freq_line.clear()
        
        # Restore time domain view
        self.time_plot.setYRange(0,5)
        self.update_time_display()
        self.time_plot.setLabel('bottom', 'Time (s)')
        self.time_plot.setLabel('left', 'Voltage (V)')
    def update_time_display(self):
        """Update the time domain plot with current data"""
        timeList = self.time_stored[-Data.LENGTH:]
        voltageList = self.voltage_stored[-Data.LENGTH:]
        self.time_line.setData(timeList, voltageList)

        
