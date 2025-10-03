import matplotlib.pyplot as plt
import matplotlib

x_axis = [1,2,3,4,5,6,7,8,9]
y_axis = [3,5,1,7,2,9,8,4,0]

for i in range(1,10):
    x_axis.append(i+10)
    y_axis.append(i+10)
    plt.scatter(x_axis, y_axis)
    plt.pause(0.5)
plt.show()
