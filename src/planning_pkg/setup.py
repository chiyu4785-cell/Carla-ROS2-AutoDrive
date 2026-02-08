import os
from glob import glob
from setuptools import setup

package_name = 'planning_pkg'

setup(
    name=package_name,
    version='0.0.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        # 已经删除了 os.path.join('share', package_name, 'launch') 这一行
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='ubuntu22',
    maintainer_email='chiyu4785@gmail.com',
    description='Pure Pursuit path planning and control executor',
    license='Apache-2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'planning_node = planning_pkg.planning_node:main'
        ],
    },
)
