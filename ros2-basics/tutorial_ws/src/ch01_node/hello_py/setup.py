# 這個檔案告訴 colcon 怎麼安裝這個 Python package。第 2 章會解釋，現在先不用改。
from setuptools import setup

package_name = 'hello_py'

setup(
    name=package_name,
    version='0.1.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='DIT Robotics',
    maintainer_email='dit@example.com',
    description='Chapter 1: a first node (Python)',
    license='MIT',
    entry_points={
        'console_scripts': [
            'hello = hello_py.hello:main',
        ],
    },
)
