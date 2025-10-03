#1st major issue: Arduino is sending data at a faster rate than python can plot it. 
#the data sent goes to the buffer. 
#Idea is to process the whole buffer at the same time and update multiple values
import serial
from serial import Serial
ser = serial.Serial('COM3', 9600)
ser.reset_input_buffer()
bitrate = 9600
samplingTimePeriod = 1
updatingTimePeriod = 50
MAX_LENGTH = 1000
MIN_LENGTH = 20
LENGTH = 50
#For 100ms - put 86
#For 50ms - put 46

def check_buffer():
    if ser.in_waiting >= 2:
        if ser.in_waiting % 2 != 0:
            ser.read(1)
        return True
    else:
        return False
    
def read():
    raw = ser.read(2)
    voltage = Interpret(raw)
    return voltage

def Interpret(raw):
    return float(raw[0] + raw[1] * 256)/100
    
#while(True):
#    if ser.in_waiting >= 20:
#        Interpret()
#        ser.reset_input_buffer()

