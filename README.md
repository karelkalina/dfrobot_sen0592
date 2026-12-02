# SEN0592 Distance Sensor

This repository contains the configuration and ROS 2 driver for the [SEN0592 sensor](https://www.dfrobot.com/wiki/index.php?title=SEN0592_Ultrasonic_Distance_Ranging_Obstacle_Avoidance_Sensor_(5m,_RS485,_IP67)).

## Directory Structure
- `firmware/`: Contains the ESPHome configuration (`atomlite-distance.yaml`) and related files for the [Atom Lite board](https://shop.m5stack.com/products/atom-lite-esp32-development-kit) with [RS485 interface](https://shop.m5stack.com/products/atomic-rs485-base) to the [SEN0592 sensor](https://www.dfrobot.com/wiki/index.php?title=SEN0592_Ultrasonic_Distance_Ranging_Obstacle_Avoidance_Sensor_(5m,_RS485,_IP67)).

- `ros_node/`: Contains the `sen0592_driver` ROS 2 package to interface with the sensor over HTTP.

## Sensor Wiring

Connect the SEN0592 to the pluggable 4-pin terminal block on the [M5Stack Atomic RS485 Base](https://shop.m5stack.com/products/atomic-rs485-base) (which steps down an external **6–24 V DC** supply on `12V`/`VIN` to 5 V for the Atom Lite; UART is wired internally on `GPIO22` RX / `GPIO19` TX):

| Sensor Color | Label | Atomic RS485 Terminal | Description                            |
| ------------ | ----- | --------------------- | -------------------------------------- |
| Red          | VCC   | `12V` (VIN) + PSU (+) | External 6–24 V DC power input         |
| Black        | GND   | `GND` + PSU (-)       | Common ground                          |
| Yellow       | B     | `B`                   | RS485 B- differential data line        |
| White        | A     | `A`                   | RS485 A+ differential data line        |

## Build and Flash Instructions

Run from the `firmware/` directory:
```bash
pixi run compile
pixi run upload
```

## Network Configuration

The sensor is configured to use a static IP address on a private network.
Copy `firmware/secrets-template.yaml` to `firmware/secrets.yaml` and fill in your
Wi-Fi credentials and network settings (or use the ESPHome captive portal when
the device cannot connect to the configured network).

Format of `firmware/secrets.yaml` (see `firmware/secrets-template.yaml`):
```yaml
wifi_ssid: "YourWiFiSSID"
wifi_password: "YourWiFiPassword"

static_ip: xxx.xxx.xxx.xxx
gateway: xxx.xxx.xxx.xxx
subnet: 255.255.255.0
dns1: xxx.xxx.xxx.xxx
```

## ROS 2 Node

The corresponding ROS 2 node for this sensor is `sen0592_node`. It polls the
ESPHome web server to retrieve distance measurements (converted from mm to meters)
and publishes them as a `sensor_msgs/Range` message.

- **Default IP:** `192.168.105.70`
- **ESPHome Endpoint:** `/sensor/distance`
- **Output Topic:** `/sen0592/range` (Range in meters)
- **Frame ID:** `sen0592_link`

### Usage

Run the node (after building `ros_node/` inside your ROS 2 workspace with `colcon build`):
```bash
source <ROS Workspace>/install/setup.bash
ros2 run sen0592_driver sen0592_node --ros-args -p sensor_ip:=192.168.105.70
```

## Setup Instructions
1. (Recommended, not necessary) Connect the M5 Atom Lite to a PC and flash it with the factory firmware.
2. Go to `web.esphome.io` and connect to your desired Wi-Fi network. Check the device IP and modify `firmware/secrets.yaml` (or `firmware/atomlite-distance.yaml`) and `ros_node/sen0592_driver/sen0592_driver/sen0592_node.py` to reflect this.
3. Compile and flash the firmware using pixi (from the `firmware/` directory):
   ```bash
   pixi run compile
   pixi run upload --device {ip_address}
   ```
4. Verify that the device runs properly, either by checking the web server, endpoint, or ROS node (if something isn't working, debugging in this order is recommended).
