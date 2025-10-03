import Data_Interpretation_From_Arduino as Data
import numpy as np
import matplotlib.pyplot as plt
LENGTH = 1000 #Number of values that will be displayed
voltages = [0 for _ in range(LENGTH)] 
times = [0]
for i in range(1,LENGTH):
    times.append(times[-1] + Data.samplingTimePeriod)


while True:
    voltage_precise, voltage_for_display = Data.getVoltage(Data.ser.readline())

    #Now gotta plot it using matplotlib
    #Matplot needs arrays to plot stuff. We we need to conver this voltage value into an array.
    #Since the voltages are coming in real time, its gonna be a dynamic array
    #So we will be using a normal list and converting it to an array when we plot it
    voltages.append(voltage_precise)
    voltages.pop(voltages[0])
    #With this the y-axis is defined
    
    #now the x axis. the time axis
    #The time axis is gonna be the sampling time period. 
   

    plt.plot(times, voltages)
    plt.pause(0.01)
    plt.clf()

plt.show()

