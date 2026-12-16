from glob import glob

from setuptools import setup

package_name = 'tomato_mission'

setup(
    name=package_name,
    version='0.1.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', glob('launch/*.launch.py')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='mirte',
    maintainer_email='mirte@todo.todo',
    description='Navigate from source to destination, check for an object, stay or return.',
    license='TODO: License declaration',
    entry_points={
        'console_scripts': [
            'tomato_mission = tomato_mission.mission:main',
            'check_object = tomato_mission.object_detector:main',
            'save_location = tomato_mission.save_location:main',
        ],
    },
)
