import matplotlib.pyplot as plt
import numpy as np



# sampling rate
sr = 2000
# sampling interval
ts = 1.0/sr
t = np.arange(0,1,ts)

freq = 5
x = 3*np.sin(2*np.pi*freq*t)

freq = 1
x += np.sin(2*np.pi*freq*t)

freq = 1   
x += 0.5* np.sin(2*np.pi*freq*t)

plt.figure(figsize = (8, 6))
plt.plot(t, x, 'r')
#plt.ylabel('Amplitude')

plt.show()

#from numpy.fft import fft, ifft
#X = fft(x)
#N = len(x)
#n = np.arange(N)
#T = N/sr
##freq = n/T
#plt.plot(t,ifft(X))
#plt.show()

from numpy.fft import fft, ifft

def find_period(time, voltage):
    # Find indices where the signal crosses zero (rising edge)
    zero_crossings = np.where(np.diff(np.sign(voltage)))[0]
    
    # Calculate time differences between consecutive zero-crossings
    crossing_times = time[zero_crossings]
    time_diffs = np.diff(crossing_times)
    
    # Take the average period (to reduce noise effects)
    period = np.mean(time_diffs) * 2  # Multiply by 2 for full cycle
    
    return period

# Example usage:
time = np.linspace(0, 1, 1000)  # 1 second, 1000 samples
voltage = np.sin(2 * np.pi * 5 * time)  # 5 Hz sine wave

T = find_period(x, t)
print(f"Period: {T:.4f} seconds")
print(f"Frequency: {1/T:.2f} Hz")

