
import serial
import time

PORT = "/dev/ttyUSB0"
BAUD = 115200

try:
    ser = serial.Serial(PORT, BAUD, timeout=1)
    time.sleep(2)

    print("ESP32 Connected!")
    print("Waiting for sensor data...\n")

    while True:
        line = ser.readline().decode(
            "utf-8", errors="ignore"
        ).strip()

        if line:
            print(line)

except KeyboardInterrupt:
    print("\nProgram stopped.")

except serial.SerialException as e:
    print("Serial Error:", e)

finally:
    if 'ser' in locals() and ser.is_open:
        ser.close()
