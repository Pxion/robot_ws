import sys
if sys.prefix == '/usr':
    sys.real_prefix = sys.prefix
    sys.prefix = sys.exec_prefix = '/home/pxion/robot_ws/src/patrol_robot/install/patrol_robot'
