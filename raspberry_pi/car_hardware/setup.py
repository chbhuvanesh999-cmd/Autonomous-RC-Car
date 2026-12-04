from setuptools import setup

package_name = 'car_hardware'

setup(
    name=package_name,
    version='0.0.1',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Project Maintainer',
    maintainer_email='maintainer@example.com',
    description='ROS 2 nodes for an experimental autonomous RC car.',
    license='MIT',
    entry_points={
        'console_scripts': [
            'serial_bridge = car_hardware.serial_bridge:main',
            'detections_udp = car_hardware.detections_udp:main',
            'fusion_node = car_hardware.fusion_node:main',
            'navigation_node = car_hardware.navigation_node:main',
        ],
    },
)