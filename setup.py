from setuptools import setup
import os
from glob import glob

package_name = 'depo_robot'

setup(
    name=package_name,
    version='0.0.0',
    packages=[package_name],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='sencer',
    maintainer_email='sencer@todo.todo',
    description='Depo Robot Paketi',
    license='MIT',
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'),
            glob('launch/*.py')),
        (os.path.join('share', package_name, 'worlds'),
            glob('worlds/*.world')),
    ],
    entry_points={
        'console_scripts': [
            'yolo_node = depo_robot.yolo_node:main',
            'dashboard_node = depo_robot.dashboard_node:main',
            'image_collector = depo_robot.image_collector:main',
        ],
    },
)
