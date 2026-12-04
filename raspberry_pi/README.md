# Raspberry Pi ROS 2 Humble package

Target platform: Ubuntu 22.04 / ROS 2 Humble / Python 3.

Copy `car_hardware` into `~/autonomous_car_ws/src/`, build with `colcon`,
and source both ROS and workspace setup files in each terminal.

The nodes exchange `std_msgs/msg/String` messages. The serial bridge expects
Arduino lines formatted like `D,front,left,right,SAFE`.