from setuptools import find_packages, setup

package_name = 'ultrasonic_radar'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='niat',
    maintainer_email='niat@todo.todo',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
		'ultrasonic_serial_node = ultrasonic_radar.ultrasonic_serial_node:main',
		'radar_angle_node = ultrasonic_radar.radar_angle_node:main',
		'radar_visualization_node = ultrasonic_radar.radar_visualization_node:main',
        ],
    },
)
